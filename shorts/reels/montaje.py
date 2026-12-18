"""Final cut of the «¿Y si…?» ink reels with the recorded voice: picture, captions and effects follow the voice.

    python3 shorts/reels/montaje.py                  # all three
    python3 shorts/reels/montaje.py doomsday         # one
    python3 shorts/reels/montaje.py --audio-only     # only the mix (fast), no video render

For each reel:
1. the voice (voz/<name>.wav) gets its pauses tightened to PAUSE_CAP s and is sped up (pitch kept) to TARGET s;
2. every script line is placed where the voice says it (LINES: start, end in the original WAV), and
   KNOTS pin a few drawings to the exact word (the missiles on «uno, dos, cinco», the impact on «golpeó»…);
3. the video is re-timed to those marks (render.py timewarp), the captions too;
4. the effects (sonido.py) follow the same warp, then the voice is EQ'd and compressed, the effects
   carved around the voice band and ducked under it, and the mix is normalised to −14 LUFS.

Output: out/final/<NN_name>_FINAL.mp4 (+ _sin_subtitulos) and the mix as WAV.
"""
import argparse
import importlib
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import render  # noqa: E402
import sfx  # noqa: E402
import sonido  # noqa: E402

OUT = os.path.join(HERE, "out", "final")
VOZ = os.path.join(HERE, "voz")
SR = sfx.SR
PAUSE_CAP = 0.3   # longest pause kept, in seconds
TARGET = 39.0     # final length of each short, in seconds: the voice is sped up (pitch kept) to fit
LEAD = 0.3        # the opening hit sounds before the first word
HOLD = 2.0        # the A/B card stays on after the last word

# where each script line is spoken in the original WAV (start, end), in script order
LINES = {
    "doomsday": [(1.0, 6.1), (6.8, 8.0), (9.6, 12.1), (13.3, 15.6), (16.9, 20.3), (21.2, 22.9), (24.0, 26.0),
                 (26.9, 28.0), (29.2, 32.8), (34.9, 35.7), (36.7, 39.6), (40.8, 43.6), (45.0, 47.8),
                 (49.6, 54.0), (55.3, 57.2), (59.4, 60.6), (61.6, 64.7)],
    "armagedon": [(0.2, 3.4), (4.2, 7.5), (8.7, 14.2), (15.5, 18.3), (18.9, 22.5), (23.4, 27.8), (28.8, 30.4),
                  (31.4, 35.0), (36.8, 40.9), (42.0, 44.2), (44.9, 46.7), (48.4, 51.3), (52.9, 57.7),
                  (59.8, 60.5), (61.2, 65.5)],
    "blackout": [(0.2, 3.6), (4.4, 6.0), (6.9, 10.0), (10.9, 13.4), (14.4, 17.9), (19.0, 20.6), (21.4, 22.6),
                 (23.8, 27.4), (28.2, 29.8), (30.5, 35.0), (36.0, 39.2), (40.1, 42.1), (43.0, 46.1), (47.4, 49.0),
                 (50.1, 53.0), (53.9, 57.0)],
}

# picture events pinned to a word: (time in the 39 s cut, time in the original WAV);
# DROP lists line starts (39 s cut) replaced by those pins
KNOTS = {
    "doomsday": [(5.5, 14.9),                              # СТАРТ on «¡Lanzamiento!»
                 (7.6, 16.9), (8.3, 18.3), (9.2, 19.7),    # missiles on «un misil… dos… cinco»
                 (25.7, 46.0)],                            # «23 minutos»
    "armagedon": [(4.4, 7.6), (7.3, 8.75), (7.7, 10.6),    # meteor after «bala», impact on «golpeó», «mil millones»
                  (17.2, 33.9)],                           # the last X on «borradas»
    "blackout": [(13.7, 22.1),                             # ¡FUEGO!
                 (19.5, 30.5), (20.2, 31.9), (20.9, 33.2), (21.5, 34.4)],  # the four icons, one per word
}
DROP = {"doomsday": [5.6, 7.8], "armagedon": [4.5, 7.8], "blackout": [19.6]}

STEMS = {"doomsday": "02_doomsday", "armagedon": "01_armagedon", "blackout": "03_blackout"}


# ------------------------------------------------------------------ voice

def read_voice(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def silences(path, db=-38, min_d=0.3):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=n={db}dB:d={min_d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    v = [float(l.split(":")[1].split("|")[0]) for l in err.splitlines() if "silence_start" in l or "silence_end" in l]
    return list(zip(v[::2], v[1::2]))


def tighten(x, sil, cap=PAUSE_CAP, fade=0.015):
    """cut the middle of every pause longer than `cap`; returns the new voice and a time map old -> new"""
    keep, t = [], 0.0
    for a, b in sil:
        if b - a > cap:
            keep.append((t, a + cap / 2))
            t = b - cap / 2
    keep.append((t, len(x) / SR))
    parts, xs, ys, pos = [], [], [], 0.0
    nf = int(fade * SR)
    for s0, s1 in keep:
        seg = x[int(s0 * SR):int(s1 * SR)].copy()
        if len(seg) > 2 * nf:
            seg[:nf] *= np.linspace(0, 1, nf)
            seg[-nf:] *= np.linspace(1, 0, nf)
        parts.append(seg)
        xs += [s0, s1]
        ys += [pos, pos + (s1 - s0)]
        pos += len(seg) / SR
    m = lambda t: float(np.interp(t, xs, ys))  # noqa: E731
    return np.concatenate(parts), m


def speed_up(x, tempo):
    """faster speech, same pitch (rubberband, tuned for voice)"""
    if tempo <= 1.001:
        return x
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                          "-af", f"rubberband=tempo={tempo:.4f}:window=short:transients=mixed:pitchq=quality",
                          "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def write_wav(path, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def loudnorm(src, dst, lufs, tp=-1.0, extra=""):
    f = f"loudnorm=I={lufs}:TP={tp}:LRA=11"
    pre = (extra + ",") if extra else ""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", pre + f + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    f2 = (f + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", pre + f2, "-ar", str(SR), "-c:a", "pcm_s16le", dst],
                   check=True)


