#!/usr/bin/env python3
"""Ricks Clips style scorecard: one command, any Short.

    python ricks_scorecard.py video.mp4 [--title "The X That ..."] [--out DIR] [--no-captions]
    python ricks_scorecard.py --build-baseline v1.mp4 v2.mp4 ...   # writes baseline.json

Measures edit, camera, voice, caption, picture and script features, then compares each
with the range of the 14 Ricks Clips 10M+ story Shorts (baseline.json next to this file).
Needs: opencv-python, numpy, scipy, librosa, faster-whisper, ffmpeg.
"""
import sys, os, re, json, argparse, subprocess, tempfile
import numpy as np, cv2
from scipy.ndimage import median_filter

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- frames
def read_frames(path):
    """One pass: small grey + HSV hist (for transitions), camera motion, caption mask, shot luma."""
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W, H = 180, 320
    m = np.ones((H, W), np.uint8); m[int(H*.6):int(H*.8)] = 0
    G, Hs, rows, cmask, L = [], [], [], [], []
    prevg = None
    while True:
        ok, fr = cap.read()
        if not ok: break
        Hf, Wf = fr.shape[:2]
        f = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1, 2], m, [16, 8, 8], [0, 180, 0, 256, 0, 256]); Hs.append(cv2.normalize(h, h).flatten())
        G.append(cv2.resize(g, (90, 160), interpolation=cv2.INTER_AREA))
        L.append(cv2.cvtColor(f, cv2.COLOR_BGR2LAB)[..., 0].mean() / 2.55)
        # caption band (white text + dark outline), scaled from 720x1280 band y 860-945
        y0, y1 = int(Hf*860/1280), int(Hf*945/1280); x0, x1 = int(Wf*40/720), int(Wf*680/720)
        bg = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        cmask.append(((bg > 225).astype(np.uint8) & cv2.dilate((bg < 50).astype(np.uint8), np.ones((5, 5)))))
        r = dict(tx=0., ty=0., scale=1., inl=0., diff=0.)
        if prevg is not None:
            r['diff'] = float(cv2.absdiff(g, prevg)[m > 0].mean())
            pts = cv2.goodFeaturesToTrack(prevg, 300, 0.01, 6, mask=m)
            if pts is not None and len(pts) >= 12:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prevg, g, pts, None, winSize=(21, 21), maxLevel=3)
                st = st.flatten() == 1
                if st.sum() >= 10:
                    M, inl = cv2.estimateAffinePartial2D(pts[st], nxt[st], method=cv2.RANSAC, ransacReprojThreshold=1.0)
                    if M is not None:
                        c = np.array([W/2, H/2]); cc = M[:, :2] @ c + M[:, 2]
                        r.update(tx=float(cc[0]-c[0]), ty=float(cc[1]-c[1]), scale=float(np.hypot(M[0, 0], M[1, 0])), inl=float(inl.sum()/len(pts)))
        rows.append(r); prevg = g
    return fps, np.array(G, np.float32), np.array(Hs, np.float32), rows, cmask, np.array(L)

