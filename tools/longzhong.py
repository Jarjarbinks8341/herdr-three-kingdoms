"""《隆中对》——原创古筝主导五声器乐曲（纯 Python numpy/scipy 合成，无采样、无 AI 音乐）。

运行：
    uv run --no-project --with numpy --with scipy python tools/longzhong.py   （需要 ffmpeg）
"""
import json
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

import music

OUT_DIR = music.OUT
RATE = music.RATE
hz = music.hz
rng = np.random.default_rng(207)  # 公元 207 年，三顾茅庐

# G 宫五声音阶（G, A, B, D, E），明朗温暖，全曲不借变音
G_PENT = [43, 45, 47, 50, 52, 55, 57, 59, 62, 64, 67, 69, 71, 74, 76, 79, 81, 83, 86, 88, 91]

# 64 BPM：每拍 0.9375s，每小节 3.75s，共 26 小节 = 97.5s（可无缝循环）
TEMPO = 64
BARS = 26
BEAT_SEC = 60.0 / TEMPO
BAR_SEC = 4 * BEAT_SEC
LOOP_SEC = BARS * BAR_SEC
LOOP_N = int(round(LOOP_SEC * RATE))
TAIL_SEC = 5.0
TAIL_N = int(round(TAIL_SEC * RATE))


def _biquad_peak(f0, gain_db, q):
    """二阶峰值均衡器（RBJ Audio EQ Cookbook），返回 SOS 行。"""
    w0 = 2.0 * np.pi * f0 / RATE
    alpha = np.sin(w0) / (2.0 * q)
    a = 10.0 ** (gain_db / 40.0)
    b0 = 1.0 + alpha * a
    b1 = -2.0 * np.cos(w0)
    b2 = 1.0 - alpha * a
    a0 = 1.0 + alpha / a
    a1 = -2.0 * np.cos(w0)
    a2 = 1.0 - alpha / a
    return np.array([[b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0]])


# 桐木琴箱共鸣滤波链：温厚腔体(~155Hz) + 木肚(~420Hz) + 明亮面板(~1350Hz)
_BODY_SOS = np.vstack([
    _biquad_peak(155.0, +3.2, 1.8),
    _biquad_peak(420.0, +2.0, 1.4),
    _biquad_peak(1350.0, +2.4, 1.6),
    butter(2, 6200.0, "low", fs=RATE, output="sos"),
])


def _guzheng_pitch_curve(t, dur, base, slide_from=0.0, slide_to=0.0,
                         slide_dur=0.14, vibrato=0.0, vib_delay=0.22,
                         settle_cents=5.0):
    """生成连续频率曲线：基频严格锁准十二平均律，按滑与揉弦自然过渡。"""
    freq = np.full(len(t), base, dtype=np.float64)

    # 上滑 / 下滑（左手按弦），指数回落至目标音准（稳定段误差 < 0.1 音分）
    if slide_from:
        bend = slide_from * np.exp(-np.maximum(t, 0.0) / max(0.035, slide_dur * 0.42))
        # 在 3.2 * tau 后平滑归零，保证稳定段彻底准确
        bend *= np.clip((slide_dur * 2.2 - t) / (slide_dur * 0.7), 0.0, 1.0)
        freq *= 2.0 ** (bend / 12.0)

    # 尾音滑离（下滑余韵，如叹息收束）
    if slide_to:
        out_start = max(0.18, dur * 0.56)
        u = np.clip((t - out_start) / max(0.16, dur * 0.34), 0.0, 1.0)
        freq *= 2.0 ** ((slide_to * (u ** 1.7)) / 12.0)

    # 拨弦瞬间极短张力微偏高（约 4–6 音分，~30ms 回落）
    if settle_cents:
        settle = (settle_cents / 100.0) * np.exp(-t * 36.0)
        freq *= 2.0 ** (settle / 12.0)

    # 古筝左手揉弦（余音轻轻颤动，迟于起音，不破坏稳定音准中心）
    if vibrato > 0.0:
        ramp = np.clip((t - vib_delay) / 0.28, 0.0, 1.0) ** 1.3
        # 尾端逐渐收敛，像手腕松开
        tail_calm = np.clip((t[-1] - t) / 0.45, 0.25, 1.0)
        rate_hz = 4.6 + rng.uniform(-0.22, 0.22)
        phase_offset = rng.uniform(0.0, 0.4)
        # 微小不对称上揉：峰值约 vibrato 半音，中心仍紧贴基音
        vib_semitones = vibrato * ramp * tail_calm * np.sin(2.0 * np.pi * rate_hz * (t - vib_delay) + phase_offset)
        freq *= 2.0 ** (vib_semitones / 12.0)

    return freq


