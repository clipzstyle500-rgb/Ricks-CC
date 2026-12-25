"""Build the Ricks Clips library: one folder per character and one per prop, plus effects / sound / camera / colour-change files.
Data: hand labels (cast_data.py) + scene_inventory.csv + per_shot_from_frames.csv + character_shot_labels.csv + teardown listen.json.
Pictures: ref.jpg = real frames from the hits (study only, never put in our videos); drawn.png = our Ricks-look drawing (ricks_draw.py), front + 3/4.
Usage: python build_library.py [--no-draw] [--shots DIR]   (DIR = one frame per shot, named <video>_<shot>.jpg)
"""
import os, sys, json, re, glob, argparse
import pandas as pd
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(A, 'scripts'))
import cast_data as CD

LISTEN = {'Brain': 'bd1966d2', 'Burglar': 'af379a47', 'Cart': '95f47065', 'Cashiers': '8c047806', 'Grave Bell': '3d7c5dfc', 'Instinct': '089c80d1',
          'Job Japan': 'e38d13df', 'Pink Prison': '2787ed52', 'Railroads': '396e126c', 'Roller Coasters': '87b20a34', 'Second Draw': 'a5e46eac',
          'Storm Oil': '12f3ec2f', 'Window': '215bc651'}
TITLE = {'Brain': "Your Brain's Secret Idea Zone", 'Burglar': 'The Burglar Who Only Moved Furniture', 'Cart': 'How One Cart Stopped an Entire Army',
         'Cashiers': 'Why Cashiers Keep Winning The Lottery', 'Grave Bell': 'What the Grave Bell Really Meant', 'Instinct': 'The Instinct That Makes You Crash',
         'Job Japan': 'The Job Nobody Wants in Japan', 'Pink Prison': 'The Pink Prison Cell Experiment', 'Railroads': "Why Perfect Railroads Don't Work",
         'Roller Coasters': 'This Shape Saved Roller Coasters', 'Second Draw': 'Why the Second Draw Always Wins', 'Storm Oil': 'Why Sailors Carried Storm Oil',
         'Window': "The Window That Breaks Japan's Gambling Law"}
COLOUR_WORDS = ['purple', 'red glowing', 'glowing', 'red eyes', 'spiral', 'x-ray', 'see-through', 'sweat', 'steam', 'blush', 'dizzy', 'bruise', 'bandage', 'shake', 'tint', 'hypno']


def cam_word(r):
    z, px, py = r.cam_zoom_pct, r.cam_pan_x, r.cam_pan_y
    w = []
    if z > 4: w.append(f'push-in {z:.0f}%')
    elif z < -4: w.append(f'pull-out {-z:.0f}%')
    if abs(px) > 15: w.append('pan ' + ('right' if px > 0 else 'left'))
    if abs(py) > 15: w.append('tilt ' + ('down' if py > 0 else 'up'))
    return ', '.join(w) or 'near still (slow drift)'


def sfx_list(v):
    p = os.path.join(A, 'teardowns/ricksclips-style/work', LISTEN[v], 'listen.json')
    if not os.path.exists(p): return [], {}
    d = json.load(open(p)); out = []
    for s in d['sfx']:
        lab = (s.get('clap') or [{}])[0].get('label', '')
        out.append(dict(t=round(float(s['t']), 2), kind=s['measured_kind'], sounds_like=lab, sure=bool(s.get('sure')), on_cut=float(s.get('after_cut') if s.get('after_cut') is not None else 9) < 0.1))
    m = d['music']
    music = dict(present_pct=m['present_pct'], style=[x['label'] for x in m.get('clap_style', [])[:2]], mood=[x['label'] for x in m.get('clap_mood', [])[:2]],
                 plays=m.get('plays'), stops=m.get('stops'))
    return out, music


def slug(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:48]


