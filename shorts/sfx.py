"""sfx — procedural sound effects for the shorts, synthesized with numpy/scipy (no sample library needed).

Every generator returns a float32 array: mono (n,) or stereo (n, 2), at SR.
A `Mix` places them on a timeline; `auto_cues(spec)` reads a reel's spec and adds what can be derived
from it: pen scratching while lines are drawn, a paper swipe at each cut, a hit at each flash.

    mix = Mix(39.0)
    auto_cues(mix, spec)
    mix.add(boom(1.0), at=7.2)
    mix.export("sfx.wav", lufs=-20)
"""
import json
import os
import subprocess
import tempfile

import numpy as np
from scipy import signal

SR = 48000
RNG = np.random.default_rng(1234)


# ------------------------------------------------------------------ basics

def n_(d):
    return max(1, int(round(d * SR)))


def tt(d):
    return np.arange(n_(d)) / SR


def white(d, rng=RNG):
    return rng.standard_normal(n_(d)).astype(np.float32)


def pink(d, rng=RNG):
    x = np.fft.rfft(rng.standard_normal(n_(d)))
    f = np.fft.rfftfreq(n_(d), 1 / SR)
    f[0] = 1
    y = np.fft.irfft(x / np.sqrt(f), n_(d))
    return (y / (np.std(y) + 1e-9)).astype(np.float32)


def brown(d, rng=RNG):
    y = np.cumsum(rng.standard_normal(n_(d)))
    y = hp(y, 20)
    return (y / (np.std(y) + 1e-9)).astype(np.float32)


