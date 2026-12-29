"""Composes and renders the three background tracks: original pentatonic tunes, no samples.

uv run --no-project --with numpy --with scipy python tools/music.py   (needs ffmpeg)
"""
import json
import pathlib
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

RATE = 44100
OUT = pathlib.Path(__file__).resolve().parent.parent / "mods/sanguo-status/music"
TAIL = 4.0  # seconds for the last notes to ring out, so the loop breathes
rng = np.random.default_rng(219)


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def pluck(midi, seconds, bright=0.5):
    """A zither string: Karplus-Strong, with a fractional delay to stay in tune."""
    n = int(RATE * seconds)
    period = RATE / hz(midi) - 0.5  # the averaging filter adds half a sample
    whole = int(period)
    frac = period - whole
    burst = np.zeros(n)
    noise = rng.uniform(-1, 1, whole)
    burst[:whole] = lfilter([bright], [1, bright - 1], noise)
    loss = 0.996 if midi < 60 else 0.993
    # y[k] = x[k] + loss * (average of neighbours) of y delayed by `period`
    a = np.zeros(whole + 3)
    a[0] = 1
    a[whole] -= loss * 0.5 * (1 - frac)
    a[whole + 1] -= loss * 0.5
    a[whole + 2] -= loss * 0.5 * frac
    y = lfilter([1], a, burst)
    y *= np.minimum(1, np.arange(n)[::-1] / (0.05 * RATE))
    return y / (np.abs(y).max() + 1e-9)


def flute(midi, seconds, breath=0.03):
    """A bamboo flute: soft attack, vibrato that arrives late, a little air."""
    n = int(RATE * (seconds + 0.15))
    t = np.arange(n) / RATE
    vibrato = 0.004 * np.clip((t - 0.35) / 0.5, 0, 1) * np.sin(2 * np.pi * 4.8 * t)
    phase = 2 * np.pi * np.cumsum(hz(midi) * (1 + vibrato)) / RATE
    tone = np.sin(phase) + 0.28 * np.sin(2 * phase) + 0.10 * np.sin(3 * phase)
    air = sosfilt(butter(2, [1500, 5000], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
    envelope = np.clip(t / 0.09, 0, 1) * np.clip((t[-1] - t) / 0.18, 0, 1)
    return (tone + breath * air) * envelope * 0.7


def drum(seconds=1.6, low=58):
    t = np.arange(int(RATE * seconds)) / RATE
    pitch = low * (1 + 0.9 * np.exp(-t * 28))
    skin = np.sin(2 * np.pi * np.cumsum(pitch) / RATE) * np.exp(-t * 4.2)
    stick = sosfilt(butter(2, 900, "low", fs=RATE, output="sos"), rng.normal(0, 1, len(t))) * np.exp(-t * 45)
    return skin + 0.5 * stick


class Score:
    def __init__(self, tempo, bars):
        self.beat = 60 / tempo
        self.dry = np.zeros((int(RATE * (bars * 4 * self.beat + TAIL)), 2))

    def add(self, beat, sound, gain, pan=0.0):
        start = int((beat * self.beat + rng.uniform(0, 0.008)) * RATE)
        sound = sound[: len(self.dry) - start]
        left, right = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        self.dry[start : start + len(sound), 0] += sound * gain * left
        self.dry[start : start + len(sound), 1] += sound * gain * right

    def line(self, notes, voice, gain, pan=0.0, start=0):
        """notes: (midi or None, beats) one after another."""
        beat = start
        for midi, beats in notes:
            if midi is not None:
                self.add(beat, voice(midi, beats * self.beat), gain, pan)
            beat += beats
        return beat

    def _mix(self, wet_env=None):
        n = int(RATE * 2.2)
        room = rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / RATE * 3.2)[:, None]
        room = sosfilt(butter(2, [200, 4500], "band", fs=RATE, output="sos"), room, axis=0)
        room /= np.sqrt((room**2).sum(axis=0))
        wet = np.stack([fftconvolve(self.dry[:, c], room[:, c])[: len(self.dry)] for c in (0, 1)], axis=1)
        if wet_env is None:
            dry_wet = self.dry + 0.35 * wet
        else:
            t = np.arange(len(self.dry)) / RATE
            pts = sorted(wet_env)
            w = np.full(len(self.dry), pts[0][1], dtype=np.float64)
            for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
                if t1 > t0:
                    m = (t >= t0) & (t < t1)
                    u = (t[m] - t0) / (t1 - t0)
                    w[m] = v0 + (v1 - v0) * 0.5 * (1.0 - np.cos(np.pi * u))
            w[t >= pts[-1][0]] = pts[-1][1]
            dry_wet = self.dry + w[:, None] * wet
        mix = sosfilt(butter(2, 35, "high", fs=RATE, output="sos"), dry_wet, axis=0)
        fade = np.clip(np.arange(len(mix))[::-1] / (1.5 * RATE), 0, 1)[:, None]
        return np.tanh(mix / np.percentile(np.abs(mix), 99.9) * 0.8) * fade

    def render(self, name, linear=False, wet_env=None):
        mix = self._mix(wet_env=wet_env)
        with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
            wavfile.write(wav.name, RATE, (mix * 0.89 * 32767).astype(np.int16))
            if linear:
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
            else:
                # One loudness for all three, so changing lords never jumps in volume.
                af = "loudnorm=I=-20:TP=-2:LRA=11"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-af", af,
                            "-ar", str(RATE), "-c:a", "aac", "-b:a", "96k", "-map_metadata", "-1", str(OUT / f"{name}.m4a")], check=True)
        print(f"{name}: {len(mix) / RATE:.1f}s")


def string(ring):
    return lambda midi, seconds: pluck(midi, max(ring, seconds))


