"""Synthesise the music bed and sound effects for intro2 (34 s), synced to its timeline.
Writes music.wav, sfx.wav and mix.wav (48 kHz stereo)."""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
DUR = 34.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
music = np.zeros((N, 2))
sfx = np.zeros((N, 2))


def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def add(buf, at, sig, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or len(sig) == 0:
        return
    sig = sig[: N - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(sig), 0] += sig * l * 1.414
    buf[i:i + len(sig), 1] += sig * r * 1.414


def env(n, a, d, s=0.0, r=0.0):
    """attack/decay in seconds; exponential decay to s, then release."""
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    rest = n - na
    tt = np.arange(rest) / SR
    e[na:] = s + (1 - s) * np.exp(-tt / max(d, 1e-4))
    if r > 0:
        nr = min(n, int(r * SR))
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def note(f):
    return 440.0 * 2 ** ((f - 69) / 12)


# ---------------- instruments ----------------
def kick(gain=1.0):
    tt = t_(0.45)
    f = 45 + 95 * np.exp(-tt / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt / 0.16)
    s += 0.15 * lp(rng.standard_normal(len(tt)), 1800) * np.exp(-tt / 0.005)
    return np.tanh(s * 1.6) * gain


def hat(dur=0.06):
    tt = t_(dur)
    return lp(hp(rng.standard_normal(len(tt)), 7000), 12000) * np.exp(-tt / (dur / 4)) * 0.7


def clap():
    tt = t_(0.25)
    n = bp(rng.standard_normal(len(tt)), 900, 3500)
    e = np.exp(-tt / 0.06)
    for k in (0.0, 0.012, 0.024):
        e += 0.6 * np.exp(-np.clip(tt - k, 0, None) / 0.008) * (tt >= k)
    return n * e * 0.5


def pluck(f, dur=0.6, bright=1.0):
    tt = t_(dur)
    s = sum((0.6 ** h) * np.sin(2 * np.pi * f * (h + 1) * tt) * np.exp(-tt * (3 + 2.5 * h / bright)) for h in range(6))
    return s * env(len(tt), 0.003, dur / 3)


def pad(freqs, dur, a=1.2, r=1.5, bright=1800):
    tt = t_(dur)
    s = np.zeros(len(tt))
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            for h in range(1, 7):
                s += np.sin(2 * np.pi * ff * h * tt + rng.uniform(0, 6.28)) / h
    s = lp(s, bright)
    e = np.minimum(1, tt / a) * np.minimum(1, (dur - tt) / r)
    return s * np.clip(e, 0, 1) / (len(freqs) * 6)


def sub(f, dur, a=0.05, r=0.3):
    tt = t_(dur)
    return np.sin(2 * np.pi * f * tt) * np.clip(np.minimum(tt / a, (dur - tt) / r), 0, 1)


def bell(f, dur=2.5):
    tt = t_(dur)
    parts = [(1, 1.0, 1.6), (2.76, 0.45, 0.9), (5.40, 0.25, 0.5), (8.93, 0.12, 0.3)]
    return sum(a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt / d) for m, a, d in parts) * env(len(tt), 0.002, 10)


def whoosh(dur=0.6, up=True, gain=1.0):
    tt = t_(dur)
    n = rng.standard_normal(len(tt))
    bands = [bp(n, lo, lo * 2.2) for lo in (250, 600, 1400, 3200)]
    x = tt / dur if up else 1 - tt / dur
    out = np.zeros(len(tt))
    for i, b in enumerate(bands):
        w = np.clip(1 - abs(x * 3 - i), 0, 1)
        out += b * w
    e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.5
    return out * e * gain


def riser(dur):
    tt = t_(dur)
    n = rng.standard_normal(len(tt))
    lo = bp(n, 400, 900); mid = bp(n, 1200, 2800); hi = bp(n, 3500, 8000)
    x = tt / dur
    s = lo * (1 - x) + mid * np.sin(np.pi * x) + hi * x
    f = 200 + 900 * x ** 2
    s += 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    return s * x ** 1.6


