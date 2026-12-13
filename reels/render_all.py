"""Render every reel in this folder: python3 render_all.py [--out DIR] [--jobs N] [r01 r05 ...]

Each reel writes <name>_reto.mp4 (the challenge, ends asking for comments), <name>_solucion.mp4 (with the
answer) and <name>_portada.jpg (a cover frame) into reels/videos/ (or --out DIR)."""
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = sys.argv[1:]
    out = args[args.index('--out') + 1] if '--out' in args else os.path.join(HERE, 'videos')
    jobs = int(args[args.index('--jobs') + 1]) if '--jobs' in args else max(1, (os.cpu_count() or 2) // 2)
    pick = [a for a in args if a.startswith('r') and not a.startswith('--')]
    scripts = sorted(glob.glob(os.path.join(HERE, 'r[0-9][0-9]_*.py')))
    if pick: scripts = [s for s in scripts if any(os.path.basename(s).startswith(p) for p in pick)]

    def run(s):
        r = subprocess.run([sys.executable, s, '--out', out], capture_output=True, text=True)
        return s, r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]

    with ThreadPoolExecutor(jobs) as ex:
        for s, code, tail in ex.map(run, scripts):
            print(('OK  ' if code == 0 else 'FAIL') + f' {os.path.basename(s)}  {" ".join(tail)}', flush=True)


if __name__ == '__main__':
    main()
