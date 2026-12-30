#!/bin/bash
# Render frames [A,B) of a Blender scene script in N processes. Frames that exist are skipped, so a stopped render can be started again.
# X="--take K" bash analysis/scripts/render_range.sh SCRIPT.py OUT_DIR A B N [scale %] [samples]
# Preview: N=3, 25-40 %, 3-4 samples. Full size: N=2 (never more), 66.67 %, 6 samples, about 16-20 s per frame in all.
O=$(realpath -m "$2"); export GTFR=$O; mkdir -p "$O"; cd "$(dirname "$0")/../blender" || exit 1; A=$3; B=$4; N=$5
for i in $(seq 0 $((N-1))); do s=$((A+(B-A)*i/N)); e=$((A+(B-A)*(i+1)/N)); python3 $1 $X --scale ${6:-25} --samples ${7:-4} --range $s $e >"$O.p$i" 2>&1 & done
wait; grep -hE "Error|error:" "$O".p*; echo done