def impact():
    tt = t_(2.2)
    f = 34 + 60 * np.exp(-tt / 0.08)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.7)
    crack = lp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt / 0.08)
    return np.tanh((boom * 1.3 + crack * 0.6) * 1.4)


def glitch(dur=0.75):
    tt = t_(dur)
    out = np.zeros(len(tt))
    pos = 0
    while pos < len(tt):
        seg = int(rng.uniform(0.02, 0.07) * SR)
        f = rng.choice([180, 360, 720, 1440, 2880])
        tseg = np.arange(min(seg, len(tt) - pos)) / SR
        sq = np.sign(np.sin(2 * np.pi * f * tseg)) * rng.uniform(0.2, 0.6)
        if rng.random() < 0.4:
            sq = rng.standard_normal(len(tseg)) * 0.5
        out[pos:pos + len(tseg)] = sq
        pos += seg
    crushed = np.round(out * 6) / 6
    return lp(crushed, 6000) * np.exp(-tt / (dur * 0.6))


def buzz(dur=0.28):
    tt = t_(dur)
    s = np.sign(np.sin(2 * np.pi * 165 * tt)) * 0.6 + np.sin(2 * np.pi * 330 * tt) * 0.3
    am = 0.55 + 0.45 * np.sin(2 * np.pi * 34 * tt)
    return lp(s * am, 900) * np.clip(np.minimum(tt / 0.01, (dur - tt) / 0.03), 0, 1)


def ding():
    tt = t_(1.2)
    return (np.sin(2 * np.pi * 1318.5 * tt) * np.exp(-tt / 0.25) * (tt < 0.6)
            + 0.8 * np.sin(2 * np.pi * 1975.5 * np.clip(tt - 0.11, 0, None)) * np.exp(-np.clip(tt - 0.11, 0, None) / 0.35) * (tt >= 0.11))


def pop(f0=1100):
    tt = t_(0.09)
    f = f0 * np.exp(-tt / 0.03) + 350
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.03)


def tick(f=2600, dur=0.02):
    tt = t_(dur)
    return bp(rng.standard_normal(len(tt)), f * 0.7, f * 1.4) * np.exp(-tt / 0.004)


def err_buzz():
    tt = t_(0.35)
    s = np.sign(np.sin(2 * np.pi * 110 * tt)) + 0.5 * np.sign(np.sin(2 * np.pi * 116.5 * tt))
    return lp(s, 1400) * np.clip(np.minimum(tt / 0.01, (0.35 - tt) / 0.08), 0, 1) * 0.5


def ok_tick():
    tt = t_(0.25)
    return (np.sin(2 * np.pi * 1760 * tt) * np.exp(-tt / 0.05) + 0.5 * np.sin(2 * np.pi * 2637 * tt) * np.exp(-tt / 0.04))


def tape_rewind(dur=1.5):
    tt = t_(dur)
    f = 900 * np.exp(-tt / 0.5) + 90 + 60 * np.sin(2 * np.pi * 9 * tt)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    chirp = np.sign(np.sin(2 * np.pi * np.cumsum(f * 3.1) / SR)) * 0.25
    n = bp(rng.standard_normal(len(tt)), 1500, 6000) * (0.4 + 0.3 * np.sin(2 * np.pi * 17 * tt))
    e = np.clip(np.minimum(tt / 0.05, (dur - tt) / 0.2), 0, 1)
    return lp(tone * 0.5 + chirp + n, 7000) * e


def heartbeat():
    tt = t_(0.5)
    def thump(d):
        x = np.clip(tt - d, 0, None)
        return np.sin(2 * np.pi * (50 + 30 * np.exp(-x / 0.03)) * x) * np.exp(-x / 0.09) * (tt >= d)
    return thump(0) + 0.7 * thump(0.22)


# ---------------- MUSIC ----------------
BEAT = 60 / 110
# A: the lure (2.6 - 8.05): light, bright, "too good to be true"
A0, A1 = 2.6, 8.05
arpA = [note(n) for n in (60, 64, 67, 71, 72, 71, 67, 64)]  # Cmaj7 arpeggio
k = 0
tb = A0
while tb < A1 - 0.05:
    if k % 2 == 0:
        add(music, tb, kick(0.55))
    add(music, tb + BEAT / 2, hat(), 0.10, pan=0.3)
    for j in range(2):
        add(music, tb + j * BEAT / 2, pluck(arpA[(2 * k + j) % 8] * 2, 0.5), 0.13, pan=-0.3 + 0.6 * ((2 * k + j) % 2))
    k += 1
    tb += BEAT