def _sos(kind, f, order=2):
    if kind == "band":
        lo, hi = f
        return signal.butter(order, [max(lo, 10) / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "bandpass", output="sos")
    return signal.butter(order, min(f, SR / 2 - 100) / (SR / 2), kind, output="sos")


def lp(x, f, order=2):
    return signal.sosfilt(_sos("low", f, order), x, axis=0).astype(np.float32)


def hp(x, f, order=2):
    return signal.sosfilt(_sos("high", f, order), x, axis=0).astype(np.float32)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(_sos("band", (lo, hi), order), x, axis=0).astype(np.float32)


def sweep_band(x, f0, f1, width=0.6, curve=1.0):
    """time-varying band-pass (centre glides f0 -> f1, log scale) done on the STFT"""
    nper = 1024
    f, t, Z = signal.stft(x, SR, nperseg=nper, noverlap=nper * 3 // 4)
    u = np.clip(t / (len(x) / SR), 0, 1) ** curve
    fc = np.exp(np.log(f0) + (np.log(f1) - np.log(f0)) * u)
    lf = np.log(np.maximum(f, 1))[:, None]
    mask = np.exp(-((lf - np.log(fc)[None, :]) / width) ** 2)
    _, y = signal.istft(Z * mask, SR, nperseg=nper, noverlap=nper * 3 // 4)
    y = y[:len(x)]
    if len(y) < len(x):
        y = np.pad(y, (0, len(x) - len(y)))
    return y.astype(np.float32)


def sine(f, d, phase=0.0):
    return np.sin(2 * np.pi * f * tt(d) + phase).astype(np.float32)


def glide(f0, f1, d, curve=1.0):
    u = (tt(d) / d) ** curve
    f = f0 * (f1 / f0) ** u
    return np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32)


def env_exp(d, decay, attack=0.002):
    t = tt(d)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return (a * np.exp(-t / decay)).astype(np.float32)


def env_ar(d, attack, release, shape=2.0):
    t = tt(d)
    up = np.clip(t / max(attack, 1e-4), 0, 1) ** shape
    down = np.clip((d - t) / max(release, 1e-4), 0, 1) ** shape
    return (up * down).astype(np.float32)


def fit_len(x, d):
    n = n_(d)
    return x[:n] if len(x) >= n else np.pad(x, [(0, n - len(x))] + [(0, 0)] * (x.ndim - 1))


def stereo(x, pan=0.0, width=0.0):
    """equal-power pan (-1 left … 1 right); width adds a few ms of decorrelation"""
    if x.ndim == 2:
        return x
    a = (pan + 1) * np.pi / 4
    L, R = x * np.cos(a), x * np.sin(a)
    if width:
        k = int(width * 0.012 * SR)
        R = np.concatenate([np.zeros(k, np.float32), R[:len(R) - k]]) if k else R
    return np.stack([L, R], 1).astype(np.float32)


def pan_sweep(x, p0, p1):
    u = np.linspace(0, 1, len(x))
    a = ((p0 + (p1 - p0) * u) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1).astype(np.float32)


_IR = {}


def reverb(x, rt=1.2, wet=0.25, pre=0.012, tone=5000):
    """convolution with a synthetic stereo room tail"""
    key = (round(rt, 2), tone)
    if key not in _IR:
        g = np.random.default_rng(int(rt * 100) + tone)
        d = rt * 1.2
        t = tt(d)
        e = np.exp(-6.9 * t / rt)
        ir = np.stack([lp(g.standard_normal(len(t)), tone) * e, lp(g.standard_normal(len(t)), tone) * e], 1)
        ir[:n_(pre)] = 0
        _IR[key] = (ir / np.sqrt((ir ** 2).sum(0))).astype(np.float32)
    ir = _IR[key]
    s = stereo(x)
    tail = np.stack([signal.fftconvolve(s[:, c], ir[:, c]) for c in (0, 1)], 1)
    out = np.zeros_like(tail)
    out[:len(s)] = s * (1 - wet)
    return (out + tail * wet).astype(np.float32)


def norm(x, peak=1.0):
    return (x * peak / (np.abs(x).max() + 1e-9)).astype(np.float32)


def sat(x, drive=1.5):
    return (np.tanh(x * drive) / np.tanh(drive)).astype(np.float32)


# ------------------------------------------------------------------ the sound palette

def hit(size=1.0, pitch=55):
    """cinematic thud: sub knock + short noise skin + room"""
    d = 0.9 + 0.8 * size
    body = glide(pitch * 1.8, pitch * 0.7, d, 0.35) * env_exp(d, 0.18 + 0.2 * size)
    skin = lp(white(d), 1800) * env_exp(d, 0.03)
    click = hp(white(0.01), 3000) * env_exp(0.01, 0.002)
    x = sat(body * 1.0 + skin * 0.5, 2.0)
    x[:len(click)] += click * 0.3
    return reverb(norm(x), rt=1.4, wet=0.22)


def boom(size=1.0):
    """explosion: crack + sub drop + rumble tail with debris"""
    d = 2.5 + 3.0 * size
    sub = glide(70, 24, d, 0.4) * env_exp(d, 0.6 + 0.6 * size)
    body = lp(brown(d), 350) * env_exp(d, 0.5 + 0.5 * size, attack=0.008)
    rumble = lp(brown(d), 110) * env_ar(d, 0.15, d * 0.8, 1.0) * 0.8
    crack = hp(white(0.05), 1500) * env_exp(0.05, 0.012)
    deb = debris(d * 0.7, density=40 * size) * 0.25
    x = sub * 1.1 + body * 0.9 + rumble * 0.7
    x[:len(crack)] += crack * 0.8
    x[n_(0.15):n_(0.15) + len(deb)] += deb[:len(x) - n_(0.15)]
    return reverb(norm(sat(x, 2.2)), rt=2.5, wet=0.3, tone=2500)


def debris(d, density=30, rng=None):
    rng = rng or np.random.default_rng(5)
    x = np.zeros(n_(d), np.float32)
    for _ in range(int(density * d)):
        p = int(rng.uniform(0, 1) ** 1.6 * (len(x) - 2000))
        L = int(rng.uniform(0.002, 0.012) * SR)
        g = rng.uniform(0.1, 1) * (1 - p / len(x))
        x[p:p + L] += bp(rng.standard_normal(L), 600, 5000) * np.exp(-np.arange(L) / (L / 4)) * g
    return x


def whoosh(d=0.8, f0=300, f1=3000, peak=0.6, p0=-0.6, p1=0.6, gain=1.0):
    x = sweep_band(pink(d), f0, f1, width=0.55)
    t = tt(d) / d
    e = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6)
    return pan_sweep(norm(x * e) * gain, p0, p1)


def swipe(d=0.32):
    """paper slid across the table at each cut"""
    x = sweep_band(white(d), 1400, 4200, width=0.5) * env_ar(d, d * 0.45, d * 0.55, 1.5)
    crk = debris(d, density=60, rng=np.random.default_rng(int(d * 1000))) * 0.15
    return stereo(norm(x + hp(crk, 2500)), width=0.5)


def riser(d=2.0, f0=200, f1=5000):
    x = sweep_band(pink(d), f0, f1, width=0.4, curve=1.6) * (tt(d) / d) ** 2.5
    tone = glide(f0 * 0.5, f1 * 0.12, d, 1.6) * (tt(d) / d) ** 3 * 0.25
    return stereo(norm(x + tone), width=1)


def reverse_swell(d=0.8, tone=6000):
    """reversed cymbal-ish swell that lands on the beat (reverb first, then reversed, so it ends on the beat)"""
    x = lp(hp(white(d), 2500) * env_exp(d, d * 0.35), tone)
    y = reverb(norm(x), rt=0.8, wet=0.35)[::-1].copy()
    return norm(y)


def bell(f=440, d=2.5, bright=1.0):
    partials = [(1, 1, 1.0), (2.0, 0.6, 0.7), (2.76, 0.45, 0.5), (5.4, 0.25 * bright, 0.3), (8.93, 0.12 * bright, 0.18)]
    x = sum(a * sine(f * r, d, i) * env_exp(d, d * k * 0.45) for i, (r, a, k) in enumerate(partials))
    return reverb(norm(x), rt=2.0, wet=0.35)


def sting(lead=0.7):
    """the «¿Y SI…?» signature: swell → low hit + bell. Returns (audio, seconds until the hit)"""
    sw = reverse_swell(lead)[-n_(lead):] if lead > 0 else np.zeros((0, 2), np.float32)
    h = hit(1.2, 48)
    b = bell(392, 2.8, 0.7) * 0.35
    n = len(sw) + max(len(h), len(b))
    out = np.zeros((n, 2), np.float32)
    out[:len(sw)] += sw * 0.5
    out[len(sw):len(sw) + len(h)] += h
    out[len(sw):len(sw) + len(b)] += b
    return out, len(sw) / SR


def pen(rate, color="black", seed=0):
    """pen nib (black) or felt marker (red) on paper; `rate` is drawing activity per audio sample (0..1)"""
    g = np.random.default_rng(seed)
    d = len(rate) / SR
    if color == "black":
        x = bp(g.standard_normal(len(rate)), 2600, 7500)
        grain = np.abs(lp(g.standard_normal(len(rate)), 55)) * 3
    else:
        x = bp(g.standard_normal(len(rate)), 1100, 3800) * 0.9
        x += bp(g.standard_normal(len(rate)), 4000, 7000) * 0.25
        grain = np.abs(lp(g.standard_normal(len(rate)), 25)) * 3
    stroke = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(5.5 + 2.5 * lp(g.standard_normal(len(rate)), 2) * 3) / SR) ** 2
    y = x * np.clip(grain, 0, 2) * stroke * rate
    return stereo(norm(y), pan=-0.1 if color == "black" else 0.12, width=0.4)


