"""Pass 23: say-show sync + shot grammar.

1. Say-show: for each shot in scene_inventory.csv (11 originals with word
   timings), does the picture contain a thing the narrator names? When is
   that word said relative to the shot's first frame?
2. Shot grammar: size / angle / subject transitions between consecutive
   shots from full_shot_list.csv, versus a shuffled baseline.
"""
import json, glob, re, random
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

A = '/home/user/Ricks-CC/analysis/'
TR = {'Instinct': 'Instinct', 'Storm Oil': 'Storm', 'Window': 'Window',
      'Pink Prison': 'Pink', 'Railroads': 'Railroads', 'Grave Bell': 'Grave',
      'Roller Coasters': 'Roller', 'Cashiers': 'Cashiers', 'Burglar': 'Burglar',
      'Brain': 'Brain', 'Job Japan': 'Job_Nobody'}
STOP = set('''the and that this with from they them their there then than into onto
what when where which while your you his her him she he its it's was were are
for but not just only even every each some any all one two out off over back
have has had been being will would could should can can't don't doesn't won't
get gets got goes going make makes made says said like know see look looks
really very much more most also because about after before still ever never
again here other another thing things way time first second well called who
why how our ours yet so too did does doing let lets put puts take takes'''.split())

def stem(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    for suf in ('ies', 'es', 's', 'ing', 'ed'):
        if len(w) > 4 and w.endswith(suf):
            return w[:-len(suf)]
    return w

def vis_tokens(r):
    txt = ' '.join(str(r[c]) for c in
                   ['setting', 'characters', 'props', 'set_details', 'text_in_image', 'foreground'])
    return {stem(t) for t in re.findall(r"[A-Za-z']+", txt) if len(t) >= 3} - {stem(s) for s in STOP}

inv = pd.read_csv(A + 'scene_inventory.csv')
rows, pairs = [], []
for v, key in TR.items():
    f = glob.glob(A + f'transcripts/words_*{key}*.json')[0]
    W = json.load(open(f))
    S = inv[inv.video == v].sort_values('start_s').reset_index(drop=True)
    for i, r in S.iterrows():
        t0, t1 = r.start_s, r.start_s + r.dur_s
        vt = vis_tokens(r)
        # words said during the shot
        inside = [w for w in W if t0 <= w['s'] < t1]
        nouns = [w for w in inside if len(stem(w['w'])) >= 3 and stem(w['w']) not in {stem(s) for s in STOP}]
        hits = [w for w in nouns if stem(w['w']) in vt]
        # nearest naming of a visible thing within +-3 s (lead/lag)
        near = [w for w in W if t0 - 3 <= w['s'] < t1 + 1 and stem(w['w']) in vt
                and stem(w['w']) not in {stem(s) for s in STOP} and len(stem(w['w'])) >= 3]
        first = min(near, key=lambda w: abs(w['s'] - t0)) if near else None
        rows.append(dict(video=v, shot=r.shot, start_s=t0, dur_s=r.dur_s,
                         words=len(inside), content_words=len(nouns),
                         shown_words=len(hits),
                         shows_spoken=bool(hits),
                         first_hit=hits[0]['w'] if hits else '',
                         hit_offset_s=round(hits[0]['s'] - t0, 2) if hits else np.nan,
                         nearest_named=first['w'] if first else '',
                         nearest_offset_s=round(first['s'] - t0, 2) if first else np.nan,
                         has_char=str(r.characters) not in ('-', 'nan'),
                         text=str(r.text_in_image) not in ('-', 'nan')))
D = pd.DataFrame(rows)
D.to_csv(A + 'say_show_sync.csv', index=False)

out = {}
out['shots'] = len(D)
out['shows_spoken_pct'] = round(100 * D.shows_spoken.mean(), 1)
out['shots_with_words'] = int((D.words > 0).sum())
sw = D[D.words > 0]
out['shows_spoken_pct_of_talking'] = round(100 * sw.shows_spoken.mean(), 1)
out['hit_share_of_content_words'] = round(100 * D.shown_words.sum() / max(1, D.content_words.sum()), 1)
o = D.hit_offset_s.dropna()
out['hit_offset_median'] = round(o.median(), 2)
out['hit_offset_p25_p75'] = [round(o.quantile(.25), 2), round(o.quantile(.75), 2)]
rel = (D.hit_offset_s / D.dur_s).dropna()
out['hit_pos_in_shot_median'] = round(rel.median(), 2)
n = D.nearest_offset_s.dropna()
out['picture_before_word_pct'] = round(100 * (n > 0.05).mean(), 1)   # picture first, word later
out['on_word_pct'] = round(100 * (n.abs() <= 0.05).mean(), 1)
out['word_before_picture_pct'] = round(100 * (n < -0.05).mean(), 1)
out['by_video'] = D.groupby('video').shows_spoken.mean().mul(100).round(0).to_dict()
out['char_vs_nochar'] = D.groupby('has_char').shows_spoken.mean().mul(100).round(0).to_dict()
out['text_shots_show_spoken'] = round(100 * D[D.text].shows_spoken.mean(), 0)
# random baseline: shuffle pictures against narration within each video
rs = []
random.seed(1)
for _ in range(200):
    tot = cnt = 0
    for v, key in TR.items():
        S = inv[inv.video == v].reset_index(drop=True)
        Dv = D[D.video == v].reset_index(drop=True)
        perm = list(range(len(S))); random.shuffle(perm)
        W = json.load(open(glob.glob(A + f'transcripts/words_*{key}*.json')[0]))
        for i in range(len(S)):
            t0, t1 = Dv.start_s[i], Dv.start_s[i] + Dv.dur_s[i]
            vt = vis_tokens(S.iloc[perm[i]])
            ins = [w for w in W if t0 <= w['s'] < t1 and len(stem(w['w'])) >= 3 and stem(w['w']) not in STOP]
            tot += 1; cnt += any(stem(w['w']) in vt for w in ins)
    rs.append(100 * cnt / tot)
out['random_shows_spoken_pct'] = round(float(np.mean(rs)), 1)

# ---------- shot grammar ----------
F = pd.read_csv(A + 'full_shot_list.csv')
F['size2'] = F['size'].replace({'establishing': 'wide', 'insert': 'insert'})
order = ['wide', 'medium', 'close-up', 'insert']
F = F[F.size2.isin(order)]
T = []
for v, g in F.groupby('video'):
    s = g.sort_values('shot').size2.tolist(); a = g.sort_values('shot').angle.tolist()
    sub = g.sort_values('shot').subject.tolist()
    for i in range(1, len(s)):
        T.append((s[i-1], s[i], a[i-1], a[i], sub[i-1], sub[i], i == 1))
T = pd.DataFrame(T, columns=['s0', 's1', 'a0', 'a1', 'u0', 'u1', 'first'])
M = pd.crosstab(T.s0, T.s1).reindex(index=order, columns=order, fill_value=0)
P = (M.T / M.sum(1)).T
# expected under independence
exp = np.outer(M.sum(1), M.sum(0)) / M.values.sum()
ratio = pd.DataFrame(M.values / exp, index=order, columns=order)
out['size_matrix'] = M.to_dict()
out['size_ratio_vs_random'] = ratio.round(2).to_dict()
out['same_size_cut_pct'] = round(100 * (T.s0 == T.s1).mean(), 1)
out['same_angle_cut_pct'] = round(100 * (T.a0 == T.a1).mean(), 1)
out['same_size_and_angle_pct'] = round(100 * ((T.s0 == T.s1) & (T.a0 == T.a1)).mean(), 1)
out['subject_change_pct'] = round(100 * (T.u0 != T.u1).mean(), 1)
out['first_shot_size'] = F[F.shot == 1].size2.value_counts().to_dict()
last = F.sort_values('shot').groupby('video').tail(1)
out['last_shot_size'] = last.size2.value_counts().to_dict()
# size run lengths
runs = []
for v, g in F.groupby('video'):
    s = g.sort_values('shot').size2.tolist(); k = 1
    for i in range(1, len(s)):
        if s[i] == s[i-1]: k += 1
        else: runs.append(k); k = 1
    runs.append(k)
out['size_run_max'] = int(max(runs)); out['size_run_mean'] = round(float(np.mean(runs)), 2)
out['angle_counts'] = F.angle.value_counts().to_dict()
AM = pd.crosstab(T.a0, T.a1)
out['angle_flip_high_low'] = int(AM.loc['high', 'low'] + AM.loc['low', 'high'])
out['angle_pairs_total'] = int(len(T))
json.dump(out, open(A + 'say_show_grammar_summary.json', 'w'), indent=1, default=str)

# ---------- chart ----------
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
ax[0].hist(D.nearest_offset_s.dropna(), bins=np.arange(-3, 4, 0.25), color='#4a7bd0')
ax[0].axvline(0, color='k', lw=1)
ax[0].set_title('When is the shown thing named?\n(word time minus shot start, s)')
ax[0].set_xlabel('<- word said before cut | word said after cut ->')
bv = D.groupby('video').shows_spoken.mean().mul(100).sort_values()
ax[1].barh(bv.index, bv.values, color='#4a7bd0')
ax[1].axvline(out['random_shows_spoken_pct'], color='#d04a4a', ls='--', label='random pictures')
ax[1].set_title('% of shots that show a word said in that shot'); ax[1].legend()
im = ax[2].imshow(ratio.values, cmap='RdBu_r', vmin=0, vmax=2)
ax[2].set_xticks(range(4)); ax[2].set_xticklabels(order); ax[2].set_yticks(range(4)); ax[2].set_yticklabels(order)
for i in range(4):
    for j in range(4):
        ax[2].text(j, i, f'{M.values[i,j]}\n×{ratio.values[i,j]:.1f}', ha='center', va='center', fontsize=9)
ax[2].set_title('Shot size: from (row) -> to (col)\ncount and × vs random'); fig.colorbar(im, ax=ax[2])
plt.tight_layout(); plt.savefig(A + 'say_show_grammar_chart.png', dpi=110)
print(json.dumps(out, indent=1, default=str))