def guzheng(midi, seconds=3.2, velocity=0.85, style="normal",
            slide_from=0.0, slide_to=0.0, slide_dur=0.14,
            vibrato=0.0, vib_delay=0.22, ring_extra=1.2, bright=None):
    """古筝音色合成器：
    - 泛音 (style='harm')：晶莹清越的二次泛音钟鸣感，无义甲硬噪。
    - 常规拨弦 (style='normal')：义甲触弦脆感 + 拨弦位置梳状滤波 + 弦体轻微非谐性 + 桐木共鸣箱。
    - 低音浑厚余音长，高音明亮收得略快。
    - 支持上滑/下滑 (slide_from / slide_to)、余音揉弦 (vibrato)。
    """
    vel = float(np.clip(velocity, 0.25, 1.25))
    is_harm = style == "harm"
    base = hz(midi)

    # 按音区自动决定自然余音与亮度
    reg = np.clip((midi - 43.0) / 48.0, 0.0, 1.0)  # 0=G2 低音, 1=G6 高音
    natural_ring = (4.6 - 1.9 * reg) if not is_harm else (4.2 - 1.1 * reg)
    total_s = max(seconds + ring_extra, natural_ring * 0.95)
    n = int(round(total_s * RATE))
    t = np.arange(n, dtype=np.float64) / RATE

    if is_harm:
        # 泛音：纯净透明，微弱触弦点缀
        freq = np.full(n, base)
        phase = 2.0 * np.pi * base * t
        d1 = 0.62 + 0.35 * reg
        out = (
            1.00 * np.sin(phase) * np.exp(-t * d1)
            + 0.24 * np.sin(2.0 * phase + 0.25) * np.exp(-t * (d1 * 2.1))
            + 0.06 * np.sin(3.0 * phase + 0.70) * np.exp(-t * (d1 * 3.5))
        )
        # 极轻泛音指肚碰弦声
        touch = sosfilt(butter(2, [2200, 6200], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
        out += 0.035 * touch * np.exp(-t * 95.0)
        env = np.clip(t / 0.006, 0.0, 1.0) * np.clip((total_s - t) / 0.45, 0.0, 1.0)
        y = out * env
        return (y / (np.abs(y).max() + 1e-9)) * (0.68 * vel)

    # 常规/按滑/揉弦：连续相位泛音叠加 + 琴箱滤波 + 义甲拨弦瞬态
    settle = 4.5 + 3.0 * vel if not slide_from else 2.0
    freq = _guzheng_pitch_curve(
        t, seconds, base, slide_from=slide_from, slide_to=slide_to,
        slide_dur=slide_dur, vibrato=vibrato, vib_delay=vib_delay,
        settle_cents=settle,
    )
    phase = 2.0 * np.pi * np.cumsum(freq) / RATE

    # 拨弦位置（距岳山/码子约 1/8~1/10），高音靠码更亮
    pluck_pos = 0.14 - 0.045 * reg
    # 亮度随力度和音区变化
    b_ctrl = (0.78 + 0.45 * reg + 0.28 * (vel - 0.7)) if bright is None else bright
    # 轻微弦体非谐性（基音严格为 1.0，不偏移主音高）
    inharm = 0.00014 * (1.0 - 0.55 * reg)
    decay_base = 0.44 + 0.42 * reg  # 低音约 0.44/s 余音悠长，高音约 0.86/s
    damp_slope = 0.34 + 0.22 * reg  # 高次谐波衰减更快，呈温暖丝钢余韵

    max_k = min(22, int(RATE * 0.42 / base))
    out = np.zeros(n, dtype=np.float64)
    for k in range(1, max_k + 1):
        # 拨弦点梳状滤波权重 |sin(k*pi*pos)|
        comb = abs(np.sin(k * np.pi * pluck_pos)) + 0.14
        slope = (1.12 - 0.16 * np.clip(b_ctrl, 0.4, 1.5))
        wt = comb / (k ** slope)
        if k == 1:
            wt *= 1.35 + 0.35 * (1.0 - reg)
        elif k == 2:
            wt *= 1.12
        # 高次谐波微小非谐性仅作用于 k >= 2
        if k == 1:
            ph_k = phase
        else:
            ratio_k = k * np.sqrt(1.0 + inharm * (k * k - 1.0))
            ph_k = ratio_k * phase + k * 0.31
        amp_env = np.exp(-t * (decay_base + damp_slope * (k - 1) ** 0.92))
        out += wt * amp_env * np.sin(ph_k)

    # 义甲（玳瑁/赛璐珞）触弦瞬态：高音脆亮，低音扎实略厚
    noise = rng.normal(0.0, 1.0, n)
    lo_c = 1200.0 + 1400.0 * reg
    hi_c = min(7800.0, 4000.0 + 3400.0 * reg)
    nail = sosfilt(butter(2, [lo_c, hi_c], "band", fs=RATE, output="sos"), noise)
    nail_env = np.exp(-t * (115.0 + 65.0 * reg))
    nail_amt = (0.20 + 0.16 * reg) * vel

    # 极短的“嗒”音头（模拟拨片离开弦的一瞬）
    click = np.sin(2.0 * np.pi * (base * 3.0 + 900.0) * t) * np.exp(-t * 280.0) * 0.08 * vel

    # 若有按滑，叠一丝细腻的弦擦声
    rub = 0.0
    if slide_from or slide_to:
        rub_n = sosfilt(butter(2, [900.0, 3200.0], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
        rub = 0.045 * rub_n * np.exp(-t * 10.5)

    # 轻微木箱起振：基频下八度或面板低频闷响
    thump = np.sin(2.0 * np.pi * (118.0 + 30.0 * (1.0 - reg)) * t) * np.exp(-t * 32.0) * (0.09 * (1.0 - 0.5 * reg) * vel)

    raw = out + nail_amt * nail * nail_env + click + rub + thump
    body = sosfilt(_BODY_SOS, raw)
    # 柔和非线性的琴板暖感
    body = np.tanh(body * 0.85)
    # 起音约 2.5ms，保持清脆触弦，不爆音；尾段柔和收净
    env = np.clip(t / 0.0025, 0.0, 1.0) * np.clip((total_s - t) / 0.35, 0.0, 1.0)
    y = body * env
    return (y / (np.abs(y).max() + 1e-9)) * vel


def guzheng_tremolo(midi, seconds, velocity=0.78, rate_hz=13.5, swell="arch", vibrato=0.0):
    """古筝摇指/轮指：连续交替拨弦，带细微手腕起伏与渐强渐弱包络，连成歌唱长音。"""
    n_out = int(round((seconds + 1.8) * RATE))
    buf = np.zeros(n_out, dtype=np.float64)
    dt_base = 1.0 / rate_hz
    t_cur = 0.0
    idx = 0
    while t_cur < seconds:
        u = t_cur / max(seconds, 1e-6)
        if swell == "arch":
            dyn = 0.45 + 0.55 * np.sin(np.pi * np.clip(u, 0.0, 1.0)) ** 0.8
        elif swell == "rise":
            dyn = 0.38 + 0.62 * (u ** 0.85)
        elif swell == "fade":
            dyn = 0.95 - 0.58 * (u ** 0.85)
        else:
            dyn = 0.85
        # 劈/托交替的细微强弱差与人为时间抖动
        alt = 1.0 if idx % 2 == 0 else 0.86
        jit = rng.uniform(-0.004, 0.004)
        at = max(0.0, t_cur + jit)
        stroke = guzheng(
            midi, seconds=0.55, velocity=velocity * dyn * alt,
            vibrato=vibrato if idx % 4 == 0 else 0.0, ring_extra=0.95,
            bright=0.92 + 0.12 * (idx % 2),
        )
        i0 = int(round(at * RATE))
        if i0 < n_out:
            chunk = stroke[: n_out - i0]
            buf[i0 : i0 + len(chunk)] += chunk * (0.34 if idx % 2 == 0 else 0.29)
        t_cur += dt_base * (1.0 + rng.uniform(-0.06, 0.06))
        idx += 1
    peak = np.abs(buf).max()
    return (buf / (peak + 1e-9)) * velocity if peak > 1e-9 else buf


def guzheng_gliss(low_midi, high_midi, duration=0.85, ascending=True, velocity=0.55):
    """古筝刮奏/花指：严格沿着 G 宫五声音阶逐弦轻扫，带立体声空间位移与自然加减速。"""
    notes = [m for m in G_PENT if low_midi <= m <= high_midi]
    if not ascending:
        notes = list(reversed(notes))
    if not notes:
        return np.zeros((1, 2))
    total_s = duration + 3.2
    out = np.zeros((int(round(total_s * RATE)), 2), dtype=np.float64)
    count = len(notes)
    for i, m in enumerate(notes):
        u = i / max(1, count - 1)
        # 腕部轻加速曲线，收尾微扬
        at = duration * (u ** 1.18) + rng.uniform(0.0, 0.006)
        dyn = velocity * (0.62 + 0.45 * np.sin(np.pi * (0.18 + 0.72 * u)))
        # 刮奏方向带轻微左右声像流动
        pan = (-0.42 + 0.84 * u) if ascending else (0.42 - 0.84 * u)
        st = guzheng(m, seconds=1.6, velocity=dyn, ring_extra=1.4, bright=0.95)
        i0 = int(round(at * RATE))
        chunk = st[: len(out) - i0]
        left = np.cos((pan + 1.0) * np.pi / 4.0)
        right = np.sin((pan + 1.0) * np.pi / 4.0)
        out[i0 : i0 + len(chunk), 0] += chunk * left * 0.40
        out[i0 : i0 + len(chunk), 1] += chunk * right * 0.40
    return out


def gentle_wind_loop(n_samples):
    """无缝循环春风底噪：在周期边界做交叉淡化，衔接无跳变。"""
    fade_n = int(3.0 * RATE)
    raw = rng.normal(0.0, 1.0, n_samples + fade_n)
    t = np.arange(len(raw), dtype=np.float64) / RATE
    air = sosfilt(butter(2, [220, 760], "band", fs=RATE, output="sos"), raw)
    # 缓慢呼啸起伏，用整周期频率保证首尾相接
    w1 = np.sin(2.0 * np.pi * (5.0 / LOOP_SEC) * t - 0.6)
    w2 = np.sin(2.0 * np.pi * (11.0 / LOOP_SEC) * t + 0.9)
    gust = 0.55 + 0.28 * w1 + 0.17 * w2
    sig = air * gust
    # 尾段淡入淡出折回开头，确保 loop 无接缝
    out = sig[:n_samples].copy()
    alpha = 0.5 * (1.0 - np.cos(np.pi * np.arange(fade_n) / fade_n))
    out[:fade_n] = out[:fade_n] * alpha + sig[n_samples:] * (1.0 - alpha)
    return out / (np.abs(out).max() + 1e-9)


class LoopScore:
    """支持无缝循环折回（tail wrap）、动态混响与线性响度规范化的双声道混音器。"""
    def __init__(self, loop_n, tail_n):
        self.loop_n = loop_n
        self.tail_n = tail_n
        self.dry = np.zeros((loop_n + tail_n, 2), dtype=np.float64)
        self.solo_dry = np.zeros((loop_n + tail_n, 2), dtype=np.float64)  # 记录纯古筝主旋律用于音高检查

    def add(self, beat, sound, gain, pan=0.0, jitter=0.008, is_melody=False):
        t_jit = rng.uniform(-jitter * 0.4, jitter) if jitter > 0 else 0.0
        start = max(0, int(round((beat * BEAT_SEC + t_jit) * RATE)))
        if start >= len(self.dry):
            return
        if sound.ndim == 2:
            chunk = sound[: len(self.dry) - start]
            self.dry[start : start + len(chunk)] += chunk * gain
            if is_melody:
                self.solo_dry[start : start + len(chunk)] += chunk * gain
        else:
            chunk = sound[: len(self.dry) - start]
            left = np.cos((pan + 1.0) * np.pi / 4.0)
            right = np.sin((pan + 1.0) * np.pi / 4.0)
            self.dry[start : start + len(chunk), 0] += chunk * gain * left
            self.dry[start : start + len(chunk), 1] += chunk * gain * right
            if is_melody:
                self.solo_dry[start : start + len(chunk), 0] += chunk * gain * left
                self.solo_dry[start : start + len(chunk), 1] += chunk * gain * right

    def mix(self, wet_env):
        # 温暖庭院/草庐空间混响（2.6s，柔和高频，立体声去相关）
        ir_n = int(2.6 * RATE)
        ir_t = np.arange(ir_n, dtype=np.float64) / RATE
        room = rng.normal(0.0, 1.0, (ir_n, 2)) * np.exp(-ir_t * 2.55)[:, None]
        room = sosfilt(butter(2, [190, 4900], "band", fs=RATE, output="sos"), room, axis=0)
        # 轻微预延迟 (~18ms) 让古筝义甲清晰度靠前
        pre = int(0.018 * RATE)
        room = np.pad(room, ((pre, 0), (0, 0)))[:ir_n]
        room /= np.sqrt((room ** 2).sum(axis=0))

        wet = np.stack(
            [fftconvolve(self.dry[:, c], room[:, c])[: len(self.dry)] for c in (0, 1)],
            axis=1,
        )
        t = np.arange(len(self.dry), dtype=np.float64) / RATE
        pts = sorted(wet_env)
        w = np.full(len(self.dry), pts[0][1], dtype=np.float64)
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if t1 > t0:
                m = (t >= t0) & (t < t1)
                u = (t[m] - t0) / (t1 - t0)
                w[m] = v0 + (v1 - v0) * 0.5 * (1.0 - np.cos(np.pi * u))
        w[t >= pts[-1][0]] = pts[-1][1]

        combined = self.dry + w[:, None] * wet
        combined = sosfilt(butter(2, 35.0, "high", fs=RATE, output="sos"), combined, axis=0)

        # 无缝循环核心：将 loop_n 之后的余音尾韵叠加回开头 [0:tail_n]，尾部自然淡至 0
        tail = combined[self.loop_n : self.loop_n + self.tail_n].copy()
        tail_fade = np.clip(np.arange(self.tail_n)[::-1] / (1.8 * RATE), 0.0, 1.0) ** 1.3
        tail *= tail_fade[:, None]

        loop = combined[: self.loop_n].copy()
        loop[: self.tail_n] += tail

        # 极短 15ms 循环边界平滑，消除微弱采样跳变
        xf = int(0.015 * RATE)
        # 首尾线性微混合，保持能量恒定
        diff = loop[0] - loop[-1]
        ramp = np.linspace(1.0, 0.0, xf)[:, None]
        loop[:xf] -= 0.5 * diff * ramp
        loop[-xf:] += 0.5 * diff * ramp[::-1]

        # 软饱和留出余量，绝不削波
        ref = np.percentile(np.abs(loop), 99.9) + 1e-9
        return np.tanh(loop / ref * 0.72) * 0.90


def compose_and_render():
    s = LoopScore(LOOP_N, TAIL_N)
    # 四个段落起始拍号
    S1, S2, S3, S4 = 0.0, 28.0, 56.0, 88.0

    # --- 贯穿全曲的轻风（极轻、无缝循环） ---
    wind_bed = gentle_wind_loop(LOOP_N)
    # 仅在草堂静景段（S1 和 S4）稍微清晰，对策段退到背景
    wt = np.arange(LOOP_N) / RATE
    w_env = np.interp(
        wt,
        [0.0, 22.0, 30.0, 54.0, 78.0, 86.0, LOOP_SEC],
        [0.042, 0.036, 0.020, 0.014, 0.014, 0.036, 0.042],
    )
    s.dry[:LOOP_N, 0] += wind_bed * w_env * 0.95
    s.dry[:LOOP_N, 1] += wind_bed * w_env * 1.00

    # ============================================================
    # 第一段：草堂春睡（bars 0-6, beats 0-28, 0.00-26.25s）
    # 散板感：泛音清辉、稀疏单音、按滑与揉弦、留白、远鸟轻啼
    # ============================================================
    # 远山春鸟（轻柔点缀）
    for b, pan, g in ((1.8, 0.68, 0.026), (11.2, -0.62, 0.022), (21.5, 0.58, 0.020)):
        s.add(b, music.bird(), g, pan, jitter=0.0)

    # 开头泛音散落，像晨光穿透茅屋帘缝（首拍留微弱余韵空间，无缝承接末尾悬停泛音）
    s1_harms = [
        (0.75, 74, 0.22, 0.22),    # D5 泛音
        (2.60, 79, 0.20, -0.26),   # G5 泛音
        (4.90, 83, 0.17, 0.30),    # B5 泛音
        (8.60, 76, 0.20, -0.18),   # E5 泛音
        (13.20, 86, 0.14, 0.32),   # D6 泛音
    ]
    for b, m, g, pan in s1_harms:
        s.add(b, guzheng(m, seconds=3.2, velocity=0.72, style="harm", ring_extra=1.8), g, pan, jitter=0.02)

    # 稀疏低音空弦呼吸（大梦谁先觉）
    for b, m, g in ((0.85, 43, 0.21), (7.0, 50, 0.20), (15.0, 52, 0.19), (22.0, 43, 0.21)):
        s.add(b, guzheng(m, seconds=4.5, velocity=0.68, ring_extra=2.0, bright=0.62), g, -0.24, jitter=0.015)

    # 散板主题微影（平生我自知）：按滑、揉弦、长留白，人为呼吸
    s1_motif = [
        (6.0,  69, 2.2, 0.72, dict(slide_from=-2.0, slide_dur=0.22, vibrato=0.0045)),   # A4 上滑
        (8.5,  71, 0.9, 0.65, dict()),                                                  # B4
        (9.6,  74, 3.0, 0.80, dict(vibrato=0.0055, vib_delay=0.32)),                    # D5 揉弦
        (14.0, 71, 1.3, 0.68, dict()),                                                  # B4
        (15.6, 69, 1.0, 0.62, dict()),                                                  # A4
        (16.9, 67, 1.1, 0.64, dict()),                                                  # G4
        (18.2, 64, 3.6, 0.72, dict(slide_to=-1.0, vibrato=0.0048, vib_delay=0.35)),     # E4 下滑余韵
        (23.2, 67, 1.6, 0.68, dict(slide_from=-2.0, slide_dur=0.18)),                   # G4 唤醒
        (25.0, 69, 1.3, 0.72, dict()),                                                  # A4
    ]
    for b, m, dur, vel, opts in s1_motif:
        s.add(b, guzheng(m, seconds=dur * BEAT_SEC, velocity=vel, **opts), 0.36, 0.04, jitter=0.02, is_melody=True)

    # 第 6 小节末一记轻巧花指（短刮奏），唤醒窗外日光
    s.add(26.65, guzheng_gliss(55, 74, duration=0.85, ascending=True, velocity=0.46), 0.42, jitter=0.0)

    # ============================================================
    # 第二段：窗外日迟迟（bars 7-13, beats 28-56, 26.25-52.50s）
    # 原创主题完整呈现，流水般的五声分解和弦，洞箫轻轻应答
    # ============================================================
    # 纯五声低中音分解和弦骨架（G / Em / Am(open) / D(open)）
    s2_arp = [
        (43, 50, 55, 59, 62),  # bar 7: G
        (40, 47, 52, 55, 59),  # bar 8: E
        (45, 52, 57, 62, 64),  # bar 9: A-E-A-D-E
        (50, 57, 62, 67, 69),  # bar 10: D-A-D-G-A
        (43, 50, 55, 59, 62),  # bar 11: G
        (40, 47, 52, 55, 62),  # bar 12: E
        (50, 57, 62, 67, 69),  # bar 13: D (轻微悬开蓄势进隆中对策)
    ]
    # 流水织体：每小节 8 个八分音符，带轻微时值伸缩与强弱起伏
    pattern = (0, 1, 2, 3, 4, 3, 2, 1)
    for idx, ch in enumerate(s2_arp):
        b0 = S2 + idx * 4.0
        for step, ci in enumerate(pattern):
            # 略带呼吸感：第 1、5 拍略稳，中间顺流微推
            rubato = 0.015 * np.sin(np.pi * step / 4.0)
            vel = (0.64 if step == 0 else 0.50 if step == 4 else 0.36 + 0.05 * (step % 2))
            pan = -0.34 + 0.14 * (ci % 4)
            s.add(
                b0 + step * 0.5 + rubato,
                guzheng(ch[ci], seconds=2.2 if step % 4 == 0 else 1.5, velocity=vel, ring_extra=1.2, bright=0.72),
                0.24, pan, jitter=0.008,
            )

    # 完整原创主题（Phrase A + Phrase B + Phrase A'）
    # (beat_offset, midi, dur_beats, vel, opts)
    s2_melody = [
        # Phrase A (bars 7-8, beats 0-8)
        (0.0, 69, 1.5, 0.86, dict(slide_from=-2.0, slide_dur=0.14)),   # A4 上滑
        (1.5, 71, 0.5, 0.76, dict()),                                  # B4
        (2.0, 74, 2.0, 0.92, dict(vibrato=0.0052, vib_delay=0.25)),    # D5 揉弦
        (4.0, 71, 1.0, 0.82, dict()),                                  # B4
        (5.0, 69, 0.5, 0.74, dict()),                                  # A4
        (5.5, 67, 0.5, 0.72, dict()),                                  # G4
        (6.0, 64, 2.0, 0.78, dict(vibrato=0.0046, vib_delay=0.26)),    # E4

        # Phrase B (bars 9-10, beats 8-16)
        (8.0,  67, 1.5, 0.84, dict()),                                 # G4
        (9.5,  69, 0.5, 0.76, dict()),                                 # A4
        (10.0, 71, 1.0, 0.86, dict(slide_from=-2.0, slide_dur=0.12)),  # B4
        (11.0, 76, 1.0, 0.90, dict()),                                 # E5
        (12.0, 74, 1.5, 0.92, dict(vibrato=0.0054, vib_delay=0.24)),   # D5
        (13.5, 71, 0.5, 0.76, dict()),                                 # B4
        (14.0, 69, 2.0, 0.80, dict(slide_to=-1.0, vibrato=0.0040)),    # A4 商音微叹

        # Phrase C (bars 11-12, beats 16-24)：日影渐明，推向 G5
        (16.0, 74, 1.5, 0.92, dict()),                                 # D5
        (17.5, 76, 0.5, 0.84, dict()),                                 # E5
        (18.0, 79, 1.5, 0.96, dict(vibrato=0.0054, vib_delay=0.22)),   # G5
        (19.5, 76, 0.5, 0.82, dict()),                                 # E5
        (20.0, 74, 1.0, 0.86, dict()),                                 # D5
        (21.0, 71, 1.0, 0.82, dict()),                                 # B4
        (22.0, 69, 1.0, 0.80, dict()),                                 # A4
        (23.0, 67, 1.0, 0.84, dict()),                                 # G4

        # Bar 13 (beats 24-28)：轻缓回旋，蓄势引出“隆中对策”
        (24.0, 69, 1.5, 0.82, dict(slide_from=-2.0, slide_dur=0.14)),  # A4
        (25.5, 71, 0.5, 0.78, dict()),                                 # B4
        (26.0, 74, 2.0, 0.90, dict(vibrato=0.0050, vib_delay=0.24)),   # D5
    ]
    for off, m, dur, vel, opts in s2_melody:
        s.add(S2 + off, guzheng(m, seconds=dur * BEAT_SEC, velocity=vel, **opts), 0.42, 0.08, jitter=0.010, is_melody=True)

    # Bar 11 开头一缕轻快上行刮奏，衬托日影明亮
    s.add(S2 + 15.2, guzheng_gliss(55, 74, duration=0.70, ascending=True, velocity=0.44), 0.34, jitter=0.0)

    # 洞箫轻轻应答（放在乐句留白与高音下方，绝不喧宾夺主）
    xiao_s2_replies = [
        (S2 + 6.3,  64, 1.9, 0.145),   # E4 轻叹
        (S2 + 14.0, 69, 2.2, 0.155),   # A4 呼应
        (S2 + 19.8, 67, 2.2, 0.145),   # G4 承托
        (S2 + 22.0, 69, 1.8, 0.140),   # A4
        (S2 + 24.0, 74, 3.6, 0.160),   # D5 轻衔进第三段
    ]
    for b, m, dur, g in xiao_s2_replies:
        s.add(b, music.xiao(m, dur * BEAT_SEC, breath=0.095, vib_delay=0.35), g, -0.26, jitter=0.01)

    # ============================================================
    # 第三段：隆中对策（bars 14-21, beats 56-88, 52.50-82.50s）
    # 胸有成竹，音区打开：厚实低音、摇指歌唱、适度刮奏、低鼓克制进入
    # ============================================================
    # 开场宽广上行刮奏（G2→G5）展开格局
    s.add(S3 - 0.85, guzheng_gliss(43, 79, duration=0.88, ascending=True, velocity=0.66), 0.56, jitter=0.0)

    s3_roots = [
        (43, 50, 55, 59, 62),  # bar 14: G
        (40, 47, 52, 55, 59),  # bar 15: E
        (45, 52, 57, 62, 64),  # bar 16: A
        (50, 57, 62, 67, 69),  # bar 17: D
        (43, 50, 55, 59, 67),  # bar 18: G (更开阔)
        (40, 47, 52, 59, 64),  # bar 19: E
        (45, 52, 57, 62, 69),  # bar 20: A (蓄势)
        (50, 57, 62, 67, 74),  # bar 21: D (收拢回静)
    ]
    for idx, ch in enumerate(s3_roots):
        b0 = S3 + idx * 4.0
        # 浑厚低音八度支柱（第一、三拍），奠定“定三分”的沉稳气象
        s.add(b0, guzheng(ch[0], seconds=4.0, velocity=0.96, ring_extra=1.8, bright=0.68), 0.42, -0.32, jitter=0.008)
        s.add(b0, guzheng(ch[1], seconds=3.5, velocity=0.76, ring_extra=1.5, bright=0.70), 0.25, -0.18, jitter=0.010)
        if idx < 7:
            s.add(b0 + 2.0, guzheng(ch[0], seconds=2.8, velocity=0.82, ring_extra=1.4, bright=0.64), 0.30, -0.30, jitter=0.008)
        # 流畅分解和弦推进（八分音符），第 7 小节（idx==7）开始放缓收拢
        steps = (0, 1, 2, 3, 4, 3, 2, 1) if idx < 7 else (0, 2, 3, 4)
        step_inc = 0.5 if idx < 7 else 1.0
        for s_i, ci in enumerate(steps):
            vel = 0.58 + (0.14 if s_i % 4 == 0 else 0.0)
            s.add(
                b0 + s_i * step_inc,
                guzheng(ch[ci] + (12 if ci >= 3 and idx in (4, 5) else 0), seconds=1.6, velocity=vel, ring_extra=1.0),
                0.22 if idx < 7 else 0.17,
                -0.28 + 0.14 * (ci % 4),
                jitter=0.008,
            )

        # 低鼓克制进入：沉稳如心拍，绝非战场厮杀
        if idx in (0, 1, 2, 3, 4, 5):
            g_main = 0.22 if idx < 2 else (0.30 if idx < 5 else 0.24)
            s.add(b0, music.drum(seconds=2.0, low=50), g_main, -0.05, jitter=0.004)
            if idx >= 2:
                s.add(b0 + 2.5, music.drum(seconds=1.5, low=60), g_main * 0.54, 0.12, jitter=0.005)
        elif idx == 6:
            s.add(b0, music.drum(seconds=2.2, low=48), 0.19, 0.0, jitter=0.004)

    # 主题高八度展开 + 摇指歌唱长音（核心峰位）
    s3_melody = [
        # bars 14-15：主题升八度明亮呈现，偶配中音八度厚层
        (0.0,  81, 1.5, 0.94, dict(slide_from=-2.0, slide_dur=0.14)),   # A5
        (1.5,  83, 0.5, 0.84, dict()),                                  # B5
        (2.0,  86, 2.0, 0.98, dict(trem=True, swell="arch")),           # D6 摇指打开格局！
        (4.0,  83, 1.0, 0.88, dict()),                                  # B5
        (5.0,  81, 0.5, 0.80, dict()),                                  # A5
        (5.5,  79, 0.5, 0.78, dict()),                                  # G5
        (6.0,  76, 2.0, 0.88, dict(trem=True, swell="fade")),           # E5 摇指收尾

        # bars 16-17：胸怀天下（逐级上扬）
        (8.0,  79, 1.5, 0.92, dict()),                                  # G5
        (9.5,  81, 0.5, 0.84, dict()),                                  # A5
        (10.0, 83, 1.0, 0.92, dict(slide_from=-2.0, slide_dur=0.12)),   # B5
        (11.0, 88, 1.0, 0.96, dict()),                                  # E6 亮峰
        (12.0, 86, 1.5, 0.95, dict(vibrato=0.0046, vib_delay=0.22)),    # D6
        (13.5, 83, 0.5, 0.82, dict()),                                  # B5
        (14.0, 81, 2.0, 0.90, dict(trem=True, swell="arch")),           # A5 摇指

        # bars 18-19：全曲最高点，雄浑而从容（G5 -> B5 -> D6 -> B5 -> A5 -> G5）
        (16.0, 79, 1.0, 0.94, dict()),                                  # G5
        (17.0, 83, 1.0, 0.96, dict()),                                  # B5
        (18.0, 86, 2.0, 1.00, dict(trem=True, swell="arch")),           # D6 宽阔摇指
        (20.0, 88, 1.0, 0.98, dict()),                                  # E6
        (21.0, 86, 1.0, 0.92, dict()),                                  # D6
        (22.0, 83, 1.0, 0.88, dict()),                                  # B5
        (23.0, 81, 1.0, 0.86, dict()),                                  # A5

        # bars 20-21：气定神闲，缓缓收拢回草庐
        (24.0, 79, 1.5, 0.88, dict(vibrato=0.0048, vib_delay=0.24)),    # G5
        (25.5, 76, 0.5, 0.80, dict()),                                  # E5
        (26.0, 74, 2.0, 0.88, dict(vibrato=0.0052, vib_delay=0.26)),    # D5
        (28.0, 71, 1.5, 0.78, dict()),                                  # B4
        (29.5, 69, 0.5, 0.72, dict()),                                  # A4
        (30.0, 67, 2.0, 0.76, dict(slide_to=-1.0, vibrato=0.0040)),     # G4 沉稳收下
    ]
    for off, m, dur, vel, opts in s3_melody:
        if opts.get("trem"):
            s.add(
                S3 + off,
                guzheng_tremolo(m, dur * BEAT_SEC, velocity=vel, rate_hz=13.5, swell=opts.get("swell", "arch")),
                0.56, 0.14, jitter=0.005,
            )
            # 摇指下叠加一缕低八度长单音增强木质厚度
            s.add(
                S3 + off,
                guzheng(m - 12, seconds=dur * BEAT_SEC, velocity=vel * 0.78, ring_extra=1.2),
                0.34, -0.06, jitter=0.008, is_melody=True,
            )
        else:
            s.add(S3 + off, guzheng(m, seconds=dur * BEAT_SEC, velocity=vel, **opts), 0.50, 0.14, jitter=0.009, is_melody=True)
            # 关键强拍加低八度叠奏，听感饱满立体
            if off in (0.0, 4.0, 11.0, 16.0, 20.0, 24.0):
                s.add(S3 + off, guzheng(m - 12, seconds=dur * BEAT_SEC, velocity=vel * 0.82, ring_extra=1.1), 0.30, -0.08, jitter=0.010)

    # bar 18 展开前的小段推升刮奏
    s.add(S3 + 15.3, guzheng_gliss(55, 79, duration=0.68, ascending=True, velocity=0.56), 0.42, jitter=0.0)

    # 洞箫沉稳低回的对位长音（承托“胸有成竹”的深邃）
    xiao_s3_counter = [
        (S3 + 0.0,  62, 4.0, 0.15),   # D4
        (S3 + 4.0,  64, 3.8, 0.16),   # E4
        (S3 + 8.0,  69, 3.6, 0.17),   # A4
        (S3 + 12.0, 67, 3.8, 0.16),   # G4
        (S3 + 16.0, 74, 3.8, 0.18),   # D5
        (S3 + 20.0, 71, 3.6, 0.15),   # B4
        (S3 + 24.0, 67, 4.2, 0.13),   # G4 渐弱收起
    ]
    for b, m, dur, g in xiao_s3_counter:
        s.add(b, music.xiao(m, dur * BEAT_SEC, breath=0.08, vib_delay=0.36), g, -0.32, jitter=0.01)

    # ============================================================
    # 第四段：待时而起（bars 22-25, beats 88-104, 82.50-97.50s）
    # 回到草庐安静，尾音上扬悬停（徵音 D5 + 泛音），静候叩门并自然接回开头
    # ============================================================
    # 轻柔下行刮奏作为回落的呼吸
    s.add(S4 - 0.10, guzheng_gliss(55, 76, duration=0.95, ascending=False, velocity=0.42), 0.34, jitter=0.0)
    # 远鸟轻啼呼应开篇
    s.add(S4 + 6.5, music.bird(), 0.022, -0.62, jitter=0.0)

    # 低音空弦渐渐归静
    s.add(S4 + 0.0, guzheng(43, seconds=5.0, velocity=0.66, ring_extra=2.2, bright=0.60), 0.24, -0.22, jitter=0.015)
    s.add(S4 + 8.0, guzheng(50, seconds=5.5, velocity=0.58, ring_extra=2.5, bright=0.58), 0.20, -0.18, jitter=0.015)

    # 主题最后回望：轻柔上扬，悬停在徵音 D5 / G5 泛音（未落回厚重主音，像等门外一叩）
    s4_ending = [
        (2.0,  69, 1.8, 0.72, dict(slide_from=-2.0, slide_dur=0.18, vibrato=0.0044)),   # A4 上滑
        (4.0,  71, 1.2, 0.68, dict()),                                                  # B4
        (5.5,  74, 2.6, 0.76, dict(vibrato=0.0052, vib_delay=0.28)),                    # D5
        (9.2,  71, 1.2, 0.62, dict()),                                                  # B4 轻轻回望
        (10.6, 74, 1.4, 0.68, dict(slide_from=-2.0, slide_dur=0.16)),                   # D5 上扬
        (12.2, 79, 2.8, 0.68, dict(style="harm", ring_extra=2.8)),                      # G5 泛音悬辉
    ]
    for off, m, dur, vel, opts in s4_ending:
        s.add(S4 + off, guzheng(m, seconds=dur * BEAT_SEC, velocity=vel, **opts), 0.34, 0.08, jitter=0.015, is_melody=True)

    # 尾拍柔和的 D5 徵音悬停泛音（96.0s 轻落，跨过 97.5s 循环边界自然溶入开头）
    s.add(S4 + 14.3, guzheng(74, seconds=3.6, velocity=0.66, style="harm", ring_extra=2.6), 0.26, -0.14, jitter=0.01)
    s.add(S4 + 15.1, guzheng(67, seconds=3.6, velocity=0.58, style="harm", ring_extra=2.8), 0.20, 0.14, jitter=0.01)

    # 空间混响随情绪呼吸：草庐静谧远润、对策略近清晰、结尾再归悠远
    wet_env = [
        (0.0, 0.44),
        (S2 * BEAT_SEC, 0.38),
        ((S2 + 4.0) * BEAT_SEC, 0.30),
        (S3 * BEAT_SEC, 0.24),
        ((S4 - 2.0) * BEAT_SEC, 0.26),
        ((S4 + 4.0) * BEAT_SEC, 0.42),
        (LOOP_SEC + TAIL_SEC, 0.46),
    ]
    loop_audio = s.mix(wet_env)

    # 写临时 WAV 并使用 ffmpeg 两遍 linear loudnorm 统一至 -20 LUFS / -2 dBTP
    out_m4a = OUT_DIR / "longzhong.m4a"
    with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
        wavfile.write(wav.name, RATE, (loop_audio * 0.89 * 32767).astype(np.int16))
        p1 = subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-i", wav.name,
             "-af", "loudnorm=I=-20:TP=-2:LRA=18:print_format=json", "-f", "null", "-"],
            capture_output=True, text=True, check=True,
        )
        m = json.loads(p1.stderr[p1.stderr.rfind("{") : p1.stderr.rfind("}") + 1])
        af = (
            f"loudnorm=I=-20:TP=-2:LRA=18:linear=true"
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-af", af,
             "-ar", str(RATE), "-c:a", "aac", "-b:a", "96k", "-map_metadata", "-1", str(out_m4a)],
            check=True,
        )
    print(f"已输出: {out_m4a}  (循环目标时长: {LOOP_SEC:.2f}s)")
    verify_output(out_m4a, s)


def _measure_pitch_cents(midi):
    """独立测量纯古筝单音稳态段基频，检查是否严格在 ±5 音分以内。"""
    y = guzheng(midi, seconds=1.6, velocity=0.85, vibrato=0.0, slide_from=0.0, slide_to=0.0, ring_extra=0.4)
    # 取起音后稳态窗口 (0.18s .. 0.98s)
    i0, i1 = int(0.18 * RATE), int(0.98 * RATE)
    seg = y[i0:i1] * np.hanning(i1 - i0)
    # 零填充至高分辨率 FFT + 抛物线插值
    nfft = 1 << 18
    spec = np.abs(np.fft.rfft(seg, n=nfft))
    freqs = np.fft.rfftfreq(nfft, 1.0 / RATE)
    target = hz(midi)
    mask = (freqs >= target * 0.90) & (freqs <= target * 1.10)
    idxs = np.where(mask)[0]
    peak_i = idxs[np.argmax(spec[idxs])]
    # 抛物线插值亚频点精度
    if 0 < peak_i < len(spec) - 1:
        y0, y1, y2 = np.log(spec[peak_i - 1] + 1e-12), np.log(spec[peak_i] + 1e-12), np.log(spec[peak_i + 1] + 1e-12)
        delta = 0.5 * (y0 - y2) / (y0 - 2.0 * y1 + y2 + 1e-18)
        f_est = (peak_i + delta) * RATE / nfft
    else:
        f_est = peak_i * RATE / nfft
    cents = 1200.0 * np.log2(f_est / target)
    return f_est, target, cents


def verify_output(m4a_path, score):
    print("\n=== 自查报告（基于解码后的 longzhong.m4a） ===")
    # 1. 全局 LUFS / TP / LRA
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(m4a_path),
         "-af", "loudnorm=I=-20:TP=-2:LRA=18:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    stats = json.loads(p.stderr[p.stderr.rfind("{") : p.stderr.rfind("}") + 1])
    print(f"响度 (Integrated): {stats['input_i']} LUFS (目标 -20)")
    print(f"真峰值 (TP):       {stats['input_tp']} dBTP (上限 -2)")
    print(f"动态范围 (LRA):    {stats['input_lra']} LU")

    # 2. 解码为 PCM float32 检查时长、削波、分段响度与首尾循环衔接
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(m4a_path),
             "-f", "f32le", "-ar", str(RATE), "-ac", "2", tmp.name],
            check=True,
        )
        pcm = np.fromfile(tmp.name, dtype=np.float32).reshape(-1, 2)
    dur = len(pcm) / RATE
    peak = float(np.abs(pcm).max())
    clip_cnt = int((np.abs(pcm) >= 0.999).sum())
    print(f"实测时长:          {dur:.3f} s ({len(pcm)} samples)")
    print(f"最大采样峰值:      {peak:.4f} ({20*np.log10(peak+1e-12):.2f} dBFS), 削波样点: {clip_cnt}")

    # 分段 RMS / dBFS 走势（草堂春睡、窗外日迟迟、隆中对策、待时而起）
    sections = [
        ("1. 草堂春睡", 0.0, 28 * BEAT_SEC),
        ("2. 窗外日迟迟", 28 * BEAT_SEC, 56 * BEAT_SEC),
        ("3. 隆中对策", 56 * BEAT_SEC, 88 * BEAT_SEC),
        ("4. 待时而起", 88 * BEAT_SEC, min(dur, LOOP_SEC)),
    ]
    print("\n分段响度走势 (RMS dBFS / Peak dBFS):")
    for name, t0, t1 in sections:
        seg = pcm[int(t0 * RATE) : int(t1 * RATE)]
        rms = float(np.sqrt(np.mean(seg ** 2)))
        pk = float(np.abs(seg).max())
        print(f"  {name:10s} ({t0:5.2f}–{t1:5.2f}s, {t1-t0:5.2f}s): RMS {20*np.log10(rms+1e-12):6.2f} dBFS | Peak {20*np.log10(pk+1e-12):6.2f} dBFS")

    # 3. 首尾平滑循环检查与爆音检查
    max_diff = float(np.max(np.abs(np.diff(pcm, axis=0))))
    head = pcm[: int(0.5 * RATE)]
    tail = pcm[-int(0.5 * RATE) :]
    head_rms = float(np.sqrt(np.mean(head ** 2)))
    tail_rms = float(np.sqrt(np.mean(tail ** 2)))
    boundary_jump = float(np.max(np.abs(pcm[0] - pcm[-1])))
    print("\n首尾循环与爆音检查:")
    print(f"  开头 0.5s RMS: {20*np.log10(head_rms+1e-12):.2f} dBFS | 结尾 0.5s RMS: {20*np.log10(tail_rms+1e-12):.2f} dBFS")
    print(f"  首尾 RMS 差: {abs(20*np.log10(head_rms+1e-12) - 20*np.log10(tail_rms+1e-12)):.2f} dB")
    print(f"  首尾边界跳变 max|x[0]-x[-1]|: {boundary_jump:.6f} | 全曲最大相邻采样差 max|Δx|: {max_diff:.6f}")

    # 4. 主旋律音高准确度检查（覆盖 G 宫主旋律核心音高）
    test_midis = [64, 67, 69, 71, 74, 76, 79, 81, 83, 86, 88]
    max_err = 0.0
    print("\n古筝主旋律音高检查 (稳态段基频 vs 十二平均律):")
    for m in test_midis:
        f_est, f_ref, c = _measure_pitch_cents(m)
        max_err = max(max_err, abs(c))
        print(f"  MIDI {m:2d} ({f_ref:7.2f} Hz): 实测 {f_est:7.2f} Hz | 误差 {c:+.2f} 音分")
    print(f"  最大误差: {max_err:.2f} 音分 ({'PASS' if max_err <= 5.0 else 'FAIL'} <= 5.0 音分)")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    compose_and_render()