def ring(d=1.6):
    """old telephone bell: a hammer at 20 Hz on two bells"""
    x = np.zeros(n_(d), np.float32)
    strike = (bell(1180, 0.12, 1.4)[:, 0] + bell(1430, 0.12, 1.4)[:, 0]) * 0.5
    for k in range(int(d * 20)):
        p = int(k / 20 * SR)
        L = min(len(strike), len(x) - p)
        x[p:p + L] += strike[:L] * (1 - 0.3 * (k % 2))
    x *= env_ar(d, 0.02, 0.05, 1)
    return reverb(norm(bp(x, 500, 6000)), rt=0.9, wet=0.25)


def klaxon(d=0.3, f=430):
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))) / SR
    x = sum(np.sin(ph * h) / h for h in (1, 2, 3, 4, 5, 7))
    x = lp(x, 2600) * env_ar(d, 0.01, 0.03, 1)
    return reverb(norm(sat(x, 1.5)), rt=1.0, wet=0.3)


def blip(f=1600, d=0.09):
    return reverb(norm(sine(f, d) * env_exp(d, d * 0.35)), rt=0.7, wet=0.3)


def ping(f=1150, d=1.4):
    return reverb(norm(sine(f, d) * env_exp(d, 0.25) + 0.3 * sine(f * 2.01, d) * env_exp(d, 0.1)), rt=2.2, wet=0.45)