add(music, A0, pad([note(48), note(55), note(64)], A1 - A0 + 0.3, a=1.0, r=0.4, bright=2400), 0.55)
add(music, A0, sub(note(36), A1 - A0, r=0.4), 0.22)

# B: the trap (8.6 - 15.55): tension builds stage by stage
B0, B1 = 8.6, 15.55
arpB = [note(n) for n in (57, 60, 64, 60, 57, 60, 65, 64)]  # A minor with a b6 lean
k = 0
tb = B0
while tb < B1 - 0.02:
    prog = (tb - B0) / (B1 - B0)
    add(music, tb, kick(0.75 + 0.25 * prog))
    add(music, tb + BEAT / 2, hat(), 0.12 + 0.1 * prog, pan=0.35)
    if tb > 12.0:
        add(music, tb + BEAT / 4, hat(0.04), 0.07, pan=-0.35)
        add(music, tb + 3 * BEAT / 4, hat(0.04), 0.07, pan=-0.35)
    if tb > 12.0 and k % 2 == 1:
        add(music, tb, clap(), 0.35)
    for j in range(2):
        f = arpB[(2 * k + j) % 8] * (2 if prog > 0.55 else 1) * 2
        add(music, tb + j * BEAT / 2, pluck(f, 0.4, bright=0.6 + prog), 0.12 + 0.06 * prog, pan=0.25 if j else -0.25)
    k += 1
    tb += BEAT
add(music, B0, sub(note(33), B1 - B0, a=0.6, r=0.02), 0.32)
dr = pad([note(45), note(52), note(57)], B1 - B0, a=2.5, r=0.02, bright=900)
dr *= np.linspace(0.5, 1.2, len(dr))
add(music, B0, dr, 0.5)
add(music, 14.4, riser(B1 - 14.4), 0.35)

# drop (15.55 - 19.2): silence after the hit, then a low drone and a heartbeat
add(music, 16.0, pad([note(33), note(40)], 3.3, a=1.0, r=0.8, bright=500), 0.75)
for hb in (16.7, 17.6, 18.5):
    add(music, hb, heartbeat(), 0.55)

# C: the scale (19.2 - 25.8): steady clock and a low pulse
tb = 19.2
k = 0
while tb < 25.7:
    add(music, tb, tick(3200, 0.03), 0.22, pan=0.4 if k % 2 else -0.4)
    if k % 4 == 0:
        add(music, tb, kick(0.45))
    k += 1
    tb += BEAT
add(music, 19.2, pad([note(33), note(45), note(52)], 6.6, a=1.5, r=1.0, bright=700), 0.5)

# D: resolution (27.85 - 34): warm A major
D0 = 27.85
add(music, D0, pad([note(45), note(57), note(61), note(64), note(69)], DUR - D0, a=1.4, r=1.6, bright=2600), 0.85)
add(music, D0, sub(note(33), DUR - D0, a=0.8, r=1.6), 0.28)
arpD = [note(n) for n in (69, 73, 76, 81, 76, 73)]
tb = 28.4
k = 0
while tb < 32.6:
    add(music, tb, pluck(arpD[k % 6], 0.9, bright=0.8), 0.1, pan=-0.4 + 0.8 * (k % 2))
    k += 1
    tb += BEAT / 2

# ---------------- SOUND EFFECTS ----------------
add(sfx, 0.35, buzz(), 0.55); add(sfx, 0.75, buzz(), 0.55)        # phone vibrates
add(sfx, 0.42, ding(), 0.35)                                         # notification
add(sfx, 2.15, whoosh(0.55, up=True), 0.5)                           # into S1
for i, tb in enumerate((3.6, 4.2, 4.8, 5.4)):                        # chat bubbles
    add(sfx, tb, pop(1000 + 120 * i), 0.4, pan=0.5)
