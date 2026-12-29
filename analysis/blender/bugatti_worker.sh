#!/bin/bash
# Render worker for the Bugatti Short: renders whole sets and packs each set's frames as JPG into analysis/render_parts/bug_<set>.tar
#   bash analysis/blender/bugatti_worker.sh SET[:A:B] [SET ...]   (A:B = frame range)      (run from the repository root)
set -e
ROOT=$(pwd)
python -c "import bpy" 2>/dev/null || pip install -q bpy==5.3.1
python -c "import cv2, scipy, PIL, numpy" 2>/dev/null || pip install -q opencv-python-headless scipy pillow numpy
FR=/tmp/claude-0/s/543218172822/scratchpad/bug_anim; mkdir -p $FR analysis/render_parts
for SPEC in "$@"; do
  S=${SPEC%%:*}; RNG=""; [ "$SPEC" != "$S" ] && RNG="--frames $(echo $SPEC | cut -d: -f2) $(echo $SPEC | cut -d: -f3)"
  (cd analysis/blender && python bugatti_anim.py $S $RNG 2>&1 | grep -E "^frame|Error|Traceback" || true)
  rm -rf /tmp/pack_$S; mkdir -p /tmp/pack_$S
  python - "$FR" "$S" "/tmp/pack_$S" <<'PY'
import sys, os, glob, json
from PIL import Image
fr, s, out = sys.argv[1:]; n = 0
for j in sorted(glob.glob(os.path.join(fr, '????.json'))):
    if json.load(open(j)).get('set') != s: continue
    p = j[:-5] + '.png'
    if os.path.exists(p): Image.open(p).convert('RGB').save(os.path.join(out, os.path.basename(p)[:-4] + '.jpg'), quality=95); n += 1
print('packed', s, n)
PY
  tar -cf analysis/render_parts/bug_$S.tar -C /tmp/pack_$S .
  ls -la analysis/render_parts/bug_$S.tar
done
