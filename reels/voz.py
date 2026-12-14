"""voz.py -- the voice-over for the cápsulas.

Each line of the script is spoken by a human recording if there is one, or else by an offline synthetic voice
that works as a guide track (pista guía) for timing and for the presenter to record over:

    reels/voz/<episode>/<NN>.wav    a recorded line (any rate, mono or stereo) -- always wins
    reels/.voces/<model>/           the synthetic voice (sherpa-onnx + a Piper model, see get_voice.sh)

Lines are cached in reels/.cache/voz so a re-render does not synthesise again.
"""
import hashlib
import os
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
MODEL = os.environ.get('GAMIAULA_VOZ', 'vits-piper-es_MX-claude-high')
CACHE = os.path.join(HERE, '.cache', 'voz')
_tts = None


def _model_dir():
    d = MODEL if os.path.isabs(MODEL) else os.path.join(HERE, '.voces', MODEL)
    if not os.path.isdir(d):
        raise SystemExit(f'no voice model in {d}: run reels/get_voice.sh (or record the lines in reels/voz/)')
    return d


def _engine():
    global _tts
    if _tts is None:
        import glob
        import sherpa_onnx
        d = _model_dir()
        onnx = sorted(glob.glob(os.path.join(d, '*.onnx')))[0]
        cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=onnx, tokens=os.path.join(d, 'tokens.txt'),
                                                       data_dir=os.path.join(d, 'espeak-ng-data'),
                                                       noise_scale=0.55, noise_scale_w=0.7, length_scale=1.0),
            num_threads=4))
        _tts = sherpa_onnx.OfflineTts(cfg)
    return _tts


def read_wav(path):
    """any wav -> float mono at SR (ffmpeg resamples)"""
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def _save(path, x, rate):
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm.tobytes())


def _trim(x, thr=0.006):
    """cut leading and trailing silence, keeping 40 ms"""
    idx = np.nonzero(np.abs(x) > thr)[0]
    if not len(idx): return x
    a, b = max(0, idx[0] - int(0.04 * SR)), min(len(x), idx[-1] + int(0.06 * SR))
    return x[a:b]


def _polish(x):
    """a gentle voice chain: high-pass, a soft compressor and a fixed level"""
    if len(x) < 32: return x
    y = x - np.convolve(x, np.ones(64) / 64, 'same')            # ~ 110 Hz high-pass (removes rumble)
    env = np.sqrt(np.convolve(y * y, np.ones(int(0.03 * SR)) / int(0.03 * SR), 'same')) + 1e-6
    rms = np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) if np.any(np.abs(y) > 0.01) else 0.1
    thr = rms * 1.2
    gain = np.where(env > thr, (thr / env) ** 0.4, 1.0)           # 1.67:1 above the threshold
    y = y * gain
    return y / (np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) + 1e-9) * 0.16


def line(text, episode=None, idx=None, speed=1.0):
    """one spoken line as float mono at SR"""
    if episode is not None and idx is not None:
        rec = os.path.join(HERE, 'voz', episode, f'{idx:02d}.wav')
        if os.path.exists(rec):
            return _polish(_trim(read_wav(rec)))
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(f'{MODEL}|{speed}|{text}'.encode()).hexdigest()[:16]
    path = os.path.join(CACHE, key + '.wav')
    if not os.path.exists(path):
        a = _engine().generate(text, sid=0, speed=speed)
        _save(path, np.asarray(a.samples, np.float64), a.sample_rate)
    return _polish(_trim(read_wav(path)))
