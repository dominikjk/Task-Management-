#!/bin/bash
# Installs the build tools into ~/vt (Python 3.12). Needs: ffmpeg, node with playwright + chromium, network access
# to pypi, huggingface.co (+ its CDN hosts) for the Kokoro voice and Whisper models.
set -e
pip install -q uv 2>/dev/null || pip install --break-system-packages -q uv
VT=${VT:-$HOME/vt}
uv python install 3.12 && uv venv -p 3.12 "$VT"
VIRTUAL_ENV="$VT" uv pip install yt-dlp faster-whisper kokoro soundfile pyloudnorm scipy pillow "numpy>=2,<2.3" "transformers<4.50" "spacy>=3.8"
# spaCy English model (the wheel on Hugging Face is 3.7.1 under a generic file name)
curl -sL -o /tmp/en_core_web_sm-3.7.1-py3-none-any.whl https://huggingface.co/spacy/en_core_web_sm/resolve/main/en_core_web_sm-any-py3-none-any.whl
VIRTUAL_ENV="$VT" uv pip install /tmp/en_core_web_sm-3.7.1-py3-none-any.whl && VIRTUAL_ENV="$VT" uv pip install "spacy>=3.8" "numpy>=2,<2.3"
echo "ready: ~/vt/bin/python engine/make.py episodes/<slug>/episode.json"
