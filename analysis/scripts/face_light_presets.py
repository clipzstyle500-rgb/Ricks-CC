#!/usr/bin/env python3
"""Pass 21: face-light presets measured from 87 verified hit faces (shot_light_camera.csv, verified=True).
The head is drawn white, so its measured colour IS the shot's light colour. Clustered into 6 looks.
    python face_light_presets.py OUTDIR -> face_light_presets.json, milo_face_light.png"""
import os, sys, json
import cv2, numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import milo_animation as ma, character_kit as ck

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def lab2rgb(L, a, b):
    return tuple(int(v) for v in (cv2.cvtColor(np.array([[[L, a, b]]], np.float32), cv2.COLOR_LAB2RGB)[0, 0] * 255).clip(0, 255))


def presets(k=5):
    V = pd.read_csv(os.path.join(A, 'shot_light_camera.csv')); V = V[V.verified]
    V = V[~((V.video == 'Railroads') & (V.shot == 11))]          # a painted (purple-skinned) character, not light
    X = V[['face_a_m', 'face_b_m']].values.astype(np.float32)
    _, lb, _ = cv2.kmeans(X, k, None, (3, 50, 0.1), 10, cv2.KMEANS_PP_CENTERS, )
    P = []
    for i in range(k):
        g = V[lb.ravel() == i]
        fL, fa, fb = g.face_L_m.median(), g.face_a_m.median(), g.face_b_m.median()
        sL, sa, sb = g.scene_L_m.median(), g.scene_a_m.median(), g.scene_b_m.median()
        P.append(dict(shots=len(g), face_Lab=[round(fL, 1), round(fa, 1), round(fb, 1)], face_rgb=lab2rgb(fL, fa, fb),
                      scene_Lab=[round(sL, 1), round(sa, 1), round(sb, 1)], scene_rgb=lab2rgb(sL, sa, sb),
                      lights=g.light.value_counts().head(3).index.tolist()))
    P.sort(key=lambda p: p['face_Lab'][2])
    names = {0: 'violet night', 1: 'cool blue', 2: 'neutral day', 3: 'soft warm', 4: 'warm lamp'}
    for i, p in enumerate(P): p['name'] = names[i]
    return P


def render(out, P):
    W, H = 2400, 1000; im = Image.new('RGB', (W, H), (238, 235, 228)); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(ck.FONT, n)
    d.text((40, 24), 'Milo under the 5 face lights measured in the hits (head drawn white, light tints it)', font=f(44), fill=ck.K)
    for i, p in enumerate(P):
        x0 = 60 + i * 470; d.rounded_rectangle([x0, 110, x0 + 360, 760], 24, fill=p['scene_rgb'])
        L, _ = ma.head_layer(240, dict(eyes='half', mouth='line'), fill=p['face_rgb'])
        im.paste(L.resize((320, 320)), (x0 + 20, 230), L.resize((320, 320)))
        d.text((x0, 785), p['name'], font=f(38), fill=ck.K)
        d.text((x0, 838), f"face L{p['face_Lab'][0]:.0f} a{p['face_Lab'][1]:+.0f} b{p['face_Lab'][2]:+.0f}", font=f(26), fill=ck.K)
        d.text((x0, 874), f"scene L{p['scene_Lab'][0]:.0f}  ({p['shots']} shots)", font=f(26), fill=ck.K)
        d.text((x0, 910), ', '.join(p['lights'][:2])[:30], font=f(22), fill=(90, 90, 90))
    im.save(os.path.join(out, 'milo_face_light.png'))


if __name__ == '__main__':
    out = sys.argv[1]; P = presets()
    json.dump(P, open(os.path.join(out, 'face_light_presets.json'), 'w'), indent=1); render(out, P)
    for p in P: print(p['name'], p['shots'], p['face_Lab'], p['scene_Lab'], p['lights'])
