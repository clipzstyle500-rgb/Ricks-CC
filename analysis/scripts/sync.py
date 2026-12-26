import json, numpy as np, collections
res = json.load(open('results.json')); md = {o['name']: o for o in json.load(open('motion_detail.json'))}
rng = np.random.default_rng(0)
def word_feats(words, times):
    on = np.array([w['s'] for w in words])
    starts = [0] + [i+1 for i, w in enumerate(words[:-1]) if w['w'][-1:] in '.?!']
    clause = [0] + [i+1 for i, w in enumerate(words[:-1]) if w['w'][-1:] in '.?!,;:']
    gaps = np.array([words[i+1]['s'] - words[i]['e'] for i in range(len(words)-1)])
    out = []
    for t in times:
        d = on - t; k = int(np.argmin(np.abs(d)))
        out.append(dict(dist=float(d[k]), near_sentence=min(abs(on[i]-t) for i in starts),
                        near_clause=min(abs(on[i]-t) for i in clause)))
    return out, on, starts, clause, gaps
agg = collections.defaultdict(list); rand = collections.defaultdict(list)
cover_s = []; cover_c = []; wps = []; pauses = []
for r in res:
    words = json.load(open(f"words_{r['name']}.json"))
    T = [t['t'] for t in r['transitions']]
    f, on, starts, clause, gaps = word_feats(words, T)
    for x, tr in zip(f, r['transitions']):
        for k in x: agg[k].append(x[k]); agg[k + '_' + tr['kind']].append(x[k])
    R = rng.uniform(words[0]['s'], words[-1]['e'], 2000)
    fr, *_ = word_feats(words, R)
    for x in fr:
        for k in x: rand[k].append(x[k])
    # share of sentences/clauses that begin with a new shot (within 0.35 s)
    Ta = np.array(T)
    cover_s.append(np.mean([np.min(np.abs(Ta - on[i])) < 0.35 for i in starts[1:]]))
    cover_c.append(np.mean([np.min(np.abs(Ta - on[i])) < 0.35 for i in clause[1:]]))
    wps.append(len(words) / (words[-1]['e'] - words[0]['s']))
    b = [0] + T + [r['dur']]
    pauses += list(gaps)
P = lambda v, th: round(100 * np.mean(np.abs(np.array(v)) < th))
print('within 0.15s of a word onset: transitions', P(agg['dist'], .15), '% vs random', P(rand['dist'], .15), '%')
print('within 0.35s of a SENTENCE start: transitions', P(agg['near_sentence'], .35), '% vs random', P(rand['near_sentence'], .35))
print('within 0.35s of a clause start: transitions', P(agg['near_clause'], .35), '% vs random', P(rand['near_clause'], .35))
for k in ['camera_travel', 'dissolve', 'hard_cut']:
    print(k, 'word<0.15', P(agg['dist_' + k], .15), 'sentence<0.35', P(agg['near_sentence_' + k], .35), 'clause<.35', P(agg['near_clause_' + k], .35), 'median offset to word', round(float(np.median(agg['dist_' + k])), 3))
print('sentences that start on a new shot', round(100 * np.mean(cover_s)), '%; clauses', round(100 * np.mean(cover_c)), '%')
print('speech rate words/s', round(np.mean(wps), 2), 'median pause', round(float(np.median(pauses)), 3), 'pauses>0.3s', round(100*np.mean(np.array(pauses) > .3)), '%')
d = np.array(agg['dist']); print('offset distribution (cut minus nearest word onset) p25/50/75', np.percentile(d, [25, 50, 75]).round(3))