VOICE_FX = ("highpass=f=85,equalizer=f=220:t=q:w=1:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=3,"
            "equalizer=f=9000:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2")


def final_mix(voice_wav, fx_wav, out_wav, tmp):
    """voice in front (EQ + compression), effects carved around 3 kHz and ducked under the voice"""
    v = os.path.join(tmp, "v.wav")
    loudnorm(voice_wav, v, -16, extra=VOICE_FX)
    fc = ("[0:a]aformat=channel_layouts=stereo,asplit=2[v][key];"
          "[1:a]equalizer=f=2800:t=q:w=1.4:g=-5,equalizer=f=180:t=q:w=1:g=-2,volume=-4dB[fx];"
          "[fx][key]sidechaincompress=threshold=0.015:ratio=8:attack=15:release=380:makeup=1[duck];"
          "[v][duck]amix=inputs=2:normalize=0[m]")
    mix = os.path.join(tmp, "m.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-i", fx_wav, "-filter_complex", fc, "-map", "[m]",
                    "-c:a", "pcm_s16le", mix], check=True)
    loudnorm(mix, out_wav, -14, tp=-1.0)


# ------------------------------------------------------------------ one reel

def build(name, audio_only=False):
    mod = importlib.import_module(name + "_tinta")
    spec = mod.build()
    script = mod.SCRIPT
    lines = LINES[name]
    assert len(lines) == len(script), (name, len(lines), len(script))
    old_total = sum(s["duration"] for s in spec["shots"])

    # voice: tighten the long pauses, then everything is placed in the new voice time
    src = os.path.join(VOZ, name + ".wav")
    x = read_voice(src)
    xt, m = tighten(x, silences(src))
    tempo = max(1.0, (len(xt) / SR) / (TARGET - LEAD - HOLD))
    xt = speed_up(xt, tempo)
    voice = np.concatenate([np.zeros(int(LEAD * SR), np.float32), xt])
    T = lambda t: LEAD + m(t) / tempo  # noqa: E731  original WAV time -> output time
    total = TARGET
    voice = voice[:int((total - 0.5) * SR)]
    print(f"{name}: voz x{tempo:.2f}")

    # picture knots: line starts, minus the dropped ones, plus the word pins
    knots = {0.0: 0.0, old_total: total}
    for (t0, _, _), (a, _) in zip(script, lines):
        if not any(abs(t0 - d) < 1e-6 for d in DROP[name]):
            knots[t0] = T(a)
    for o, a in KNOTS[name]:
        knots[o] = T(a)
    warp = sorted(knots.items())
    for (o1, n1), (o2, n2) in zip(warp, warp[1:]):
        assert o2 > o1 and n2 > n1, (name, (o1, n1), (o2, n2))

    # captions where the voice says them
    caps = []
    for i, ((_, _, text), (a, b)) in enumerate(zip(script, lines)):
        t0 = T(a) - 0.05
        nxt = T(lines[i + 1][0]) - 0.08 if i + 1 < len(lines) else total - 0.3
        caps.append({"t0": t0, "t1": min(nxt, T(b) + 0.9) if i + 1 < len(lines) else nxt, "text": text})

    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, "tmp_" + name)
    os.makedirs(tmp, exist_ok=True)
    stem = STEMS[name]

    # effects in the new time, then the final mix
    mix = sfx.Mix(total, warp=warp)
    sonido.REELS[name][2](spec, mix)
    fx = os.path.join(OUT, stem + "_efectos.wav")
    mix.export(fx, lufs=-20)
    vw = os.path.join(tmp, "voz.wav")
    write_wav(vw, np.pad(voice, (0, int(total * SR) - len(voice))))
    final = os.path.join(OUT, stem + "_mezcla.wav")
    final_mix(vw, fx, final, tmp)

    json.dump({"total": total, "warp": warp, "captions": caps}, open(os.path.join(tmp, "timing.json"), "w"), indent=1,
              ensure_ascii=False)
    if audio_only:
        return final

    spec["timewarp"] = warp
    spec["captions"] = caps
    spec["out"] = os.path.join(tmp, "video.mp4")
    spec["clean"] = os.path.join(tmp, "video_clean.mp4")
    render.render(spec)
    for v, suffix in ((spec["out"], "_FINAL.mp4"), (spec["clean"], "_FINAL_sin_subtitulos.mp4")):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-i", final, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                        os.path.join(OUT, stem + suffix)], check=True)
    return os.path.join(OUT, stem + "_FINAL.mp4")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--audio-only", action="store_true")
    a = ap.parse_args()
    for n in a.names or list(STEMS):
        print(n, "->", build(n, a.audio_only))
