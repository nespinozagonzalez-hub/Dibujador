#!/usr/bin/env bash
# Downloads the handwriting fonts into reels/fonts/ (both SIL Open Font License):
#   Kalam          the notebook reel and the styles that letter by hand
#   Shantell Sans  the cápsulas (a marker hand that stays readable on a phone)
# Optional: without them the reels fall back to the system sans.
set -e
cd "$(dirname "$0")"
mkdir -p fonts
for f in Kalam-Regular Kalam-Bold; do
  curl -sSfL -o "fonts/$f.ttf" "https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/$f.ttf"
done
curl -sSfL -o fonts/OFL-Kalam.txt https://raw.githubusercontent.com/google/fonts/main/ofl/kalam/OFL.txt
curl -sSfL -o fonts/ShantellSans.ttf \
  "https://raw.githubusercontent.com/google/fonts/main/ofl/shantellsans/ShantellSans%5BBNCE,INFM,SPAC,wght%5D.ttf"
curl -sSfL -o fonts/ShantellSans-OFL.txt https://raw.githubusercontent.com/google/fonts/main/ofl/shantellsans/OFL.txt
echo "fonts/ ready"
