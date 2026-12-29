"""Composes and renders the three background tracks: original pentatonic tunes, no samples.

uv run --no-project --with numpy --with scipy python tools/music.py   (needs ffmpeg)
"""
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

    def render(self, name):
        n = int(RATE * 2.2)
        room = rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / RATE * 3.2)[:, None]
        room = sosfilt(butter(2, [200, 4500], "band", fs=RATE, output="sos"), room, axis=0)
        room /= np.sqrt((room**2).sum(axis=0))
        wet = np.stack([fftconvolve(self.dry[:, c], room[:, c])[: len(self.dry)] for c in (0, 1)], axis=1)
        mix = sosfilt(butter(2, 35, "high", fs=RATE, output="sos"), self.dry + 0.35 * wet, axis=0)
        fade = np.clip(np.arange(len(mix))[::-1] / (1.5 * RATE), 0, 1)[:, None]
        mix = np.tanh(mix / np.percentile(np.abs(mix), 99.9) * 0.8) * fade
        with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
            wavfile.write(wav.name, RATE, (mix * 0.89 * 32767).astype(np.int16))
            # One loudness for all three, so changing lords never jumps in volume.
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-af", "loudnorm=I=-20:TP=-2:LRA=11",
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


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    liubei()
    caocao()
    sunquan()