# ---------------------------------------------------------------- edit
def edit(fps, g, h, R, L):
    K = 6; N = len(g); dur = N / fps
    m = np.ones(g.shape[1:], bool); m[int(160*.6):int(160*.8)] = False
    Sk = np.zeros(N); Hk = np.zeros(N)
    for i in range(K, N-K):
        Sk[i] = np.abs(g[i-K]-g[i+K])[m].mean(); Hk[i] = cv2.compareHist(h[i-K], h[i+K], cv2.HISTCMP_BHATTACHARYYA)
    f = lambda k: np.array([r[k] for r in R])
    d1, inl, tx, ty, sc = f('diff'), f('inl'), f('tx'), f('ty'), f('scale'); mv = np.hypot(tx, ty)
    peaks = []
    for i in np.where((Sk > 30) & (Hk > 0.30))[0]:
        lo, hi = max(0, i-12), min(N, i+13)
        if Sk[i] == Sk[lo:hi].max() and (not peaks or i-peaks[-1] > 12): peaks.append(i)
    trans = []
    for p in peaks:
        lo, hi = max(1, p-K-2), min(N, p+K+3); wd = d1[lo:hi]; top = np.sort(wd)[::-1]
        wl, wh = max(1, p-12), min(N, p+13)
        fast = (((mv[wl:wh] > 2.5) | (np.abs(sc[wl:wh]-1) > 0.02)) & (inl[wl:wh] > 0.12)).sum()
        base = np.median(d1[max(1, p-45):min(N, p+45)]); thr = base + 0.3*(wd.max()-base)
        q = lo + int(np.argmax(wd)); a = b = q
        while a > 1 and d1[a-1] > thr: a -= 1
        while b < N-1 and d1[b+1] > thr: b += 1
        if fast >= 6: kind = 'travel'
        elif (top[0] > 20 and len(top) > 1 and top[1] < 0.4*top[0]) or b-a+1 <= 2: kind = 'cut'
        elif L[lo:hi].min() < 7 or L[lo:hi].max() > 92: kind = 'fade'
        else: kind = 'dissolve'
        trans.append(dict(t=p/fps, kind=kind, frames=int(b-a+1)))
    mvs, scs = median_filter(mv, 7), median_filter(sc, 7)
    moving = ((mvs > 0.4) | (np.abs(scs-1) > 0.0015)) & (median_filter(inl, 7) > 0.45)
    for p in peaks: moving[max(0, p-K):p+K+1] = False
    moves = []; i = 0
    while i < N:
        if moving[i]:
            j = i
            while j < N and (moving[j] or (j+6 < N and moving[j:j+6].any())): j += 1
            if j-i >= 10:
                s = np.median(scs[i:j]); moves.append(dict(t0=i/fps, t1=j/fps, zoom=('in' if s > 1 else 'out') if abs(s-1) > 0.0015 else ''))
            i = j
        else: i += 1
    bounds = [0] + [t['t'] for t in trans] + [dur]
    return dict(dur=dur, trans=trans, moves=moves, shots=np.diff(bounds), bounds=bounds, moving_pct=100*moving.sum()/N)

# ---------------------------------------------------------------- audio
def audio(path, tmp):
    wav = os.path.join(tmp, 'a.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', '16000', wav], check=True)
    e = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
    import librosa
    from faster_whisper import WhisperModel
    y, sr = librosa.load(wav, sr=16000)
    segs, _ = WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(y, word_timestamps=True, vad_filter=False)
    words = [dict(w=w.word.strip(), s=float(w.start), e=float(w.end)) for s in segs for w in s.words]
    f0 = librosa.yin(y, fmin=70, fmax=400, sr=sr)
    return lufs, words, float(np.median(f0[(f0 > 80) & (f0 < 350)]))

