#!/usr/bin/env bash
# Downloads the handwriting font used by the notebook reel (Kalam, SIL Open Font License) into reels/fonts/.
# Optional: without it the reels fall back to the system sans.
set -e
cd "$(dirname "$0")"
mkdir -p fonts
for f in Kalam-Regular Kalam-Bold; do
  curl -sSfL -o "fonts/$f.ttf" "https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/$f.ttf"
done
curl -sSfL -o fonts/OFL-Kalam.txt https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/OFL.txt
echo "fonts/ ready"
