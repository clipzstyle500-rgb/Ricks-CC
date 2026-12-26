#!/bin/bash
# Parallel render worker for the bridge Short v5: renders day-set frames [A, B) and packs them for the main session.
#   bash analysis/blender/render_worker.sh A B NAME     (run from the repository root)
set -e
A=$1; B=$2; NAME=$3; ROOT=$(pwd)
python -c "import bpy" 2>/dev/null || pip install -q bpy==5.3.1
python -c "import cv2, scipy, PIL, pandas" 2>/dev/null || pip install -q opencv-python-headless scipy pillow pandas
FR=/tmp/claude-0/s/543218172822/scratchpad/anim; mkdir -p $FR
cd analysis/blender && python bridge_anim.py day --frames $A $B 2>&1 | grep -E "^frame|Error|Traceback" || true; cd $ROOT
rm -rf /tmp/pack_$NAME; mkdir -p analysis/render_parts /tmp/pack_$NAME
python - "$FR" "$A" "$B" "/tmp/pack_$NAME" <<'PY'
import sys, os, glob, shutil
from PIL import Image
fr, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
n = 0
for p in sorted(glob.glob(os.path.join(fr, '????.png'))):
    f = int(os.path.basename(p)[:4])
    if a <= f < b:
        Image.open(p).convert('RGB').save(os.path.join(out, f'{f:04d}.jpg'), quality=95); n += 1
        j = p[:-4] + '.json'
        if os.path.exists(j): shutil.copy(j, out)
print('packed', n)
PY
tar -cf analysis/render_parts/$NAME.tar -C /tmp/pack_$NAME .
ls -la analysis/render_parts/$NAME.tar
