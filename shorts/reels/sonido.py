"""Sound effects for the three «¿Y si…?» ink reels: builds an SFX track for each one and lays it into its MP4s.

    python3 shorts/reels/sonido.py                       # all three
    python3 shorts/reels/sonido.py doomsday blackout     # some

Run it after rendering the video (python3 shorts/reels/<name>_tinta.py). It writes
out/<video>_efectos.wav (the SFX alone, to mix under the voice in an editor) and puts the same track
into both MP4s (with and without captions). The voice is not included: add it on top in your editor.
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import sfx  # noqa: E402
from sfx import (Mix, auto_cues, bell, blip, boom, bullet, clicks, drone, fire, heartbeat, hit, hum, klaxon,  # noqa: E402
                 meteor, morse_times, ping, power_down, ring, shimmer, sizzle, sting, tictac, tick, ui_fail,
                 ui_pop, whoosh, wind, zap, brown, lp, stereo, env_ar)

OUT = os.path.join(HERE, "out")


def bed(mix, segs, db=-21):
    """the low pad under the whole reel: (t0, t1, chord, brightness, extra dB) per stretch"""
    for t0, t1, chord, bright, g in segs:
        a, b = mix.g(t0), mix.g(t1)
        d = b - a + 1.2
        x = drone(d, chord, seed=int(t0 * 10), bright=bright)
        x = x * env_ar(d, 0.9, 0.9, 1)[:, None]
        mix.add(x, max(0.0, a - 0.6), db + g, stem="bed", raw=True)


def opening(mix):
    h, _ = sting(0)
    mix.add(h, 0.0, -5, stem="sting")


def closing(mix, t_decide, end):
    s, lead = sting(0.7)
    t = mix.g(t_decide)
    mix.add(s, t + 0.1 - lead, -6, stem="sting", raw=True)
    mix.add(tictac(end - t - 1.2), t + 0.9, -17, stem="tictac", raw=True)


# ------------------------------------------------------------------ 1983

def doomsday(spec, mix=None):
    mix = mix or Mix(sum(s["duration"] for s in spec["shots"]))
    st = auto_cues(mix, spec)
    opening(mix)
    bed(mix, [(0, 26.7, [73.4, 110.0, 174.6], 0.8, 0),        # D minor
              (26.7, 31.9, [73.4, 110.0, 185.0], 1.1, 1),      # the reveal turns to D major
              (31.9, 39.0, [73.4, 110.0, 164.8], 0.9, -1)])
    # hook: the phone rings
    mix.add(ring(1.2), 1.75, -14)
    mix.add(ring(0.9), 3.15, -17)
    # radar: sweep pings, the СТАРТ alarm in step with the blinking word, a blip per missile
    r = st[1]
    for k in range(3):
        mix.add(ping(1150), r + 0.1 + 2.856 * k, -17)
    for j in range(12):
        if 1.5 + 0.5 * j < 7.2:
            mix.add(klaxon(0.3, 430 if j % 2 == 0 else 470), r + 1.5 + 0.5 * j, -21)
    for i, t in enumerate([3.6, 4.3, 4.9, 5.05, 5.2]):
        mix.add(blip(1400 + 180 * i), r + t, -11)
    mix.add(sfx.riser(mix.d(r + 3.0, 2.2), 150, 3000), r + 3.0, -17)
    # the officer: a heartbeat while he decides
    o = st[2]
    for k in range(7):
        mix.add(heartbeat(), o + 0.4 + 0.85 * k, -12 - 0.6 * k)
    # five vs hundreds
    f = st[3]
    mix.add(hit(0.7, 60), f + 1.0, -9)
    g = np.random.default_rng(3)
    for t in np.sort(g.uniform(2.0, 3.3, 22)):
        mix.add(blip(g.uniform(1200, 2400), 0.06), f + t, -27)
    # the clock: steady ticks, then 23 minutes in two seconds
    c = st[4]
    for t in np.arange(0.2, 2.2, 1.0):
        mix.add(tick(), c + t, -11)
    t, dt = 2.2, 0.28
    while t < 4.4:
        mix.add(tick(3000 + 600 * (t - 2.2)), c + t, -14)
        t += dt
        dt = max(0.035, dt * 0.86)
    mix.add(sfx.riser(mix.d(c + 2.2, 2.2), 200, 4000), c + 2.2, -18)
    mix.add(hit(0.6, 55), c + 4.05, -10)
    # the reveal: sunlight on the clouds
    s = st[5]
    mix.add(whoosh(1.2, 300, 1800, 0.5, -0.3, 0.3), s - 0.3, -16)
    mix.add(shimmer(mix.d(s + 0.2, 5.4), 660), s + 0.2, -19)
    mix.add(bell(523, 3.0, 0.8), s + 3.0, -17)
    closing(mix, st[6], mix.dur)
    return mix


# ------------------------------------------------------------------ the asteroid

def armagedon(spec, mix=None):
    mix = mix or Mix(sum(s["duration"] for s in spec["shots"]))
    st = auto_cues(mix, spec)
    opening(mix)
    bed(mix, [(0, 25.7, [65.4, 98.0, 155.6], 0.8, 0),         # C minor
              (25.7, 31.8, [65.4, 98.0, 130.8], 0.6, -2),      # open and quiet for «nosotros»
              (31.8, 39.0, [65.4, 98.0, 146.8], 0.9, -1)])
    mix.add(bullet(), 2.35, -9)                                # «veinte veces más rápida que una bala»
    i = st[1]
    mix.add(meteor(mix.d(i + 0.3, 2.6)), i + 0.3, -6)                          # the streak, landing on the flash at 2.9
    for j in range(4):
        mix.add(whoosh(1.1, 120, 600, 0.25, 0.0, (-1) ** j * 0.7), i + 2.9 + 0.35 * j, -13 - 2 * j)
    mix.add(sizzle(mix.d(st[2] + 0.2, 2.8)), st[2] + 0.2, -17)                     # sulphur
    mix.add(wind(mix.d(st[3] - 0.2, 3.0), 150, 700), st[3] - 0.2, -11)             # black sky
    sp = st[4]
    mix.add(hit(1.0, 50), sp + 0.1, -5)                        # ARMAGEDÓN
    for t in (1.9, 2.3, 2.7):                                  # the red X's
        mix.add(hit(0.4, 62), sp + t + 0.05, -10)
    mix.add(whoosh(1.0, 200, 2600, 0.55, -0.8, 0.8), st[5] + 0.55, -9)   # 30 km per second
    mix.add(whoosh(mix.d(st[5] + 0.2, 2.4), 90, 400, 0.5, 0.6, -0.6), st[5] + 0.2, -16)
    g = st[6]
    rev = whoosh(0.9, 2500, 300, 0.75, 0.6, -0.6)              # «unos segundos antes o después…»
    mix.add(rev, g + 0.0, -14)
    for k in range(3):
        mix.add(tick(), g + 1.3 + 0.3 * k, -15)
    mix.add(hit(0.4, 70), g + 2.1, -15)
    u = st[7]
    for k in range(6):                                         # a tiny mammal's heart
        mix.add(heartbeat(), u + 3.3 + 0.45 * k, -18)
    mix.add(bell(523, 3.0, 0.7), u + 3.9, -15)
    closing(mix, st[8], mix.dur)
    return mix


# ------------------------------------------------------------------ the solar storm

def blackout(spec, mix=None):
    mix = mix or Mix(sum(s["duration"] for s in spec["shots"]))
    st = auto_cues(mix, spec)
    opening(mix)
    bed(mix, [(0, 15.5, [82.4, 123.5, 196.0], 0.8, 0),        # E minor
              (15.5, 18.0, [82.4, 123.5, 164.8], 0.3, -9),     # candle: almost nothing
              (18.0, 27.5, [82.4, 123.5, 196.0], 0.9, 0),
              (27.5, 32.1, [82.4, 123.5, 185.0], 0.8, -1),
              (32.1, 39.0, [82.4, 123.5, 164.8], 0.9, -1)])
    # the Sun fires: a roar and waves leaving it
    dr = mix.d(0.9, 5.4)
    roar = stereo(lp(brown(dr), 160) * env_ar(dr, 0.6, 0.6, 1), width=1)
    mix.add(roar, 0.9, -15)
    for k in range(3):
        mix.add(whoosh(1.5, 150, 1300, 0.4, -0.2, 0.7), 0.9 + 1.82 * k, -12)
    mix.add(hit(0.6, 58), 2.6, -9)                             # 1859
    mix.add(whoosh(mix.d(st[1] + 0.1, 2.3), 250, 2400, 0.7, -0.8, 0.8), st[1] + 0.1, -9)   # 17 hours to Earth
    a = st[2]
    mix.add(shimmer(mix.d(a, 3.2), 1046, seed=12), a, -14)               # the aurora
    mix.add(wind(mix.d(a, 3.2), 300, 1200, seed=5), a, -21)
    tg = st[3]
    mix.add(clicks(morse_times(0.1, 12)), tg, -11)             # the telegraph sounder
    for t in (0.6, 1.1, 1.5, 1.9):
        mix.add(zap(0.35, seed=int(t * 10)), tg + t, -12)
    mix.add(whoosh(0.7, 200, 1500, 0.8, 0.0, 0.0), tg + 1.7, -11)
    mix.add(fire(mix.d(tg + 2.15, 2.6)), tg + 2.15, -9)
    c = st[4]
    mix.add(stereo(lp(brown(mix.d(c, 2.4)), 300)) * 0.5, c, -26)         # candle flame
    td = st[5]
    mix.add(hum(mix.d(td, 5.0)), td, -17)                                  # a city running on electricity
    for t, fq in zip((1.5, 2.2, 2.9, 3.5), (660, 784, 880, 1046)):
        mix.add(ui_pop(fq), td + t, -11)
    for j, fq in enumerate((1046, 880, 784, 660)):
        mix.add(ui_fail(fq), td + 4.3 + 0.2 * j, -11)
    mix.add(power_down(1.8), td + 4.8, -8)
    mix.add(wind(mix.d(td + 5.4, 4.0), 160, 600, seed=6), td + 5.4, -16)
    mix.add(boom(0.4), td + 7.0, -10)                           # BLACKOUT
    s = st[6]
    mix.add(whoosh(mix.d(s + 0.5, 1.9), 200, 2200, 0.55, 0.8, -0.8), s + 0.5, -9)  # 2012: it passes us by
    mix.add(hit(0.5, 66), s + 3.0, -11)
    closing(mix, st[7], mix.dur)
    return mix


REELS = {
    "doomsday": ("doomsday_tinta", "02_doomsday_tinta", doomsday),
    "armagedon": ("armagedon_tinta", "01_armagedon_tinta", armagedon),
    "blackout": ("blackout_tinta", "03_blackout_tinta", blackout),
}


def mux(video, wav):
    tmp = video[:-4] + "_tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp],
                   check=True)
    os.replace(tmp, video)


def main(names):
    import importlib
    for name in names:
        mod, stem, fn = REELS[name]
        spec = importlib.import_module(mod).build()
        wav = os.path.join(OUT, stem + "_efectos.wav")
        fn(spec).export(wav, lufs=-20)
        for v in (stem + ".mp4", stem + "_sin_subtitulos.mp4"):
            p = os.path.join(OUT, v)
            if os.path.exists(p):
                mux(p, wav)
        print(name, "->", wav)


if __name__ == "__main__":
    main(sys.argv[1:] or list(REELS))
