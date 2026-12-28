"""Pass 27 summary: flicker / blur / shimmer, Ricks (14) vs Milo clips. Writes quality_measure/_summary.csv + chart."""
import pandas as pd, numpy as np, glob, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
FLASH = {'MILO_v2': (210, 228), 'MILO_v3': (210, 228)}      # lightning in our clips is on purpose (Storm Oil has it too)
R = []
for f in sorted(glob.glob('quality_measure/*.csv')):
    n = f.split('/')[-1][:-4]
    if n.startswith('_'): continue
    d = pd.read_csv(f); cut = d['diff'] > 12; cut = cut | cut.shift(1, fill_value=False) | cut.shift(-1, fill_value=False)
    e = d[~cut & (d.index > 0)]
    if n in FLASH: e = e[~e.frame.between(*FLASH[n])]
    R.append(dict(v=n, flicker_p99=e.dL.quantile(.99), flicker_frames=(e.dL > 1.0).mean() * 100, sharp=d.sharp.median(),
                  bg_sharp=d.bg_sharp.median(), mid_sharp=d.mid_sharp.median(), bg_ratio=(d.bg_sharp / d.mid_sharp).median(),
                  shimmer=e.shimmer.median(), soft_frames=(d.sharp < 0.35 * d.sharp.median()).mean() * 100))
R = pd.DataFrame(R).set_index('v'); R.round(3).to_csv('quality_measure/_summary.csv')
r = R[~R.index.str.startswith('MILO')]; mil = [i for i in R.index if i.startswith('MILO')]
T = pd.DataFrame({'p25': r.quantile(.25), 'ricks_med': r.median(), 'p75': r.quantile(.75), **{m: R.loc[m] for m in mil}}).round(3)
print(T); T.to_csv('quality_measure/_ricks_vs_milo.csv')
lab = {'sharp': 'whole-frame sharpness', 'mid_sharp': 'middle (character) sharpness', 'bg_sharp': 'background sharpness',
       'bg_ratio': 'background vs middle', 'shimmer': 'fine texture movement', 'flicker_p99': 'brightness jumps (worst 1%)'}
T = T.loc[list(lab)]; m = T.ricks_med; cols = {'MILO_v2': '#257de0', 'MILO_v3': '#f47230'}
fig, ax = plt.subplots(figsize=(10, 5), dpi=150); y = list(range(len(T)))[::-1]
for yi, (k, row) in zip(y, T.iterrows()):
    ax.plot([row.p25 / m[k], row.p75 / m[k]], [yi, yi], color='#d6d6d6', lw=12, solid_capstyle='round', zorder=1)
ax.axvline(1, color='#666666', lw=1)
for mm in mil:
    if mm in cols: ax.scatter(T[mm] / m, y, s=70, color=cols[mm], edgecolor='white', lw=2, zorder=3, label=mm.replace('MILO_', 'Milo '))
ax.set_yticks(y); ax.set_yticklabels([lab[k] for k in T.index]); ax.set_xlabel('times the Ricks median (1 = Ricks; grey = middle half of the 14 Ricks videos)', color='#666666')
for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
ax.tick_params(left=False); ax.grid(axis='x', color='#eeeeee'); ax.set_axisbelow(True)
ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(0.4, -0.13), ncol=3)
ax.set_title('Picture quality: Milo v2 and v3 vs Ricks (same measuring tool)', loc='left')
plt.tight_layout(); plt.savefig('quality_measure/quality_ricks_vs_milo.png')