for tb in (4.6, 5.0, 5.6, 6.0, 6.5, 6.9):                            # profits floating up
    add(sfx, tb, bell(note(96), 0.6), 0.05, pan=rng.uniform(-0.6, 0.6))
for j in range(13):                                                  # day counter 1 -> 14
    add(sfx, 5.2 + 2.0 * (j / 13) ** 0.8, tick(2000, 0.015), 0.25, pan=-0.5)
add(sfx, 8.0, whoosh(0.6, up=False), 0.6)                            # whip into S2
stage_notes = [57, 59, 60, 62, 64]
for i, tb in enumerate((9.8, 10.95, 12.1, 13.25, 14.4)):             # each stage lights up
    add(sfx, tb, pluck(note(stage_notes[i] + 12), 0.8, bright=1.4), 0.32)
    add(sfx, tb, bell(note(stage_notes[i] + 24), 0.8), 0.07)
for c0 in (12.1, 13.25, 14.4):                                       # money counter climbing
    for j in range(16):
        add(sfx, c0 + 0.8 * (j / 16) ** 1.6, tick(3800, 0.012), 0.18, pan=-0.4)
add(sfx, 15.55, impact(), 0.95)                                      # GONE
add(sfx, 15.55, glitch(0.8), 0.35)
add(sfx, 16.55, impact()[: int(1.2 * SR)] * 0.4, 0.5)                # real-case card lands
add(sfx, 18.9, whoosh(0.6, up=True), 0.45)                           # into S3
for j in range(22):                                                  # crore counter
    add(sfx, 19.4 + 1.4 * (j / 22) ** 1.5, tick(3000, 0.012), 0.16, pan=0.3)
add(sfx, 21.0, riser(0.9), 0.25)                                     # 77% bar fills
add(sfx, 22.1, ok_tick(), 0.18, pan=-0.2)
add(sfx, 22.7, ok_tick(), 0.18, pan=-0.2)
add(sfx, 23.3, err_buzz(), 0.4)
add(sfx, 23.7, err_buzz(), 0.22)
add(sfx, 25.6, whoosh(0.5, up=False), 0.45)                          # into S4
add(sfx, 26.15, lp(tape_rewind(1.5), 4500), 0.3)                              # REWIND
add(sfx, 27.55, whoosh(0.45, up=False), 0.5)                         # shield drops
add(sfx, 27.95, impact()[: int(0.9 * SR)] * 0.45, 0.5)
add(sfx, 27.98, bell(note(81), 2.5), 0.22)
add(sfx, 27.98, bell(note(88), 2.5), 0.12, pan=0.3)
add(sfx, 29.85, whoosh(0.5, up=True), 0.3)                           # end card
add(sfx, 30.0, bell(note(81), 3.5), 0.2)
add(sfx, 30.0, bell(note(85), 3.5), 0.14, pan=-0.3)
add(sfx, 30.0, bell(note(88), 3.5), 0.12, pan=0.3)
for i, tb in enumerate((31.0, 31.12, 31.24, 31.36)):                 # tagline words
    add(sfx, tb, pop(1400 + 150 * i), 0.12)


def finish(x, fade_out=0.6):
    x = x.copy()
    nf = int(fade_out * SR)
    x[-nf:] *= np.linspace(1, 0, nf)[:, None]
    return x


music = finish(music)
sfx = finish(sfx)
mix = music * 0.8 + sfx
mix = np.stack([lp(mix[:, 0], 15000), lp(mix[:, 1], 15000)], axis=1)   # take the fizz off the top
peak = np.max(np.abs(mix))
mix = np.tanh(mix / peak * 1.3) / np.tanh(1.3) * 0.89          # gentle soft-clip, -1 dBFS peak
for name, buf in (("music.wav", music), ("sfx.wav", sfx)):
    b = buf / max(1e-9, np.max(np.abs(buf))) * 0.89
    wavfile.write(name, SR, (b * 32767).astype(np.int16))
wavfile.write("mix.wav", SR, (mix * 32767).astype(np.int16))
print("wrote music.wav, sfx.wav, mix.wav", f"{DUR:.1f}s")
