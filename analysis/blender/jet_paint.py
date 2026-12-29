#!/usr/bin/env python3
"""Paint for the 737 ("Boeing 737 100" by helijah, Sketchfab 28e201042a8441f1bd4403578eda1231, CC Attribution): airline name, number and logo erased, own red + gold colours, all panel lines, doors and windows kept.
python jet_paint.py SOURCE.png   ->  sf/<uid>/paint.png (git-ignored)"""
import sys, os, cv2, numpy as np
a = cv2.imread(sys.argv[1])[..., :3].copy(); BL, GR = (196, 112, 36), (52, 208, 66)
def near(im, c, t=60): return (np.abs(im.astype(int) - np.array(c)).sum(2) < t)
bl, gr = [np.median(a[near(a, c)], 0) for c in (BL, GR)]; assert bl[0] > bl[2] + 80 and gr[1] > gr[2] + 80
for x0, y0, x1, y1, c in ((662, 816, 778, 844, bl), (254, 960, 372, 986, bl), (388, 782, 450, 800, gr), (576, 926, 638, 944, gr)): a[y0:y1, x0:x1] = c
hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); t = np.zeros(a.shape[:2], np.uint8); t[140:300, 590:1022] = ((hsv[140:300, 590:1022, 1] > 120) * 255).astype(np.uint8); t = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); cs, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); t[:] = 0; cv2.drawContours(t, [c for c in cs if cv2.contourArea(c) > 500], -1, 255, -1); a[t > 0] = bl
a[244:268, 240:446] = a[244:268, 470:676].mean((0, 1)) if False else a[230, 340]
a = cv2.resize(a, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC); a = cv2.bilateralFilter(a, 7, 30, 5); hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; w = np.clip((s - 70) / 70, 0, 1)[..., None]
g = np.exp(-((h - 57) / 14) ** 2)[..., None]; b = np.exp(-((h - 105) / 12) ** 2)[..., None]; k = (v / 205)[..., None]; out = a * (1 - w * np.clip(g + b, 0, 1)) + w * (g * np.array([40, 170, 245]) * k + b * np.array([34, 30, 196]) * k)
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf', '28e201042a8441f1bd4403578eda1231', 'paint.png'); cv2.imwrite(p, out.clip(0, 255).astype(np.uint8)); print(p)