def wind(seconds):
    """Autumn wind: noise through a slowly moving gust."""
    n = int(RATE * seconds)
    t = np.arange(n) / RATE
    air = sosfilt(butter(2, [250, 900], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
    gusts = 0.45 + 0.35 * np.sin(2 * np.pi * t / 7.3 - 1.2) + 0.2 * np.sin(2 * np.pi * t / 3.1)
    return air * gusts * np.clip(t / 4, 0, 1) * np.clip((t[-1] - t) / 4, 0, 1)


def bird():
    """Two or three falling chirps."""
    out = np.zeros(int(RATE * 0.9))
    for i in range(rng.integers(2, 4)):
        t = np.arange(int(RATE * 0.11)) / RATE
        phase = 2 * np.pi * np.cumsum(3300 - 7000 * t + 250 * np.sin(2 * np.pi * 28 * t)) / RATE
        at = int(RATE * 0.2 * i)
        out[at : at + len(t)] += np.sin(phase) * np.sin(np.pi * t / t[-1]) ** 2
    return out


def liubei():
    """Three scenes: the peach garden oath, the thatched cottage at Longzhong, autumn wind at Wuzhang Plains."""
    s = Score(tempo=66, bars=24)
    rolling = lambda bar, chord, gain, steps: [
        s.add(bar * 4 + i / 2, pluck(m, 3), gain * (1.4 if i == 0 else 1), -0.3)
        for i, m in enumerate((*chord, chord[3] + 12, chord[3], chord[2], chord[1])) if i in steps]
    g, e, a, d = (43, 50, 55, 59), (40, 47, 52, 55), (45, 52, 57, 62), (38, 45, 50, 57)

    # The oath, bars 0-7. The brothers come in one by one: flute, deep string, then drum and high string.
    oath = [(67, 1), (71, 1), (74, 2), (76, 1.5), (74, .5), (71, 2), (74, 1), (76, 1), (79, 2), (76, 1), (74, 1), (71, 1), (69, 1)]
    vow = [(79, 1.5), (81, .5), (83, 2), (81, 1), (79, 1), (76, 2), (74, 1), (76, 1), (79, 1), (76, 1), (74, 4)]
    s.line(oath + vow, flute, 0.30, 0.15)
    s.line(oath[6:] + vow, lambda m, sec: pluck(m - 24, max(3, sec), 0.7), 0.34, -0.15, start=8)
    s.line(vow, string(2.5), 0.24, 0.35, start=16)
    for bar, chord in enumerate((g, e, a, d, g, e, a, g)):
        rolling(bar, chord, 0.17, range(8))
        if bar >= 4:
            s.add(bar * 4, drum(1.4, 60), 0.30)
            s.add(bar * 4 + 2, drum(1.2, 68), 0.18)

    # The cottage, bars 8-15: flute over a rolling zither, birds outside.
    call = [(74, 1.5), (76, .5), (79, 2), (76, 1), (74, 1), (71, 2), (69, 1.5), (71, .5), (74, 1), (76, 1), (74, 4)]
    home = [(71, 1), (74, 1), (76, 2), (74, 1), (71, 1), (69, 2), (67, 1.5), (69, .5), (71, 1), (69, 1), (67, 4)]
    s.line(call + home, flute, 0.28, 0.15, start=32)
    for bar, chord in enumerate((g, e, a, (43, 50, 55, 62), e, d, g, g), start=8):
        rolling(bar, chord, 0.20, range(8))
    for beat, pan in ((33, .7), (39.5, -.6), (46, .5), (55, -.7), (61, .6)):
        s.add(beat, bird(), 0.035, pan)

    # Wuzhang Plains, bars 16-23: the same notes with E as home. The call from the cottage
    # returns at the end and breaks off: the work is left unfinished.
    lament = [(64, 3), (67, 1), (69, 2), (67, 2), (64, 2), (62, 2), (59, 4), (64, 2), (67, 1), (69, 1), (71, 3), (69, 1)]
    s.line(lament, lambda m, sec: flute(m, sec, 0.06), 0.27, 0.1, start=64)
    s.line([(74, 2), (76, 1), (79, 3)], lambda m, sec: flute(m, sec, 0.06), 0.15, 0.1, start=89)
    s.add(62, wind(36), 0.16)
    for bar, chord in enumerate((e, a, e, (35, 42, 47, 50), e, a, e), start=16):
        rolling(bar, chord, 0.15, (0, 2, 5) if bar < 20 else (0, 3))
    for bar in (16, 18, 20, 21, 22):
        s.add(bar * 4, drum(2.2, 46), 0.26)
    s.render("liubei")


def horns(midi, seconds):
    """War horns: three slightly detuned players an octave apart, brighter as they swell."""
    n = int(RATE * (seconds + 0.25))
    t = np.arange(n) / RATE
    swell = np.clip(t / 0.12, 0, 1) * np.clip((t[-1] - t) / 0.25, 0, 1) * (0.75 + 0.25 * np.clip(t / 0.8, 0, 1))
    out = np.zeros(n)
    for note, gain in ((midi, 1.0), (midi - 12, 0.8)):
        for cents in (-6, 0, 7):
            phase = 2 * np.pi * hz(note) * 2 ** (cents / 1200) * t + rng.uniform(0, 6.28)
            for k in range(1, 13):
                out += gain * np.sin(k * phase) / k * swell ** (1 + 0.35 * k)
    return sosfilt(butter(2, 2200, "low", fs=RATE, output="sos"), out) / 5


def gong(seconds=6.0):
    t = np.arange(int(RATE * seconds)) / RATE
    out = np.zeros(len(t))
    for ratio, gain, decay in ((1, 1, .6), (1.48, .7, .8), (2.09, .6, 1.0), (2.76, .5, 1.4), (3.61, .4, 1.9), (5.2, .3, 2.6)):
        out += gain * np.sin(2 * np.pi * 92 * ratio * t + rng.uniform(0, 6.28)) * np.exp(-t * decay)
    return out * np.clip(t / 0.03, 0, 1) / 2.5


def surf(seconds):
    """Waves on the rocks at Jieshi: noise that swells, breaks and drains."""
    n = int(RATE * seconds)
    t = np.arange(n) / RATE
    noise = rng.normal(0, 1, n)
    deep = sosfilt(butter(2, 500, "low", fs=RATE, output="sos"), noise)
    spray = sosfilt(butter(2, [900, 4000], "band", fs=RATE, output="sos"), noise)
    swell = np.maximum(0, np.sin(2 * np.pi * t / 6.3 - 0.6))
    return (1.6 * deep * (0.3 + swell) + 0.6 * spray * swell**3) * np.clip(t / 2, 0, 1) * np.clip((t[-1] - t) / 4, 0, 1)


def caocao():
    """After two of Cao Cao's poems. He views the sea, marches, loses everything at Red Cliffs,
    and starts again: the old steed in the stable still dreams of a thousand miles."""
    s = Score(tempo=76, bars=28)
    theme = [(62, 1.5), (65, .5), (67, 1), (69, 1), (72, 1.5), (69, .5), (67, 2),
             (69, 1), (67, .5), (65, .5), (67, 1), (62, 1), (60, 1), (62, 3)]
    climb = [(69, 1.5), (72, .5), (74, 2), (72, 1), (69, 1), (72, 2),
             (74, 1), (72, .5), (69, .5), (67, 1), (69, 1), (65, 1), (67, 1), (62, 2)]
    low = lambda m, sec: pluck(m - 12, max(3, sec), bright=0.7)

    def march(bar, root, power=1.0):
        for beat, skin, gain in ((0, 52, .62), (1.5, 62, .30), (2, 52, .50), (3, 62, .34), (3.5, 62, .34)):
            s.add(bar * 4 + beat, drum(1.4, skin), gain * power, 0.15 if skin > 55 else -0.1)
        for beat in (0, 2):
            s.add(bar * 4 + beat, pluck(root, 3, bright=0.8), 0.30)
            s.add(bar * 4 + beat, pluck(root + 7, 3, bright=0.8), 0.18, 0.2)

    def roll(beat, beats, gain):
        steps = int(beats * 4)
        for i in range(steps):
            s.add(beat + i / 4, drum(0.7, 74), gain * (0.25 + 0.75 * i / steps), 0.3)

    # Viewing the sea, bars 0-5: surf, one great drum, the theme low and alone.
    s.add(0, surf(23), 0.16)
    s.add(0, gong(), 0.26)
    for bar in range(6):
        s.add(bar * 4, drum(2.2, 50), 0.45)
        s.add(bar * 4, pluck(38, 5, bright=0.7), 0.30, 0.2)
    s.line(theme, low, 0.44, -0.2, start=8)
    s.line([(None, 4), (74, 4), (None, 4), (69, 4)], flute, 0.10, 0.4, start=8)
    roll(22, 2, 0.32)

    # The march, bars 6-13: horns over war drums.
    s.add(24, gong(), 0.30)
    s.line(theme + climb, low, 0.40, -0.2, start=24)
    s.line(theme + climb, horns, 0.28, 0.1, start=24)
    for bar, root in enumerate((38, 38, 45, 38, 38, 41, 36, 38), start=6):
        march(bar, root)
    roll(38, 2, 0.35)

    # Red Cliffs, bars 14-17: one blow and the army is gone. A lone string sinks, a heart still beats.
    s.add(56, drum(3, 40), 0.70)
    s.add(56, gong(8), 0.34)
    s.line([(None, 1), (62, 2), (60, 1), (57, 4), (55, 2), (53, 2), (50, 4)], string(4), 0.34, start=56)
    for beat, gain in ((64, .16), (64.5, .11), (66, .19), (66.5, .13), (68, .24), (68.5, .17), (69, .28), (69.5, .2)):
        s.add(beat, drum(1.0, 54), gain)
    roll(70, 2, 0.45)

    # The old steed, bars 18-27: the same theme, stronger than before, and this time it climbs past the top.
    beyond = [(69, 1.5), (72, .5), (74, 2), (72, 1), (74, 1), (77, 2),
              (74, 1), (77, .5), (79, .5), (81, 2), (79, 1), (77, 1), (79, 2)]
    finale = [(81, 2), (79, 1), (77, 1), (74, 4)]
    rise = theme + beyond + finale
    s.add(72, gong(), 0.36)
    s.line(rise, low, 0.40, -0.2, start=72)
    s.line(rise, horns, 0.36, 0.1, start=72)
    s.line(rise, string(2.5), 0.24, 0.35, start=72)
    s.line(beyond + finale, flute, 0.12, 0.4, start=88)
    for bar, root in enumerate((38, 38, 45, 38, 38, 41, 43, 45, 45), start=18):
        march(bar, root, 1.15)
    roll(86, 2, 0.40)
    roll(102, 2, 0.48)
    s.add(108, gong(8), 0.38)
    for beat in (108, 109, 109.5, 110):
        s.add(beat, drum(2.0, 48), 0.75)
        s.add(beat, pluck(38, 3, bright=0.8), 0.34)
    s.render("caocao")


def sunquan():
    """Three generations of Wu. Sun Ce charges and is cut down mid-phrase; Zhou Yu burns the fleet at
    Red Cliffs; old Sun Quan clings to what is left, stirring up fuss after fuss that comes to nothing."""
    s = Score(tempo=90, bars=34)
    charge = [(69, 1), (69, .5), (72, .5), (74, 1), (76, 1), (79, 1.5), (76, .5), (74, 2)]
    onward = [(76, 1), (76, .5), (79, .5), (81, 1), (79, 1), (76, 1), (74, 1), (72, 2)]
    river = [(76, 1), (79, 1), (81, 2), (79, .5), (76, .5), (74, 1), (76, 2), (72, 1), (74, 1), (76, 1), (74, 1), (72, 1), (69, 3)]
    blaze = [(81, 1.5), (84, .5), (81, 1), (79, 1), (76, 2), (79, 2), (74, 1), (76, 1), (72, 1), (74, 1), (69, 4)]
    waves = [(57, 64, 69, 72), (55, 62, 67, 72), (53, 60, 69, 72), (52, 59, 64, 71)]
    bright = lambda m, sec: pluck(m, max(1.5, sec), bright=0.85)

    def ripple(bar, chord, gain=0.17, steps=range(8)):
        w, x, y, z = chord
        for i, m in enumerate((w, x, y, z, y, x, y, z)):
            if i in steps:
                s.add(bar * 4 + i / 2, pluck(m, 2, bright=0.7), gain * (1.45 if i % 4 == 0 else 1), 0.3)
        s.add(bar * 4, pluck(w - 12, 3), gain * 1.5, -0.2)

    def roll(beat, beats, gain):
        steps = int(beats * 4)
        for i in range(steps):
            s.add(beat + i / 4, drum(0.7, 78), gain * (0.25 + 0.75 * i / steps), 0.3)

    # Sun Ce, bars 0-7: hooves from the first beat, no introduction. The last phrase never ends.
    gallop = charge + onward + charge + onward[:4]
    s.line(gallop, bright, 0.40, -0.1)
    s.line(gallop, lambda m, sec: pluck(m - 12, max(2, sec), bright=0.8), 0.32, 0.25)
    s.line(charge + onward[:4], lambda m, sec: horns(m - 12, sec), 0.24, 0.1, start=16)
    for beat in range(27):
        s.add(beat, drum(0.9, 62), 0.44 if beat % 4 == 0 else 0.30)
        s.add(beat + .5, drum(0.5, 84), 0.15, 0.2)
        s.add(beat + .75, drum(0.5, 84), 0.19, 0.2)
        if beat % 2 == 0:
            s.add(beat, pluck(45 if beat % 8 < 4 else 43, 2, bright=0.85), 0.32, -0.2)
    s.add(27, drum(2.5, 44), 0.60)
    s.line([(64, 3)], flute, 0.14, 0.2, start=29)

    # Zhou Yu at Red Cliffs, bars 8-19: the river, at ease; then the east wind, then fire.
    for bar in range(8, 20):
        ripple(bar, waves[bar % 4])
        if bar >= 12:
            for beat, gain in ((0, .32), (1.5, .20), (2, .30), (3, .22), (3.5, .22)):
                s.add(bar * 4 + beat, drum(1.2, 60 if beat in (0, 2) else 72), gain * (1.25 if bar >= 16 else 1), 0.15)
    s.line(river + blaze + blaze, flute, 0.28, -0.25, start=32)
    s.line(blaze + blaze, lambda m, sec: pluck(m - 12, max(2, sec), bright=0.8), 0.24, 0.1, start=48)
    s.add(44, wind(18), 0.13)
    roll(62, 2, 0.30)
    s.add(64, gong(), 0.28)
    s.line(blaze, lambda m, sec: horns(m - 12, sec), 0.27, 0.2, start=64)

    # Old Sun Quan, bars 20-33: two chords going round, a tune that can't get past its third note.
    for bar in range(20, 33):
        ripple(bar, waves[(bar % 2) * 3], 0.15 if bar < 28 else 0.11, range(8) if bar < 28 else (0, 3, 4))
    stuck = [(64, 1), (67, 1), (69, 2)]
    for start, gain in ((80, .24), (90, .22), (102, .20), (116, .16)):
        s.line(stuck, flute, gain, -0.25, start=start)
    # Three campaigns: his brother's charge again, each time weaker, once in the wrong key,
    # each roll of drums leading to no blow at all.
    for start, shift, notes, gain in ((84, 0, 6, .22), (96, 1, 4, .19), (108, -2, 3, .13)):
        s.line([(m - 12 + shift, b) for m, b in charge[:notes]], horns, gain, 0.2, start=start)
        for i in range(notes):
            s.add(start + i * 0.75, drum(0.8, 70), gain * 1.3 * (1 - i / notes), 0.1)
        roll(start + 3.5, 1.5, gain)
    s.add(128, wind(8), 0.09)
    s.line([(57, 2.5), (57, 3), (57, 2.5)], string(4), 0.20, start=128)
    s.render("sunquan")


def _uilleann_formant(freq, peak1, peak2, rolloff, order=3.6):
    """Warm, vocal formant envelope with gentler highs than Highland bagpipes."""
    log_f = np.log2(np.maximum(freq, 20.0))
    f1 = 0.80 * np.exp(-0.5 * ((log_f - np.log2(peak1)) / 0.58) ** 2)
    f2 = 0.42 * np.exp(-0.5 * ((log_f - np.log2(peak2)) / 0.52) ** 2)
    lp = 1.0 / (1.0 + (freq / rolloff) ** order)
    nyq = np.clip((RATE * 0.44 - freq) / 1500.0, 0.0, 1.0)
    return (0.58 + f1 + f2) * lp * nyq


def uilleann_drone(midi, seconds, detune_cents=0.0, register="baritone", swell_in=2.8, fade_out=4.0):
    """One uilleann pipe drone (D2 bass, D3 baritone, D4 tenor): soft, woody, unobtrusive bed."""
    n = int(RATE * seconds)
    t = np.arange(n) / RATE
    base = hz(midi) * 2 ** (detune_cents / 1200.0)
    scoop = 1.0 - 0.010 * np.exp(-t / 0.70) if swell_in > 0 else 1.0
    drift = 1.0 + 0.00035 * np.sin(2 * np.pi * 0.14 * t + detune_cents)
    freq = base * scoop * drift
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    cfg = {
        "bass": (26, 0.90, 320, 620, 1050),
        "baritone": (20, 0.88, 520, 960, 1650),
        "tenor": (14, 0.92, 680, 1280, 2100),
    }
    max_k, slope, p1, p2, roll = cfg[register]
    max_k = min(max_k, int(RATE * 0.44 / base))
    out = np.zeros(n)
    for k in range(1, max_k + 1):
        amp = (1.0 / (k ** slope)) * _uilleann_formant(k * base, p1, p2, roll)
        if k in (1, 2):
            amp *= 1.15
        out += amp * np.sin(k * phase + k * 0.29)
    out = np.tanh(out * 0.42)
    air = sosfilt(butter(2, [400, 1600], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
    out = out + 0.010 * air
    env = np.ones(n)
    if swell_in > 0:
        env *= np.clip(t / swell_in, 0, 1) ** 1.6
    if fade_out > 0:
        env *= np.clip((seconds - t) / fade_out, 0, 1) ** 1.5
    return (out / (np.abs(out).max() + 1e-9)) * env


def uilleann_regulator(midi, seconds, attack=0.09, release=0.35):
    """Stopped-pipe regulator voice: hollow-warm, mellow chord pad brushed beneath the chanter."""
    n = int(RATE * (seconds + release))
    t = np.arange(n) / RATE
    freq = hz(midi) * (1.0 + 0.0004 * np.sin(2 * np.pi * 0.21 * t))
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    out = np.zeros(n)
    max_k = min(10, int(RATE * 0.44 / hz(midi)))
    for k in range(1, max_k + 1):
        # Stopped-key timbre leans gently warmer on fundamental and odd harmonics.
        wt = 1.0 if k % 2 == 1 else 0.72
        amp = (wt / (k ** 0.95)) * _uilleann_formant(k * hz(midi), 620, 1180, 1850)
        out += amp * np.sin(k * phase + k * 0.41)
    out = np.tanh(out * 0.45)
    env = np.clip(t / attack, 0, 1) ** 1.3 * np.clip((t[-1] - t) / release, 0, 1) ** 1.5
    return (out / (np.abs(out).max() + 1e-9)) * env


def _uilleann_ornaments(midi, dur, orn):
    """Return list of (seg_dur, seg_midi) for Irish slow-air ornaments on a single note."""
    if not orn:
        return [(dur, midi)]
    # Neighbor pitches kept gently diatonic inside D Dorian (D, E, F, G, A, B, C).
    dorian = [62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84, 86]
    idx = min(range(len(dorian)), key=lambda i: abs(dorian[i] - midi))
    up1 = dorian[min(idx + 1, len(dorian) - 1)]
    up2 = dorian[min(idx + 2, len(dorian) - 1)]
    dn1 = dorian[max(idx - 1, 0)]
    if orn == "cut":
        g = min(0.026, dur * 0.18)
        return [(g, up1), (dur - g, midi)]
    if orn == "tap":
        g = min(0.028, dur * 0.18)
        return [(g, dn1), (dur - g, midi)]
    if orn == "roll":
        g = min(0.024, dur * 0.08)
        mid = min(0.036, dur * 0.12)
        return [(g, up1), (mid, midi), (g, dn1), (dur - 2 * g - mid, midi)]
    if orn == "cran":
        # Signature Low-D rattling ornament (rapid G/F/E strikes against D4).
        g = min(0.022, dur * 0.06)
        seq = (69, 62, 67, 62, 65, 62) if midi == 62 else (up2, midi, up1, midi)
        total = g * len(seq)
        return [(g, p) for p in seq] + [(dur - total, midi)]
    return [(dur, midi)]


def uilleann_chanter(notes, beat_sec, fade_in=0.055, fade_out=0.14):
    """Expressive 2-octave (D4..D6) uilleann pipe chanter phrase.

    notes: list of (midi, beats) or (midi, beats, opts_dict) supporting:
      orn ('cut' | 'tap' | 'roll' | 'cran'), slide_in, slide_out (semitones),
      vib (bool; delayed finger/bag vibrato), gain (gentle pressure contour).
    """
    glide_s = 0.011
    total_beats = sum(item[1] for item in notes)
    n = int(round(total_beats * beat_sec * RATE))
    freq = np.empty(n)
    amp = np.ones(n)
    t_all = np.arange(n) / RATE

    cursor = 0.0
    last_f = None
    for item in notes:
        if len(item) == 3:
            midi, beats, opts = item
        else:
            midi, beats = item
            opts = {}
        dur = beats * beat_sec
        base_f = hz(midi)
        orn = opts.get("orn")
        segs = _uilleann_ornaments(midi, dur, orn)
        note_i0 = int(round(cursor * RATE))
        note_i1 = min(n, int(round((cursor + dur) * RATE)))
        gain = opts.get("gain", 1.0)
        amp[note_i0:note_i1] = gain

        local_t0 = cursor
        for s_idx, (sdur, smidi) in enumerate(segs):
            i0 = int(round(local_t0 * RATE))
            i1 = n if (cursor + dur >= total_beats * beat_sec - 1e-6 and s_idx == len(segs) - 1) else min(n, int(round((local_t0 + sdur) * RATE)))
            if i1 <= i0:
                local_t0 += sdur
                continue
            tf = hz(smidi)
            freq[i0:i1] = tf
            if last_f is not None:
                gn = min(max(1, int(glide_s * RATE)), i1 - i0)
                ramp = 0.5 * (1 - np.cos(np.pi * np.arange(1, gn + 1) / gn))
                freq[i0 : i0 + gn] = last_f + (tf - last_f) * ramp
            last_f = tf
            local_t0 += sdur

        # Vocal entry slide (only when there is room on the note).
        slide_in = opts.get("slide_in", 0.0)
        if slide_in and note_i1 - note_i0 > int(0.10 * RATE):
            sn = min(int(0.11 * RATE), (note_i1 - note_i0) // 3)
            # Start glide after any short leading ornament so cuts stay crisp.
            offset = 0 if not orn else int(min(0.030, dur * 0.16) * RATE)
            s0 = note_i0 + offset
            s1 = min(note_i1, s0 + sn)
            if s1 > s0:
                u = np.linspace(0, 1, s1 - s0)
                bend = slide_in * (1 - u) ** 2.0
                freq[s0:s1] *= 2 ** (bend / 12.0)

        # Gentle sighing exit slide at phrase endings.
        slide_out = opts.get("slide_out", 0.0)
        if slide_out and note_i1 - note_i0 > int(0.18 * RATE):
            sn = min(int(0.16 * RATE), (note_i1 - note_i0) // 3)
            s0 = note_i1 - sn
            u = np.linspace(0, 1, note_i1 - s0)
            freq[s0:note_i1] *= 2 ** ((slide_out * u ** 1.8) / 12.0)

        # Delayed finger/bag vibrato on sustained slow-air notes (never shakes on attack).
        use_vib = opts.get("vib", dur >= 1.25 * beat_sec)
        if use_vib and note_i1 - note_i0 > int(0.45 * RATE):
            nt = np.arange(note_i1 - note_i0) / RATE
            delay = 0.34
            ramp = np.clip((nt - delay) / 0.42, 0, 1) ** 1.4
            vib_depth = 0.0062  # ~10.7 cents peak gentle singing vibrato
            # Smooth out vibrato slightly during phrase-end release.
            tail_taper = np.clip((nt[-1] - nt) / 0.22, 0.2, 1.0)
            vib = vib_depth * ramp * tail_taper * np.sin(2 * np.pi * 4.7 * (nt - delay))
            freq[note_i0:note_i1] *= 1.0 + vib

        cursor += dur

    # Subtle overall breathing/pressure contour (tiny smooth drift).
    drift = 1.0 + 0.0003 * np.sin(2 * np.pi * 0.19 * t_all)
    freq *= drift
    phase = 2 * np.pi * np.cumsum(freq) / RATE

    # Smooth the per-note pressure/gain changes so transitions never click.
    smooth_n = max(1, int(0.06 * RATE))
    amp = np.convolve(np.pad(amp, (smooth_n // 2, smooth_n - 1 - smooth_n // 2), mode="edge"),
                      np.ones(smooth_n) / smooth_n, mode="valid")

    # Warm, sweet conical-bore vocal spectrum (gentler highs than Highland bagpipe).
    out = np.zeros(n)
    max_k = 12
    for k in range(1, max_k + 1):
        fk = k * freq
        base_decay = 1.0 / (k ** 0.88)
        if k == 1:
            base_decay *= 1.18
        elif k == 2:
            base_decay *= 1.08
        elif k == 3:
            base_decay *= 0.86
        out += base_decay * _uilleann_formant(fk, 760, 1480, 2350, order=3.4) * np.sin(k * phase + k * 0.17)

    out = np.tanh(out * 0.52)
    air = sosfilt(butter(2, [750, 2600], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
    out = out + 0.014 * air

    # Keep lower octave rich and rounded, upper octave luminous without piercing.
    reg_trim = (hz(69) / freq) ** 0.10
    env = np.clip(t_all / fade_in, 0, 1) ** 1.3 * np.clip((t_all[-1] - t_all) / fade_out, 0, 1) ** 1.4
    out = out * amp * reg_trim * env
    return out / (np.abs(out).max() + 1e-9)


def guanhai():
    """Cao Cao's 'Viewing the Sea' (Guan Canghai) arranged as an Irish uilleann-pipe slow air.

    Key: D Dorian (D, E, F, G, A, B, C; A=440 equal temperament to blend cleanly with pluck & horns).
    Drones: D2 (73.42 Hz), D3 (146.83 Hz), D4 (293.66 Hz) — soft woody bed.
    Chanter: 2-octave D4..D6 (MIDI 62..86), warm vocal timbre, expressive breathing & ornaments.
    Regulators add mellow chordal warmth in the climax and closing sigh. Tempo: 64 BPM, 94.0 s.
    """
    bars = 24
    s = Score(tempo=64, bars=bars)
    total_s = bars * 4 * s.beat + TAIL
    # Section start beats (variables keep every layer aligned when breaths change).
    s1, s2, s3 = 0.0, 28.0, 44.0
    breath_b0, breath_b1 = s3 + 16.0, s3 + 17.0  # 1-beat held breath before climax D6
    s4 = breath_b1
    s5 = s4 + 20.0

    # Soft D2 / D3 / D4 uilleann drones throughout — subtle warm foundation, never overpowering.
    s.add(s1, uilleann_drone(38, total_s, detune_cents=-0.4, register="bass", swell_in=3.0, fade_out=4.4), 0.088, -0.05)
    s.add(s1, uilleann_drone(50, total_s, detune_cents=-0.9, register="baritone", swell_in=2.7, fade_out=4.1), 0.064, -0.24)
    s.add(s1, uilleann_drone(62, total_s, detune_cents=+1.1, register="tenor", swell_in=2.4, fade_out=3.8), 0.040, +0.24)

    # 1. 东临碣石，以观沧海 (bars 0-5): sea & drones swell; two breathing slow-air phrases.
    phrase1 = [
        (62, 2.5, dict(slide_in=-2, orn="cran", gain=0.92)),
        (65, 1.0, dict(orn="cut")),
        (67, 0.5, dict(gain=0.96)),
        (69, 2.0, dict(orn="roll", vib=True, gain=1.04)),
        (67, 0.5, dict()),
        (65, 0.5, dict(orn="tap")),
        (62, 1.0, dict(slide_out=-1, gain=0.86)),
    ]
    phrase2 = [
        (69, 1.4, dict(slide_in=-2, gain=0.96)),
        (72, 1.5, dict(orn="cut", vib=True, gain=1.02)),
        (74, 2.5, dict(orn="roll", vib=True, gain=1.06)),
        (72, 0.5, dict()),
        (71, 0.5, dict(orn="tap")),
        (69, 1.6, dict(vib=True, gain=0.98)),
        (67, 1.0, dict(orn="cut")),
        (65, 0.5, dict()),
        (62, 1.5, dict(orn="cran", slide_out=-1, vib=True, gain=0.88)),
    ]

    # 2. 水何澹澹，山岛竦峙；树木丛生，百草丰茂 (bars 6-9): horizon widens with warm pluck bed.
    phrase3 = [
        (74, 2.0, dict(orn="cut", vib=True, gain=1.02)),
        (76, 1.0, dict()),
        (77, 1.0, dict(orn="cut")),
        (79, 2.0, dict(orn="roll", vib=True, gain=1.06)),
        (77, 1.0, dict()),
        (74, 1.0, dict(orn="tap")),
        (71, 1.5, dict(slide_in=-2, vib=True, gain=1.00)),
        (74, 1.5, dict(orn="cut")),
        (76, 1.0, dict()),
        (74, 1.0, dict(orn="cut")),
        (72, 1.0, dict()),
        (69, 1.2, dict(vib=True, slide_out=-2, gain=0.90)),
    ]

    # 3. 秋风萧瑟，洪波涌起 (bars 10-13): wind & drums rise; melody climbs through G5 -> A5.
    phrase4 = [
        (69, 1.0, dict(orn="cut", gain=1.02)),
        (72, 1.0, dict(orn="cut")),
        (74, 1.5, dict(orn="roll", vib=True, gain=1.06)),
        (72, 0.5, dict()),
        (74, 1.0, dict(orn="tap")),
        (77, 1.5, dict(orn="cut", vib=True, gain=1.08)),
        (79, 1.5, dict(orn="cut", gain=1.08)),
        (81, 2.0, dict(orn="roll", vib=True, gain=1.10)),
        (79, 0.5, dict()),
        (77, 0.5, dict(orn="tap")),
        (74, 1.0, dict(orn="cut")),
        (76, 1.0, dict(orn="cut")),
        (77, 1.0, dict()),
        (79, 1.0, dict(orn="cut", gain=1.08)),
        (81, 1.0, dict(slide_in=-2, gain=1.12)),
    ]

    # 4. 日月之行，若出其中；星汉灿烂，若出其里 (bars 14-18): luminous D6 peak above horns & drums.
    phrase5 = [
        (86, 2.0, dict(slide_in=-2, orn="cut", vib=True, gain=1.12)),
        (84, 1.0, dict(orn="tap")),
        (81, 1.0, dict(orn="cut")),
        (79, 1.5, dict(orn="roll", vib=True, gain=1.08)),
        (81, 0.5, dict()),
        (84, 1.0, dict(orn="cut", gain=1.10)),
        (81, 1.0, dict(orn="tap")),
        (86, 1.5, dict(orn="cut", vib=True, gain=1.12)),
        (84, 0.5, dict()),
        (81, 1.0, dict(orn="roll", gain=1.08)),
        (77, 1.0, dict(orn="cut")),
        (79, 1.0, dict(orn="cut")),
        (77, 1.0, dict(orn="tap")),
        (74, 1.0, dict(orn="cut")),
        (76, 1.0, dict(slide_in=-2)),
        (74, 3.5, dict(orn="roll", vib=True, slide_out=-1, gain=1.04)),
    ]

    # 5. 幸甚至哉，歌以咏志 (bars 19-20): hushed return to Low D4 before sea & drones close.
    phrase6 = [
        (69, 1.5, dict(slide_in=-2, vib=True, gain=0.92)),
        (67, 1.0, dict(orn="cut")),
        (65, 1.0, dict(orn="tap")),
        (64, 0.5, dict()),
        (62, 4.0, dict(orn="cran", vib=True, slide_out=-1, gain=0.84)),
    ]

    chanter_phrases = [
        (s1 + 4.0, phrase1, 0.145, 0.055, 0.18),
        (s1 + 14.0, phrase2, 0.145, 0.050, 0.22),  # 2.0-beat breath after phrase1, 3.0b before s2
        (s2, phrase3, 0.165, 0.045, 0.16),
        (s3, phrase4, 0.230, 0.040, 0.10),
        (s4, phrase5, 0.340, 0.035, 0.22),         # erupts after 1.0-beat held breath
        (s5, phrase6, 0.135, 0.070, 0.42),
    ]
    for start_b, notes, gain, fi, fo in chanter_phrases:
        s.add(start_b, uilleann_chanter(notes, s.beat, fade_in=fi, fade_out=fo), gain, 0.03)

    # Sea layer: calm on the shore at Jieshi, surging through the autumn gale and climax.
    s.add(s1, surf(total_s), 0.080, 0.0)
    s.add(s3 - 2.0, surf(38), 0.14, -0.18)
    s.add(s3, surf(36), 0.11, +0.20)

    # Section 2: gentle D / C / G / D bass pluck & sparse rolling zither.
    sec2_chords = (
        (38, 45, 50),        # D5
        (36, 43, 48),        # C5
        (43, 50, 55, 59),    # G (Dorian bright raised 6th: B)
        (38, 45, 50),        # D5
    )
    for idx, chord in enumerate(sec2_chords):
        b0 = s2 + idx * 4
        s.add(b0, pluck(chord[0], 3.8, bright=0.44), 0.30, -0.24)
        s.add(b0 + 2, pluck(chord[1], 3.0, bright=0.42), 0.20, +0.24)
        for i, m in enumerate(chord[:3]):
            s.add(b0 + i * 1.0, pluck(m + 12, 2.8, bright=0.38), 0.11, -0.35 + i * 0.35)

    # Section 3: autumn wind, rolling war drums, F / G / C / A5 ostinato.
    s.add(s3 - 2.0, wind(36), 0.18, -0.12)
    storm_roots = (41, 43, 36, 45)  # F2, G2, C2, A2 (open fifths, zero clash with D drone)
    for idx, root in enumerate(storm_roots):
        b0 = s3 + idx * 4
        power = 0.56 + 0.08 * idx
        for beat, skin, gain, pan in ((0, 48, 0.52, -0.12), (1.5, 60, 0.24, 0.20),
                                      (2, 50, 0.44, -0.10), (3, 60, 0.26, 0.20), (3.5, 56, 0.24, 0.14)):
            s.add(b0 + beat, drum(1.6, skin), gain * power, pan)
        for beat in (0, 2):
            s.add(b0 + beat, pluck(root, 3.0, bright=0.58), 0.25 * power, -0.24)
            s.add(b0 + beat, pluck(root + 7, 2.8, bright=0.54), 0.15 * power, +0.24)
    # Drum roll finishes strictly before the held breath at breath_b0.
    for i in range(8):
        s.add(s3 + 12.75 + i / 4, drum(0.7, 68), 0.30 * (0.3 + 0.7 * i / 8), 0.24)

    # Section 4: sun, moon & stars — erupts after the breath; warm low-end backing keeps D6 clear.
    s.add(s4, gong(7.5), 0.22, 0.0)
    s.add(s4 + 16, gong(8.0), 0.20, 0.0)
    horn_pillars = [
        (0, 50, 4, 0.19), (0, 57, 4, 0.12),    # D5
        (4, 48, 4, 0.19), (4, 55, 4, 0.12),    # C5
        (8, 41, 4, 0.21), (8, 48, 4, 0.13),    # F5
        (12, 43, 2, 0.20), (12, 50, 2, 0.13),  # G5 -> A5 lift
        (14, 45, 2, 0.22), (14, 52, 2, 0.14),
        (16, 50, 4, 0.22), (16, 57, 4, 0.14),  # D5 monument
    ]
    for off_b, midi, dur_b, gain in horn_pillars:
        s.add(s4 + off_b, horns(midi, dur_b * s.beat), gain, -0.26 if midi < 53 else 0.26)

    # Subtle uilleann regulator chords cradling the climax and closing verse.
    reg_chords = [
        (s4, 4.0, (50, 57, 62), 0.044),      # D
        (s4 + 4, 4.0, (48, 55, 60), 0.042),  # C
        (s4 + 8, 4.0, (53, 57, 60), 0.040),  # F
        (s4 + 12, 2.0, (55, 59, 62), 0.040), # G
        (s4 + 14, 2.0, (52, 57, 64), 0.044), # A5
        (s4 + 16, 4.0, (50, 57, 62), 0.046), # D
        (s5, 4.0, (50, 57, 62), 0.036),      # gentle D outro pad
        (s5 + 4, 4.5, (50, 57), 0.026),
    ]
    for start_b, dur_b, notes, gain in reg_chords:
        for i, m in enumerate(notes):
            s.add(start_b, uilleann_regulator(m, dur_b * s.beat), gain, -0.22 + i * 0.22)

    climax_roots = ((38, 4), (36, 4), (41, 4), (43, 2), (45, 2), (38, 4))
    c_beat = s4
    for root, dur_b in climax_roots:
        for step in range(0, dur_b, 2):
            b = c_beat + step
            s.add(b, pluck(root, 3.4, bright=0.58), 0.28, -0.28)
            s.add(b, pluck(root + 7, 3.2, bright=0.52), 0.16, +0.28)
        c_beat += dur_b

    for idx in range(4):
        b0 = s4 + idx * 4
        for beat, skin, gain, pan in ((0, 44, 0.62, -0.14), (1, 56, 0.26, 0.22), (1.5, 62, 0.22, 0.24),
                                      (2, 48, 0.52, -0.12), (3, 58, 0.28, 0.20), (3.5, 58, 0.26, 0.24)):
            s.add(b0 + beat, drum(1.9, skin), gain, pan)
    s.add(s4 + 16, drum(2.6, 44), 0.66, 0.0)
    s.add(s4 + 18, drum(2.2, 48), 0.34, 0.0)

    # Section 5: one quiet low D zither resonance to anchor the closing sigh.
    s.add(s5, pluck(38, 5.0, bright=0.35), 0.14, 0.0)
    s.add(s5 + 4, pluck(38, 6.0, bright=0.30), 0.10, 0.0)

    # Smoothly hush all layers during the 1-beat breath before s4 so only faint drone & tail remain.
    bt0, bt1 = breath_b0 * s.beat, breath_b1 * s.beat
    duck_t = np.arange(len(s.dry)) / RATE
    duck = np.ones(len(s.dry))
    pre = (duck_t >= bt0 - 0.16) & (duck_t < bt0)
    duck[pre] = 0.08 + 0.92 * 0.5 * (1.0 + np.cos(np.pi * (duck_t[pre] - (bt0 - 0.16)) / 0.16))
    hold = (duck_t >= bt0) & (duck_t < bt1 - 0.04)
    duck[hold] = 0.08
    rise = (duck_t >= bt1 - 0.04) & (duck_t < bt1)
    duck[rise] = 0.08 + 0.92 * 0.5 * (1.0 - np.cos(np.pi * (duck_t[rise] - (bt1 - 0.04)) / 0.04))
    s.dry *= duck[:, None]

    # Distance reverb: distant/spacious solo intro, tight/close climax, receding misty outro.
    wet_env = [
        (0.0, 0.56),
        ((s2 - 2.0) * s.beat, 0.56),
        ((s2 + 2.0) * s.beat, 0.42),
        (s3 * s.beat, 0.40),
        ((s4 - 1.5) * s.beat, 0.34),
        (s4 * s.beat, 0.20),
        ((s5 - 1.5) * s.beat, 0.20),
        ((s5 + 3.0) * s.beat, 0.50),
        (total_s, 0.58),
    ]
    s.render("guanhai", linear=True, wet_env=wet_env)


def guqin(midi, seconds, style="open", slide_from=0.0, vibrato=0.0):
    """Guqin plucked silk string: 'open' (散音), 'harm' (泛音), or 'stop' (按音/走手音).

    slide_from: semitone offset to slide from (绰/注). vibrato: left-hand depth (吟/猱).
    """
    n = int(RATE * (seconds + (0.6 if style == "harm" else 0.45)))
    t = np.arange(n) / RATE
    base = hz(midi)
    if style == "harm":
        freq = np.full(n, base)
        phase = 2 * np.pi * base * t
        out = (
            np.sin(phase) * np.exp(-t * 0.95)
            + 0.22 * np.sin(2 * phase + 0.3) * np.exp(-t * 2.1)
            + 0.05 * np.sin(3 * phase + 0.7) * np.exp(-t * 4.0)
        )
        env = np.clip(t / 0.008, 0, 1) * np.clip((t[-1] - t) / 0.35, 0, 1)
        return (out * env) / (np.abs(out * env).max() + 1e-9)

    # Slight downward settle on strong open plucks; smooth vocal slide (绰/注) for stopped notes.
    slide = slide_from * np.exp(-t / 0.14) if slide_from else 0.0
    settle = 0.004 * np.exp(-t * 14.0) if style == "open" else 0.0
    vib = vibrato * np.clip((t - 0.22) / 0.32, 0, 1) * np.sin(2 * np.pi * 4.2 * (t - 0.22)) if vibrato else 0.0
    freq = base * (2 ** (slide / 12.0)) * (1.0 + settle + vib)
    phase = 2 * np.pi * np.cumsum(freq) / RATE

    # Warm silk-string harmonic series: open string rings longer and deeper; stopped is woodier.
    decay_base = 0.52 if style == "open" else 0.72
    max_k = min(14, int(RATE * 0.42 / base))
    out = np.zeros(n)
    for k in range(1, max_k + 1):
        w = 1.0 / (k ** (0.95 if style == "open" else 1.05))
        if style == "open" and k == 1:
            w *= 1.25
        out += w * np.sin(k * phase + k * 0.23) * np.exp(-t * (decay_base + 0.28 * (k - 1)))

    # Soft silk-and-nail attack transient (and faint finger-on-lacquer noise on slides).
    noise = sosfilt(butter(2, [450, 2200], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
    atk_n = noise * np.exp(-t * 36.0) * 0.22
    if slide_from:
        atk_n += noise * np.exp(-t * 8.5) * 0.06
    out = np.tanh((out + atk_n) * 0.75)
    env = np.clip(t / 0.010, 0, 1) * np.clip((t[-1] - t) / 0.28, 0, 1)
    return (out * env) / (np.abs(out * env).max() + 1e-9)


def xiao(midi, seconds, breath=0.09, vib_delay=0.35):
    """Chinese vertical bamboo flute (洞箫): darker, hollower, breathier than dizi/flute."""
    n = int(RATE * (seconds + 0.28))
    t = np.arange(n) / RATE
    vib = 0.0048 * np.clip((t - vib_delay) / 0.45, 0, 1) * np.sin(2 * np.pi * 4.3 * (t - vib_delay))
    freq = hz(midi) * (1.0 + vib)
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    tone = np.sin(phase) + 0.17 * np.sin(2 * phase + 0.2) + 0.045 * np.sin(3 * phase + 0.5)
    tone = sosfilt(butter(2, 1850, "low", fs=RATE, output="sos"), tone)
    air = sosfilt(butter(2, [650, 2600], "band", fs=RATE, output="sos"), rng.normal(0, 1, n))
    env = np.clip(t / 0.14, 0, 1) ** 1.3 * np.clip((t[-1] - t) / 0.26, 0, 1) ** 1.4
    out = (tone + breath * air) * env
    return out / (np.abs(out).max() + 1e-9)


def bianzhong(midi, seconds=4.8):
    """Tuned bronze chime bell (编钟): stately inharmonic overtones, almond-bell shimmer, long tail."""
    n = int(RATE * seconds)
    t = np.arange(n) / RATE
    base = hz(midi)
    partials = (
        (1.000, 1.00, 0.55),
        (1.003, 0.32, 0.62),  # gentle bronze doublet shimmer
        (2.002, 0.44, 1.05),
        (2.758, 0.26, 1.65),
        (3.012, 0.14, 2.15),
        (4.070, 0.09, 3.00),
    )
    out = np.zeros(n)
    for ratio, gain, decay in partials:
        if base * ratio < RATE * 0.44:
            out += gain * np.sin(2 * np.pi * base * ratio * t + rng.uniform(0, 6.28)) * np.exp(-t * decay)
    strike = sosfilt(butter(2, [900, 3200], "band", fs=RATE, output="sos"), rng.normal(0, 1, n)) * np.exp(-t * 55)
    out = (out + 0.18 * strike) * np.clip(t / 0.006, 0, 1) * np.clip((t[-1] - t) / 0.45, 0, 1)
    return out / (np.abs(out).max() + 1e-9)


def sheng(midi, seconds, attack=0.11, release=0.22):
    """Chinese bamboo mouth organ (笙): sweet free-reed shimmer for open-fifth banquet harmony."""
    n = int(RATE * (seconds + release))
    t = np.arange(n) / RATE
    base = hz(midi)
    freq = base * (1.0 + 0.0005 * np.sin(2 * np.pi * 0.4 * t))
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    max_k = min(12, int(RATE * 0.44 / base))
    out = np.zeros(n)
    for k in range(1, max_k + 1):
        fk = k * base
        log_f = np.log2(max(fk, 20.0))
        formant = 0.55 + 0.75 * np.exp(-0.5 * ((log_f - np.log2(1650)) / 0.65) ** 2)
        lp = 1.0 / (1.0 + (fk / 3200.0) ** 3.0)
        out += (formant * lp / (k ** 0.85)) * np.sin(k * phase + k * 0.31)
    out = np.tanh(out * 0.52)
    env = np.clip(t / attack, 0, 1) ** 1.2 * np.clip((t[-1] - t) / release, 0, 1) ** 1.4
    return (out * env) / (np.abs(out * env).max() + 1e-9)


def duange():
    """Cao Cao's 'Short Song Style' (短歌行): traditional Chinese ensemble (guqin, xiao, se, sheng, bianzhong, jiangu).

    Key: D Yu pentatonic (D, F, G, A, C; relative to F Gong). No bagpipes, no Western chord beds.
    Tempo: 66 BPM, 24 bars (+4s tail) = 91.3s.
    """
    s = Score(tempo=66, bars=24)

    def qin_line(notes, gain, pan=-0.12, start=0):
        beat = start
        for item in notes:
            midi, dur = item[0], item[1]
            opts = item[2] if len(item) == 3 else {}
            if midi is not None:
                s.add(beat, guqin(midi, dur * s.beat, **opts), gain, pan)
            beat += dur
        return beat

    def xiao_line(notes, gain, pan=0.14, start=0, breath=0.09):
        beat = start
        for midi, dur in notes:
            if midi is not None:
                s.add(beat, xiao(midi, dur * s.beat, breath=breath), gain, pan)
            beat += dur
        return beat

    # 1. 对酒当歌，人生几何！譬如朝露，去日苦多。(bars 0-5, beats 0-24)
    # Iconic 4-note opening motif: A3 -> D4 (slide) -> C4 -> A3, lingering unresolved on A3.
    theme_a = [
        (57, 1.5, dict(style="open")),
        (62, 1.5, dict(style="stop", slide_from=-2, vibrato=0.006)),
        (60, 1.0, dict(style="stop")),
        (57, 2.0, dict(style="stop", vibrato=0.009)),
        (55, 1.0, dict(style="open")),
        (53, 1.0, dict(style="stop", slide_from=2)),
        (50, 2.0, dict(style="open")),
        (None, 2.0),
    ]
    theme_b = [
        (62, 1.5, dict(style="stop", slide_from=-2, vibrato=0.005)),
        (65, 1.5, dict(style="stop", vibrato=0.007)),
        (62, 1.0, dict(style="stop")),
        (60, 1.5, dict(style="stop")),
        (57, 1.0, dict(style="open")),
        (55, 1.5, dict(style="stop", slide_from=2, vibrato=0.007)),
        (57, 2.5, dict(style="stop", vibrato=0.010)),
        (None, 1.5),
    ]
    qin_line(theme_a + theme_b, 0.34, pan=-0.10, start=0)
    # Quiet low open D3 drone resonance at bar 0 and bar 3 for wine-warmed nocturnal space.
    s.add(0, guqin(50, 6.0, style="open"), 0.14, -0.25)
    s.add(12, guqin(57, 5.0, style="open"), 0.12, -0.25)
    s.add(20, bianzhong(74, 5.0), 0.06, 0.25)

    # 2. 慨当以慷，忧思难忘。何以解忧？唯有杜康。青青子衿，悠悠我心。(bars 6-10, beats 24-44)
    xiao_s2 = [
        (69, 1.5), (74, 1.5), (72, 1.0),    # bar 6: xiao answers with the theme an octave up
        (69, 2.0), (67, 1.0), (65, 1.0),    # bar 7
        (62, 2.0), (None, 2.0),             # bar 8: sigh & wait for guqin's reply
        (67, 1.5), (69, 1.5), (65, 1.0),    # bar 9: 青青子衿 (yearning lift)
        (62, 2.0), (64, 0.5), (62, 1.5),    # bar 10: sparing 变宫 E4 sigh back to D4
    ]
    xiao_line(xiao_s2, 0.22, pan=0.14, start=24, breath=0.11)
    # Guqin dialogue responses in the breaths and low open pillars.
    qin_line([
        (50, 4.0, dict(style="open")),
        (57, 4.0, dict(style="open")),
        (53, 1.5, dict(style="stop", slide_from=-2)), (55, 1.0, dict(style="open")), (57, 1.5, dict(style="stop", vibrato=0.008)),
        (50, 4.0, dict(style="open")),
        (57, 4.0, dict(style="open")),
    ], 0.24, pan=-0.16, start=24)
    s.add(24, bianzhong(62, 5.0), 0.09, 0.28)
    s.add(32, bianzhong(69, 4.5), 0.08, -0.28)
    s.add(40, bianzhong(65, 5.0), 0.08, 0.28)

    # 3. 呦呦鹿鸣，食野之苹。我有嘉宾，鼓瑟吹笙。(bars 11-15, beats 44-64) — brightens to F 宫!
    xiao_s3 = [
        (65, 1.0), (69, 1.0), (72, 1.5), (69, 0.5),   # bar 11: cheerful call on F 宫
        (67, 1.0), (69, 1.0), (72, 2.0),              # bar 12
        (74, 1.0), (72, 1.0), (69, 1.0), (67, 1.0),   # bar 13
        (69, 1.0), (72, 0.5), (74, 0.5), (77, 2.0),   # bar 14: 食野之苹 sunlit F5!
        (74, 1.0), (72, 1.0), (69, 2.0),              # bar 15: gentle turn toward moonlight
    ]
    xiao_line(xiao_s3, 0.24, pan=0.10, start=44, breath=0.06)
    # Sheng open fifths/fourths (no Western triads!) following the F-Gong banquet arches.
    sheng_chords = [
        (44, 4, (53, 60)),        # F4 + C5 (宫+徵)
        (48, 4, (55, 62)),        # G4 + D5 (商+羽)
        (52, 4, (57, 62)),        # A4 + D5 (角+羽)
        (56, 4, (53, 60, 65)),    # F4 + C5 + F5 (bright feast peak!)
        (60, 4, (55, 60)),        # G4 + C5 (gentle open suspension into night)
    ]
    for st_b, dur_b, chord in sheng_chords:
        for i, m in enumerate(chord):
            s.add(st_b, sheng(m, dur_b * s.beat), 0.085, -0.22 + i * 0.22)
    # Brisk flowing 瑟 (se, reusing pluck!) pentatonic ripples & crisp light 建鼓 pulse.
    se_patterns = [
        (53, 60, 65, 69),
        (55, 62, 67, 69),
        (57, 62, 69, 72),
        (53, 60, 65, 72),
        (55, 60, 67, 69),
    ]
    for idx, pat in enumerate(se_patterns):
        bar = 11 + idx
        seq = (pat[0], pat[1], pat[2], pat[3], pat[2], pat[1], pat[2], pat[3])
        for i, m in enumerate(seq):
            s.add(bar * 4 + i * 0.5, pluck(m, 2.2, bright=0.62), 0.14 if i % 4 == 0 else 0.095, -0.28 + (i % 3) * 0.28)
        s.add(bar * 4, drum(1.1, 62), 0.22, -0.08)
        s.add(bar * 4 + 2, drum(0.9, 74), 0.13, 0.14)
        s.add(bar * 4, bianzhong(pat[2] + 12, 4.0), 0.075, 0.32 if idx % 2 == 0 else -0.32)

    # 4. 月明星稀，乌鹊南飞。绕树三匝，何枝可依？(bars 16-18, beats 64-76)
    # Sudden hush: moonlight guqin harmonics; xiao circles 3 times, ending on A4, C5, G4 (NEVER tonic D!).
    circles = [
        (74, 1.0), (72, 1.0), (67, 1.0), (69, 1.0),   # bar 16: 1st circle -> hangs on A4 (角)
        (72, 1.0), (69, 1.0), (74, 1.0), (72, 1.0),   # bar 17: 2nd circle -> hangs on C5 (徵)
        (69, 1.0), (72, 1.0), (65, 1.0), (67, 1.0),   # bar 18: 3rd circle -> hangs on G4 (商)
    ]
    xiao_line(circles, 0.118, pan=0.06, start=64, breath=0.13)
    moon_harms = [
        (64.0, 74, -0.28), (66.0, 81, 0.28),
        (68.0, 79, -0.24), (70.0, 77, 0.24),
        (72.0, 74, -0.28), (74.5, 84, 0.26),
    ]
    for b, m, pan in moon_harms:
        s.add(b, guqin(m, 3.8, style="harm"), 0.115, pan)

    # 5. 山不厌高，海不厌深。周公吐哺，天下归心。(bars 19-23, beats 76-96 + 4s tail)
    # Jiangu rises; the exact opening theme returns on ALL instruments and finally resolves onto tonic D!
    theme_return = [
        (69, 1.5), (74, 1.5), (72, 1.0),              # bar 19: EXACT motif!
        (69, 2.0), (67, 1.0), (65, 1.0),              # bar 20: EXACT motif!
        (74, 1.5), (77, 1.0), (72, 0.5), (69, 1.0),   # bar 21: 山不厌高，海不厌深
        (67, 1.0), (65, 1.0), (62, 2.0),              # bar 22: 天下归心 -> lands solidly on tonic D4!
    ]
    xiao_line(theme_return, 0.30, pan=0.10, start=76, breath=0.07)
    qin_line([
        (57, 1.5, dict(style="open")), (62, 1.5, dict(style="stop", slide_from=-2)), (60, 1.0, dict(style="stop")),
        (57, 2.0, dict(style="stop", vibrato=0.008)), (55, 1.0, dict(style="open")), (53, 1.0, dict(style="stop")),
        (62, 1.5, dict(style="stop")), (65, 1.0, dict(style="stop")), (60, 0.5, dict(style="stop")), (57, 1.0, dict(style="open")),
        (55, 1.0, dict(style="open")), (53, 1.0, dict(style="stop")), (50, 2.0, dict(style="open")),
    ], 0.34, pan=-0.12, start=76)

    # Grand dignified sheng open fifths/octaves (no harsh clutter).
    final_sheng = [
        (76, 4, (50, 57)),        # D4 + A4
        (80, 4, (53, 60)),        # F4 + C5
        (84, 4, (55, 62)),        # G4 + D5
        (88, 4, (50, 57, 62)),    # D4 + A4 + D5 (归心!)
    ]
    for st_b, dur_b, chord in final_sheng:
        for i, m in enumerate(chord):
            s.add(st_b, sheng(m, dur_b * s.beat, attack=0.12, release=0.65), 0.105, -0.24 + i * 0.24)

    # Full majestic se (pluck) bass & fifth waves + stately jiangu pulse.
    final_roots = (38, 41, 43, 38)  # D2, F2, G2, D2
    for idx, root in enumerate(final_roots):
        bar = 19 + idx
        for beat in (0, 2):
            s.add(bar * 4 + beat, pluck(root, 3.6, bright=0.68), 0.34, -0.24)
            s.add(bar * 4 + beat, pluck(root + 7, 3.2, bright=0.62), 0.22, 0.24)
            s.add(bar * 4 + beat + 1, pluck(root + 12, 2.6, bright=0.58), 0.15, 0.0)
        for beat, skin, gain, pan in ((0, 46, 0.66, -0.08), (1.5, 58, 0.28, 0.18), (2, 50, 0.52, -0.06), (3, 60, 0.32, 0.16)):
            s.add(bar * 4 + beat, drum(1.9, skin), gain, pan)
    # Stately bianzhong pillars framing the return and tonic arrival.
    s.add(76, bianzhong(62, 5.5), 0.17, 0.28)
    s.add(80, bianzhong(69, 5.0), 0.14, -0.28)
    s.add(84, bianzhong(67, 5.0), 0.15, 0.28)

    # Final cadence (bar 23, beats 92-96 + 4s tail): one deep guqin open string & long bronze bell decay.
    s.add(90, bianzhong(62, 7.5), 0.22, 0.22)
    s.add(90, guqin(50, 7.2, style="open"), 0.38, -0.10)
    s.add(90, drum(2.6, 44), 0.62, 0.0)
    s.add(92, guqin(62, 6.2, style="harm"), 0.16, 0.20)

    s.render("duange", linear=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    liubei()
    caocao()
    sunquan()
    guanhai()
    duange()