def heartbeat():
    def thump(dur, f):
        return glide(f * 1.6, f * 0.8, dur, 0.5) * env_exp(dur, 0.05, 0.004)
    a, b = thump(0.25, 52), thump(0.25, 46) * 0.7
    x = np.zeros(n_(0.62), np.float32)
    x[:len(a)] += a
    x[n_(0.27):n_(0.27) + len(b)] += b
    return reverb(norm(lp(sat(x, 2.0), 300)), rt=0.6, wet=0.12)


def tick(f=3200, body=900):
    d = 0.04
    x = bp(white(d), f * 0.8, f * 1.25) * env_exp(d, 0.004) + sine(body, d) * env_exp(d, 0.006) * 0.4
    return reverb(norm(x), rt=0.4, wet=0.15)


def tictac(d, every=0.5):
    a, b = tick(3400, 1000), tick(2600, 700) * 0.8
    out = np.zeros((n_(d) + max(len(a), len(b)), 2), np.float32)
    for k in range(int(d / every)):
        s = (a if k % 2 == 0 else b)
        p = n_(k * every)
        out[p:p + len(s)] += s
    return out[:n_(d)]


def wind(d, lo=180, hi=900, seed=3):
    g = np.random.default_rng(seed)
    x = sweep_band(pink(d, g), lo, hi, width=0.7)
    lfo = 0.55 + 0.45 * lp(g.standard_normal(n_(d)), 0.6) * 25
    y = x * np.clip(lfo, 0.1, 1.3) * env_ar(d, 0.8, 1.0, 1)
    return stereo(norm(y), width=1.5)


def fire(d, seed=4):
    g = np.random.default_rng(seed)
    roar = lp(brown(d, g), 500) * (0.7 + 0.3 * np.abs(lp(g.standard_normal(n_(d)), 3) * 20))
    cr = debris(d, density=90, rng=g)
    y = roar * 0.6 + hp(cr, 1500) * 1.0
    return stereo(norm(y * env_ar(d, 0.3, 0.4, 1)), width=1)


def zap(d=0.35, seed=6):
    """electric spark"""
    g = np.random.default_rng(seed)
    gate = (g.random(n_(d)) < 0.08).astype(np.float32)
    gate = lp(gate, 900) * 8
    buzz = signal.sawtooth(2 * np.pi * 120 * tt(d)).astype(np.float32) * 0.3
    x = (hp(white(d, g), 2500) + buzz) * np.clip(gate, 0, 1) * env_exp(d, d * 0.4)
    return reverb(norm(x), rt=0.6, wet=0.2)


def clicks(times, seed=7):
    """telegraph sounder: click down / clack up"""
    dn, up = tick(2200, 600), tick(1500, 450)
    out = np.zeros(n_(max(times)) + max(len(dn), len(up)), np.float32)
    for i, t in enumerate(times):
        s = (dn if i % 2 == 0 else up)[:, 0]
        p = n_(t)
        out[p:p + len(s)] += s
    return stereo(out)


def morse_times(start, letters=14, unit=0.075, seed=8):
    g = np.random.default_rng(seed)
    t, out = start, []
    for _ in range(letters):
        for _ in range(g.integers(1, 5)):
            L = unit * (3 if g.random() < 0.4 else 1)
            out += [t, t + L]
            t += L + unit
        t += unit * 2
    return out


def hum(d, f=50):
    x = sum(sine(f * h, d, h) / h ** 1.3 for h in (1, 2, 3, 4, 6))
    traffic = lp(brown(d), 400) * 0.5
    return stereo(norm(x * 0.6 + traffic) * env_ar(d, 1.0, 0.05, 1), width=1)


def power_down(d=1.6):
    x = glide(240, 28, d, 0.6)
    x = sum(np.sign(x) * np.abs(x) ** p for p in (1.0,)) + 0.3 * glide(480, 56, d, 0.6)
    return reverb(norm(lp(x, 1500) * env_ar(d, 0.01, d * 0.7, 1)), rt=1.2, wet=0.25)