# ---------------------------------------------------------------- metrics
def metrics(path, title=None):
    with tempfile.TemporaryDirectory() as tmp:
        fps, g, h, R, cm, L = read_frames(path)
        E = edit(fps, g, h, R, L)
        lufs, W, pitch = audio(path, tmp)
    dur = E['dur']; sl = E['shots']; k = [t['kind'] for t in E['trans']]; nt = max(1, len(k))
    ws = np.array([w['s'] for w in W]); T0, T = W[0]['s'], W[-1]['e']
    # captions
    ev = []
    for i in range(1, len(cm)):
        a, c = cm[i-1], cm[i]; u = (a | c).sum()
        if u > 80 and (a ^ c).sum()/u > 0.5 and c.sum() > 60 and (not ev or i-ev[-1] > 3): ev.append(i)
    lag = np.array([e/fps - ws[np.argmin(abs(ws-e/fps))] for e in ev]) if ev else np.array([9.])
    on = np.mean([c.sum() > 60 for c in cm])
    # script
    text = ' '.join(w['w'] for w in W); toks = re.findall(r"[a-z']+", text.lower())
    sents = [s for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
    first = len(sents[0].split()) if sents else 0
    gaps = np.array([W[i+1]['s']-W[i]['e'] for i in range(len(W)-1)])
    q = [np.sum((ws >= T0+i*(T-T0)/4) & (ws < T0+(i+1)*(T-T0)/4))/((T-T0)/4) for i in range(4)]
    syl = lambda w: max(1, len(re.findall(r'[aeiouy]+', w)))
    fk = 0.39*len(toks)/max(1, len(sents)) + 11.8*np.mean([syl(t) for t in toks]) - 15.59
    # hook & pace
    hook_end = 0.07*dur
    hook_shots = [s for s, b in zip(sl, E['bounds']) if b < hook_end] or [sl[0]]
    mid = [int((E['bounds'][i]+E['bounds'][i+1])/2*fps) for i in range(len(sl))]
    shotL = np.array([L[min(x, len(L)-1)] for x in mid])
    evt = sorted([t['t'] for t in E['trans']] + [mm['t0'] for mm in E['moves']]); eg = np.diff([0]+evt+[dur])
    mz = [mm['zoom'] for mm in E['moves']]
    M = dict(
        duration_s=dur, shots=len(sl), avg_shot_s=float(np.mean(sl)), hook_avg_shot_s=float(np.mean(hook_shots)),
        longest_shot_s=float(sl.max()), travel_pct=100*k.count('travel')/nt, dissolve_pct=100*k.count('dissolve')/nt,
        cut_pct=100*k.count('cut')/nt, fades=k.count('fade'), camera_moving_pct=E['moving_pct'],
        push_in_share_pct=100*mz.count('in')/max(1, len(mz)), longest_still_gap_s=float(eg.max()),
        loudness_lufs=lufs, voice_pitch_hz=pitch, words=len(W), words_per_s=len(W)/(T-T0),
        pace_flatness=float(max(q)/max(0.1, min(q))), longest_pause_s=float(gaps.max()) if len(gaps) else 0,
        talk_starts_s=T0, end_after_last_word_s=dur-T, first_sentence_words=first, you_count=toks.count('you')+toks.count('your'),
        so_count=toks.count('so'), you_see=len(re.findall(r'you see', text.lower())), grade_level=float(fk),
        caption_on_pct=100*on, words_per_caption=len(W)/max(1, len(ev)), caption_lag_ms=1000*float(np.median(lag)),
        caption_within3f_pct=100*float(np.mean(abs(lag) <= 3/fps)), dark_shot_pct=100*float(np.mean(shotL < 35)))
    # --- first 3 seconds and cut timing (passes 13 and 15)
    spd = np.array([np.hypot(r['tx'], r['ty']) + abs(r['scale']-1)*90 if r['inl'] > 0.3 else 0 for r in R])
    mvf = np.where(spd > 0.8)[0]
    clause = np.array([w['s'] for i, w in enumerate(W) if i == 0 or re.search(r'[.!?,;]$', W[i-1]['w'])])
    tt = np.array([t['t'] for t in E['trans']])
    se = next((i for i, w in enumerate(W) if re.search(r'[.!?]$', w['w'])), len(W)-1)
    M.update(first_transition_s=float(tt[0]) if len(tt) else dur, first_camera_move_s=float(mvf[0]/fps) if len(mvf) else dur,
             hard_cut_in_first_1s=int(sum(1 for t in E['trans'] if t['t'] < 1 and t['kind'] == 'cut')),
             frame0_brightness_offset=float(abs(L[0]-L.mean())), hook_sentence_end_s=float(W[se]['e']),
             cuts_on_clause_pct=100*float(np.mean([np.min(abs(clause-t)) < 0.3 for t in tt])) if len(tt) else 0.)
    if title:
        M['title_the_x_that'] = int(bool(re.match(r'^(the|this|how one)\b.*\b(that|who)\b', title.lower())))
        M['title_why'] = int(title.lower().startswith('why'))
        M['title_what_if'] = int(bool(re.match(r'^(what if|would you)', title.lower())))
    return {k_: (round(v, 2) if isinstance(v, float) else v) for k_, v in M.items()}, text

# ---------------------------------------------------------------- report
# slack added to ranges that 14 videos make unrealistically tight
TOL = {'first_camera_move_s': 0.5, 'hard_cut_in_first_1s': 0, 'first_transition_s': 0.3, 'talk_starts_s': 0.3, 'caption_on_pct': 2, 'loudness_lufs': 0.7, 'end_after_last_word_s': 0.15,
       'pace_flatness': 0.05, 'longest_pause_s': 0.1, 'caption_lag_ms': 20, 'caption_within3f_pct': 5, 'words_per_caption': 0.1,
       'words_per_s': 0.15, 'voice_pitch_hz': 10}
HINT = {
 'duration_s': 'hits sit at 60-67 s; <45 s and >67 s medians were 1.7M and 0.9M',
 'avg_shot_s': 'new picture about every 2.2 s', 'hook_avg_shot_s': 'hook cuts fastest (~1.6 s)',
 'travel_pct': 'most transitions are camera travels', 'cut_pct': 'hard cuts are rare', 'fades': 'never fade to black',
 'camera_moving_pct': 'camera moves most of the time', 'longest_still_gap_s': 'no 4 s+ stretch without a cut or move',
 'loudness_lufs': 'master at -14 LUFS', 'words_per_s': 'about 3.7 words/s', 'pace_flatness': 'same speed start to end',
 'longest_pause_s': 'almost no pauses', 'talk_starts_s': 'speak on frame 1', 'end_after_last_word_s': 'cut ~0.3 s after last word',
 'first_sentence_words': 'short first sentence', 'caption_on_pct': 'caption always on', 'words_per_caption': '1-2 words per caption',
 'caption_lag_ms': 'caption lands on the word', 'shots': 'hits use about 27 shots', 'you_count': 'talk to the viewer at least once ("you")',
 'you_see': 'hits say "You see" about once before the explanation', 'grade_level': 'keep words simple (grade 5-7)',
 'hook_avg_shot_s': 'hook cuts fastest (~1.6-1.8 s)', 'dark_shot_pct': 'use some night/dark shots for contrast', 'first_transition_s': 'first scene change at ~1 s (travel or dissolve)', 'first_camera_move_s': 'camera moves from frame 1',
 'hard_cut_in_first_1s': 'no hard cut in the first second', 'frame0_brightness_offset': 'frame 0 clearly brighter or darker than the rest',
 'hook_sentence_end_s': 'finish the hook sentence by ~3.5-4 s', 'cuts_on_clause_pct': 'change picture on new sentences/clauses', 'so_count': 'many "So," starts = filler (flop Samurai had 6)'}

CAPTION = ('caption_on_pct', 'words_per_caption', 'caption_lag_ms', 'caption_within3f_pct')

def in_range(k, v, b):
    lo, hi = round(b['p10'] - TOL.get(k, 0), 2), round(b['p90'] + TOL.get(k, 0), 2)
    if k in ('caption_on_pct',): hi = min(hi, 100)
    if k in ('talk_starts_s', 'end_after_last_word_s', 'cut_pct'): lo = max(lo, 0)
    return lo, hi, lo - 1e-9 <= v <= hi + 1e-9

def hit_scores(base, per_video):
    """Score the 14 hits on the same metrics, so the comparison stays fair with --no-captions."""
    return sorted(sum(in_range(k, m[k], b)[2] for k, b in base.items()) for m in per_video.values())

def report(M, base, title, path, hits):
    out = [f'# Scorecard: {os.path.basename(path)}', '' if not title else f'Title: **{title}**', '',
           '| Metric | This video | Hits range (p10-p90) | Hits median | |', '|---|---|---|---|---|']
    fails = 0; n = 0
    for k, v in M.items():
        if k not in base: continue
        md = base[k]['median']; lo, hi, ok = in_range(k, v, base[k]); n += 1; fails += (not ok)
        out.append(f"| {k} | {v} | {lo} - {hi} | {md} | {'OK' if ok else 'CHECK'} {'' if ok else '- ' + HINT.get(k, '')} |")
    out.insert(3, f'**Style match: {n-fails}/{n} metrics inside the range of the 14 hits.**  ')
    out.insert(4, f'The 14 hits themselves score {hits[0]}-{hits[-1]}/{n} (median {np.median(hits):g}). Inside the range means "made like the hits"; it does not guarantee views.\n')
    return '\n'.join(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('videos', nargs='+'); ap.add_argument('--title'); ap.add_argument('--out', default='.')
    ap.add_argument('--build-baseline', action='store_true')
    ap.add_argument('--no-captions', action='store_true', help='skip the 4 caption metrics (videos made without captions)'); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.build_baseline:
        allm = {}
        for v in a.videos:
            M, text = metrics(v); allm[os.path.basename(v)] = M; print(os.path.basename(v)[:40], M, flush=True)
        keys = next(iter(allm.values())).keys()
        base = {k: dict(p10=round(float(np.percentile([m[k] for m in allm.values()], 10)), 2), median=round(float(np.median([m[k] for m in allm.values()])), 2),
                        p90=round(float(np.percentile([m[k] for m in allm.values()], 90)), 2)) for k in keys}
        json.dump(dict(per_video=allm, baseline=base), open(os.path.join(HERE, 'baseline.json'), 'w'), indent=1)
        print('baseline written')
    else:
        B = json.load(open(os.path.join(HERE, 'baseline.json'))); base = B['baseline']
        if a.no_captions: base = {k: v for k, v in base.items() if k not in CAPTION}
        hits = hit_scores(base, B['per_video'])
        for v in a.videos:
            M, text = metrics(v, a.title)
            md = report(M, base, a.title, v, hits)
            o = os.path.join(a.out, os.path.splitext(os.path.basename(v))[0][:40] + '_scorecard.md')
            open(o, 'w').write(md + '\n\n## Transcript\n\n' + text + '\n'); print(md); print('->', o)
