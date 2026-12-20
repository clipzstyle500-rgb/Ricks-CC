"""Pass 26 chart: each camera metric divided by the Ricks median (1.0 = Ricks). Grey band = Ricks p25-p75."""
import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
T = pd.read_csv('camera_measure/_ricks_vs_milo.csv', index_col=0)
lab = {'flow_mag': 'how much the picture moves', 'parallax_resid': 'parallax (near vs far)', 'parallax_p90': 'parallax, strongest 10%',
       'spd_med': 'camera speed (typical)', 'spd_p90': 'camera speed bursts', 'moving_share': 'frames with camera moving',
       'rot_frames': 'frames with roll', 'jitter': 'handheld shake', 'abs_zoom_shot_med': 'zoom per shot', 'pan_shot_med': 'pan per shot'}
T = T.loc[list(lab)]; m = T.ricks_med
fig, ax = plt.subplots(figsize=(10, 6.4), dpi=150); y = range(len(T))[::-1]
for yi, (k, r) in zip(y, T.iterrows()):
    ax.plot([r.ricks_p25 / m[k], r.ricks_p75 / m[k]], [yi, yi], color='#d6d6d6', lw=12, solid_capstyle='round', zorder=1)
ax.axvline(1, color='#666666', lw=1, zorder=2)
ax.scatter(T.v1 / m, list(y), s=70, color='#257de0', edgecolor='white', lw=2, zorder=3, label='Milo v1 (flat zoom)')
ax.scatter(T.v2 / m, list(y), s=70, color='#f47230', edgecolor='white', lw=2, zorder=4, label='Milo v2 (3D camera)')
ax.set_yticks(list(y)); ax.set_yticklabels([lab[k] for k in T.index], color='#191919')
ax.set_xlabel('times the Ricks median  (1 = same as Ricks; grey band = middle half of the 14 Ricks videos)', color='#666666')
for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
ax.tick_params(left=False); ax.grid(axis='x', color='#eeeeee'); ax.set_axisbelow(True)
ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(0.4, -0.1), ncol=2); ax.set_title('Camera movement: Milo v1 and v2 vs Ricks (same measuring tool)', loc='left', color='#191919')
plt.tight_layout(); plt.savefig('camera_measure/camera_ricks_vs_milo.png')
