#!/usr/bin/env bash
# Download the offline guide voice for the cápsulas (Piper es_MX "claude" high, via the sherpa-onnx releases)
# into reels/.voces/ and install the speech engine. Recorded lines in reels/voz/<episode>/NN.wav replace it.
set -euo pipefail
cd "$(dirname "$0")"
pip install -q "sherpa-onnx<2"
mkdir -p .voces
v=vits-piper-es_MX-claude-high
if [ ! -d ".voces/$v" ]; then
  curl -L -o ".voces/$v.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$v.tar.bz2"
  tar xjf ".voces/$v.tar.bz2" -C .voces && rm ".voces/$v.tar.bz2"
fi
echo "voice ready in reels/.voces/$v"
