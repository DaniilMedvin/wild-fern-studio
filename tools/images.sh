#!/usr/bin/env bash
# Готовые кадры → webp для сайта и эскизы патио
cd "$(dirname "$0")/.." || exit 1
from=${1:-tools/out/final}
for f in "$from"/*.png; do
  n=$(basename "$f" .png)
  magick "$f" -resize 1920x -quality 80 "public/img/$n.webp"
  magick "$f" -resize 960x -quality 76 "public/img/$n-s.webp"
done
python3 tools/plan.py