def ui_pop(f=880):
    a = sine(f, 0.05) * env_exp(0.05, 0.02)
    b = sine(f * 1.5, 0.08) * env_exp(0.08, 0.03)
    x = np.concatenate([a, b])
    return reverb(norm(x), rt=0.5, wet=0.2)


def ui_fail(f=660):
    x = glide(f, f * 0.45, 0.22) * env_exp(0.22, 0.09)
    return reverb(norm(x + 0.2 * hp(white(0.22), 3000) * env_exp(0.22, 0.03)), rt=0.6, wet=0.2)


def bullet():
    d = 0.45
    x = sweep_band(white(d), 5000, 1500, width=0.4, curve=0.7)
    t = tt(d) / d
    e = np.where(t < 0.35, (t / 0.35) ** 3, ((1 - t) / 0.65) ** 2)
    return pan_sweep(norm(x * e), -0.9, 0.9)


def meteor(d=2.6):
    """incoming roar that lands on the impact"""
    t = tt(d) / d
    x = sweep_band(pink(d), 120, 1400, width=0.8, curve=2.0) * t ** 2.2
    x += lp(brown(d), 200) * t ** 3 * 0.8
    x += hp(debris(d, 70), 2000) * t ** 2 * 0.5
    return pan_sweep(norm(sat(x, 1.4)), -0.7, 0.1)


def sizzle(d):
    g = np.random.default_rng(9)
    hiss = hp(white(d, g), 4000) * 0.3
    bub = np.zeros(n_(d), np.float32)
    for _ in range(int(d * 14)):
        p = g.integers(0, len(bub) - 4000)
        f = g.uniform(300, 900)
        s = glide(f, f * 1.8, 0.05) * env_exp(0.05, 0.015)
        bub[p:p + len(s)] += s * g.uniform(0.3, 1)
    return stereo(norm((hiss + bub) * env_ar(d, 0.3, 0.4, 1)), width=1)


def shimmer(d, root=880, seed=10):
    g = np.random.default_rng(seed)
    x = np.zeros(n_(d), np.float32)
    for r in (1, 1.25, 1.5, 2, 2.5, 3):
        a = np.clip(lp(g.standard_normal(n_(d)), 0.8) * 30 + 0.5, 0, 1)
        x += sine(root * r * (1 + g.uniform(-0.003, 0.003)), d, g.uniform(0, 6)) * a / r
    return reverb(norm(x * env_ar(d, 0.8, 1.0, 1)), rt=3.0, wet=0.55)


def drone(d, chord, seed=11, bright=1.0):
    """dark pad: detuned additive voices with a slow filter breath"""
    g = np.random.default_rng(seed)
    t = tt(d)
    x = np.zeros(n_(d), np.float32)
    breath = 0.6 + 0.4 * np.sin(2 * np.pi * t / 7.0 + g.uniform(0, 6))
    for f in chord:
        for det in (-0.004, 0.0, 0.005):
            ph = g.uniform(0, 6)
            for h in range(1, 7):
                roll = np.exp(-(h - 1) / (1.2 + 1.8 * bright * breath))
                x += np.sin(2 * np.pi * f * (1 + det) * h * t + ph * h) * roll / h
    x += 0.6 * sine(chord[0] / 2, d)  # sub
    return stereo(norm(lp(x, 1200 * bright + 300)), width=2)


# ------------------------------------------------------------------ the timeline