def strip(paths, h=300):
    ims = [Image.open(p) for p in paths if os.path.exists(p)]
    if not ims: return None
    ims = [im.resize((int(im.width * h / im.height), h)) for im in ims]
    out = Image.new('RGB', (sum(i.width for i in ims) + 6 * (len(ims) - 1), h), (20, 20, 20)); x = 0
    for im in ims: out.paste(im, (x, 0)); x += im.width + 6
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--no-draw', action='store_true'); ap.add_argument('--shots', default='/tmp/claude-0/s/543218172822/scratchpad/lib/shots')
    a = ap.parse_args()
    inv = pd.read_csv(os.path.join(A, 'scene_inventory.csv')); inv = inv[inv.video.isin(LISTEN)]
    cam = pd.read_csv(os.path.join(A, 'per_shot_from_frames.csv')).set_index(['video', 'shot'])
    lab = pd.read_csv(os.path.join(A, 'character_shot_labels.csv')).set_index(['video', 'shot'])
    SFX = {v: sfx_list(v) for v in LISTEN}
    OUT = HERE; os.makedirs(os.path.join(OUT, 'characters'), exist_ok=True); os.makedirs(os.path.join(OUT, 'props'), exist_ok=True)

    def shot_info(r):
        k = (r.video, r.shot); c = cam.loc[k] if k in cam.index else None; t0, t1 = r.start_s, r.start_s + r.dur_s
        return dict(shot=int(r.shot), start_s=float(r.start_s), dur_s=float(r.dur_s), on_screen=str(r.characters), setting=str(r.setting), light=str(r.light),
                    props=[p.strip() for p in str(r.props).split(';') if p.strip() not in ('-', 'nan', '')],
                    effects=[p.strip() for p in str(r.effects).split(';') if p.strip() not in ('-', 'nan', '')],
                    foreground=str(r.foreground), camera=cam_word(c) if c is not None else '',
                    colours=str(c.main_colours) if c is not None else '', narration=str(c.words) if c is not None else '',
                    expression=str(lab.loc[k].main_expression) if k in lab.index else '',
                    sfx=[s for s in SFX[r.video][0] if t0 - 0.05 <= s['t'] < t1])

    # ---------- characters ----------
    drawer = None
    if not a.no_draw:
        import ricks_draw as RD, ricks_specs as RS; drawer = RD
    index = []
    for ch in CD.C:
        g = inv[inv.video == ch['video']]
        hit = g[g.characters.astype(str).str.lower().apply(lambda s: any(m.lower() in s for m in ch['match']))]
        shots = [shot_info(r) for r in hit.itertuples()]
        rec = {k: v for k, v in ch.items() if k not in ('kit', 'match')}
        rec.update(video_title=TITLE[ch['video']], head_shared=CD.HEAD_ALL, eyes_shared=CD.EYES_ALL, mouth_shared=CD.MOUTH_ALL, body_shared=CD.BODY_ALL,
                   n_shots=len(shots), screen_time_s=round(sum(s['dur_s'] for s in shots), 1), shots=shots,
                   props_seen=sorted({p for s in shots for p in s['props']}), effects_seen=sorted({p for s in shots for p in s['effects']}),
                   camera_moves=[f"shot {s['shot']}: {s['camera']}" for s in shots], sounds=[f"{s['shot']}@{x['t']}s {x['kind']} ({x['sounds_like']})" for s in shots for x in s['sfx']],
                   music=SFX[ch['video']][1])
        d = os.path.join(OUT, 'characters', ch['id']); os.makedirs(d, exist_ok=True)
        json.dump(rec, open(os.path.join(d, 'info.json'), 'w'), indent=1)
        md = [f"# {ch['role']}  ({TITLE[ch['video']]})", '', f"- **Hair:** {ch['hair']}", f"- **Head:** {ch['head']}", f"- **Eyes:** {ch['eyes']}", f"- **Brows:** {ch['brows']}",
              f"- **Mouth:** {ch['mouth']}", f"- **Extras:** {ch['extras']}", f"- **Dress:** {ch['dress']}", f"- **Colours:** {', '.join(ch['colours'])}", f"- **Body:** {ch['body']}",
              f"- **Expressions:** {', '.join(ch['expr'])}", f"- **Actions:** {', '.join(ch['actions'])}", f"- **Effects / colour changes:** {', '.join(ch['fx']) or '-'}",
              f"- **Screen time:** {rec['screen_time_s']} s in {len(shots)} shots", f"- **Props:** {', '.join(rec['props_seen'][:20]) or '-'}",
              f"- **Music:** {', '.join(rec['music'].get('style', []))}; mood {', '.join(rec['music'].get('mood', []))}", '', '| shot | time | on screen | camera | sound |', '|---|---|---|---|---|']
        md += [f"| {s['shot']} | {s['start_s']:.1f}s +{s['dur_s']:.1f} | {s['on_screen']} | {s['camera']} | {'; '.join(x['kind'] for x in s['sfx']) or '-'} |" for s in shots]
        md += ['', 'ref.jpg = real frames (study only). drawn.png = our Ricks-look drawing, expressions.png = 6 faces, front + 3/4.']
        open(os.path.join(d, 'info.md'), 'w').write('\n'.join(md))
        st = strip([os.path.join(a.shots, f"{ch['video']}_{s['shot']:02d}.jpg") for s in shots[:8]])
        if st: st.save(os.path.join(d, 'ref.jpg'), quality=82)
        spec = RS.S.get(ch['id']) if drawer else None
        if spec:
            W = Image.new('RGB', (640, 640), (226, 216, 202))
            for i, (v, e) in enumerate((('front', 'deadpan'), ('34', 'smug'))):
                im = RD.draw(spec, v, e, (300, 600)); im.thumbnail((300, 610)); W.paste(im, (i * 320 + (320 - im.width) // 2, 625 - im.height), im)
            from PIL import ImageChops
            bg_ = Image.new('RGB', (320, 640), (226, 216, 202)); parts = [W.crop((0, 0, 320, 640)), W.crop((320, 0, 640, 640))]
            parts = [q.crop(ImageChops.difference(q, bg_).getbbox()) for q in parts]; Hh = max(q.height for q in parts)
            W = Image.new('RGB', (parts[0].width + parts[1].width + 60, Hh + 40), (226, 216, 202)); W.paste(parts[0], (20, Hh + 20 - parts[0].height)); W.paste(parts[1], (parts[0].width + 40, Hh + 20 - parts[1].height))
            W.save(os.path.join(d, 'drawn.png'))
            E = Image.new('RGB', (6 * 190, 230), (232, 226, 216))
            for k, e in enumerate(['deadpan', 'happy', 'smug', 'angry', 'shocked', 'closed']):
                im = RD.draw(spec, 'front', e, (300, 600)); im = im.crop((0, 0, im.width, int(im.height * 0.5))); im.thumbnail((180, 220))
                E.paste(im, (k * 190 + (190 - im.width) // 2, 225 - im.height), im)
            E.save(os.path.join(d, 'expressions.png'))
        index.append(dict(id=ch['id'], video=ch['video'], role=ch['role'], shots=len(shots), screen_time_s=rec['screen_time_s']))
        print(ch['id'], len(shots))

    # ---------- props: one folder each ----------
    props = {}
    for r in inv.itertuples():
        for p in str(r.props).split(';'):
            p = p.strip()
            if p in ('-', 'nan', ''): continue
            props.setdefault(slug(p), dict(name=p, uses=[]))['uses'].append(r)
    pidx = []
    for k, P in props.items():
        uses = [shot_info(r) | dict(video=r.video) for r in P['uses']]
        d = os.path.join(OUT, 'props', k); os.makedirs(d, exist_ok=True)
        json.dump(dict(name=P['name'], videos=sorted({u['video'] for u in uses}), n_shots=len(uses), uses=uses), open(os.path.join(d, 'info.json'), 'w'), indent=1)
        st = strip([os.path.join(a.shots, f"{u['video']}_{u['shot']:02d}.jpg") for u in uses[:4]], h=240)
        if st: st.save(os.path.join(d, 'ref.jpg'), quality=78)
        pidx.append(dict(id=k, name=P['name'], shots=len(uses), videos=sorted({u['video'] for u in uses})))

    # ---------- effects, colour changes, sound, camera ----------
    fx = {}
    for r in inv.itertuples():
        for e in str(r.effects).split(';'):
            e = e.strip()
            if e not in ('-', 'nan', ''): fx.setdefault(e, []).append(f'{r.video} #{r.shot}')
    json.dump(dict(sorted(fx.items(), key=lambda x: -len(x[1]))), open(os.path.join(OUT, 'effects.json'), 'w'), indent=1)
    cc = [dict(video=r.video, shot=int(r.shot), what=f'{r.characters} | {r.effects}') for r in inv.itertuples()
          if any(w in (str(r.characters) + ' ' + str(r.effects)).lower() for w in COLOUR_WORDS)]
    cc += [dict(video=ch['video'], character=ch['id'], what=f) for ch in CD.C for f in ch['fx'] if any(w in f.lower() for w in COLOUR_WORDS)]
    json.dump(cc, open(os.path.join(OUT, 'colour_changes.json'), 'w'), indent=1)
    json.dump({v: dict(title=TITLE[v], music=SFX[v][1], sfx=SFX[v][0]) for v in LISTEN}, open(os.path.join(OUT, 'sound.json'), 'w'), indent=1)
    camd = {}
    for v in LISTEN:
        sub = cam.loc[v] if v in cam.index.get_level_values(0) else None
        if sub is None: continue
        camd[v] = [dict(shot=int(s), start_s=float(r.start_s), dur_s=float(r.dur_s), move=cam_word(r), speed=float(r.cam_speed)) for s, r in sub.iterrows()]
    json.dump(camd, open(os.path.join(OUT, 'camera.json'), 'w'), indent=1)
    json.dump(dict(characters=index, props=sorted(pidx, key=lambda x: -x['shots'])), open(os.path.join(OUT, 'index.json'), 'w'), indent=1)

    # contact sheet of drawn cast
    if drawer:
        ims = [(i['id'], os.path.join(OUT, 'characters', i['id'], 'drawn.png')) for i in index]
        ims = [(n, Image.open(p)) for n, p in ims if os.path.exists(p)]; cols = 8; tw, th = 300, 310
        S_ = Image.new('RGB', (cols * tw, ((len(ims) + cols - 1) // cols) * (th + 24)), (226, 216, 202)); dr = ImageDraw.Draw(S_)
        for j, (n, im) in enumerate(ims):
            from PIL import ImageChops
            bb = ImageChops.difference(im.convert('RGB'), Image.new('RGB', im.size, (226, 216, 202))).getbbox(); im = im.crop(bb) if bb else im
            im.thumbnail((tw, th)); x, y = (j % cols) * tw, (j // cols) * (th + 24); S_.paste(im, (x + (tw - im.width) // 2, y + th - im.height)); dr.text((x + 8, y + th + 4), n, fill=(30, 30, 30))
        S_.save(os.path.join(OUT, 'cast_drawn_sheet.jpg'), quality=85)
    print('characters', len(index), 'props', len(pidx), 'effects', len(fx), 'colour changes', len(cc))


if __name__ == '__main__':
    main()