class Mix:
    def __init__(self, dur, warp=None):
        """warp: [(source_t, output_t), ...] — cues are given in the reel's own time and land in output time"""
        self.dur = dur
        self.buf = np.zeros((n_(dur + 4), 2), np.float32)
        self.stems = {} if os.environ.get("SFX_STEMS") else None
        if warp:
            a, b = np.array(warp, np.float64).T
            self.g = lambda t: float(np.interp(t, a, b, right=b[-1] + (t - a[-1])))  # noqa: E731
            self.f = lambda t: np.interp(t, b, a)  # noqa: E731  output -> source
        else:
            self.g = lambda t: float(t)  # noqa: E731
            self.f = lambda t: t  # noqa: E731

    def d(self, t, dur):
        """length in output time of a stretch that lasts `dur` from source time `t`"""
        return max(0.05, self.g(t + dur) - self.g(t))

    def add(self, x, at, db=0.0, fade_out=None, stem="fx", raw=False):
        if not raw:
            at = self.g(at)
        x = stereo(x) * (10 ** (db / 20))
        if fade_out:  # cut a long sound short with a fade
            n = min(len(x), n_(fade_out))
            x = x[:n].copy()
            f = min(n, n_(0.25))
            x[n - f:] *= np.linspace(1, 0, f)[:, None]
        p = n_(at) if at > 0 else 0
        if at < 0:
            x = x[n_(-at):]
        L = min(len(x), len(self.buf) - p)
        self.buf[p:p + L] += x[:L]
        if self.stems is not None:
            self.stems.setdefault(stem, np.zeros_like(self.buf))[p:p + L] += x[:L]
        return self

    def master(self):
        y = self.buf[:n_(self.dur)].copy()
        y = hp(y, 28)
        f = n_(0.4)
        y[-f:] *= np.linspace(1, 0, f)[:, None]
        return y

    def export(self, path, lufs=-20.0, tp=-1.5):
        """write a 48 kHz stereo WAV normalised (two-pass EBU R128) to `lufs`"""
        import wave
        y = self.master()
        y = y / (np.abs(y).max() + 1e-9) * 0.9
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
        with wave.open(tmp, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        f = f"loudnorm=I={lufs}:TP={tp}:LRA=14"
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", f + ":print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True)
        m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
        f2 = (f + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", f2, "-ar", str(SR), "-c:a", "pcm_s16le", path],
                       check=True)
        os.unlink(tmp)
        return path


# ------------------------------------------------------------------ cues read from a spec

def draw_rate(spec, fps=200):
    """drawing activity over time, split into black and red, from each shot's T maps"""
    total = sum(s["duration"] for s in spec["shots"])
    nb = int(total * fps) + 1
    rate = {"black": np.zeros(nb), "red": np.zeros(nb)}
    t0 = 0.0
    for s in spec["shots"]:
        arts = [("black", s["art"], [(0, 1)])] if "art" in s else []
        arts += [("red" if ly.get("color") == "red" else "black", ly["art"], ly.get("weight", [(0, 1)])) for ly in s.get("layers", [])]
        for color, (L, T), wk in arts:
            m = (L > 0.05) & (T < s["duration"])
            if not m.any():
                continue
            ts = T[m]
            ks = np.array(wk, np.float32)
            w = L[m] * np.interp(ts, ks[:, 0], ks[:, 1])
            h, _ = np.histogram(t0 + ts, bins=nb, range=(0, nb / fps), weights=w)
            rate[color] += h
        t0 += s["duration"]
    out = {}
    for c, r in rate.items():
        r = np.convolve(r, np.ones(6) / 6, mode="same")
        ref = np.percentile(r[r > 0], 75) if (r > 0).any() else 1
        a = 1 - np.exp(-r / (ref + 1e-9))
        out[c] = (np.arange(nb) / fps, a)
    return out


def shot_starts(spec):
    return np.cumsum([0] + [s["duration"] for s in spec["shots"]])


def auto_cues(mix, spec, pen_db=-14, swipe_db=-15, hit_db=-6):
    st = shot_starts(spec)
    rates = draw_rate(spec)
    tout = mix.f(np.arange(n_(mix.dur)) / SR)
    for c, seed, g in (("black", 1, 0), ("red", 2, 1.5)):
        x = np.interp(tout, *rates[c]).astype(np.float32)
        mix.add(pen(x, c, seed), 0, pen_db + g, stem="pen", raw=True)
    for t in st[1:-1]:
        mix.add(swipe(), t - 0.16, swipe_db, stem="swipe")
    for i, s in enumerate(spec["shots"]):
        for f in s.get("flash", []):
            sh = f.get("shake", 0)
            if sh >= 15:
                mix.add(boom(1.0), st[i] + f["t"], hit_db + 2)
            elif sh >= 8:
                mix.add(hit(0.9), st[i] + f["t"], hit_db)
            elif sh > 0:
                mix.add(hit(0.4, 70), st[i] + f["t"], hit_db - 5)
    return st
