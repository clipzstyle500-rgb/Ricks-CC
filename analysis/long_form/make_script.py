#!/usr/bin/env python3
"""One source -> YouTube long video format.  python make_script.py handshake  (reads handshake/story.txt)
story.txt: @title / @desc / @tags / @voice KEY=Name, "# chapter", "## place | picture | camera | sounds", then lines; "KEY: words" = spoken line, all else = narrator.
Writes VIDEO_SCRIPT.md, VIDEO_SCRIPT.html and prints checks."""
import sys, re, html, os, statistics as st
os.chdir(sys.argv[1]); WPM = 220
fmt = lambda w: '%d:%02d' % divmod(round(w / WPM * 60), 60)
titles, desc, tags, names, C = [], [], '', {}, []
for l in open('story.txt'):
    l = l.rstrip()
    if l.startswith('@title '): titles.append(l[7:])
    elif l.startswith('@desc'): desc.append(l[6:])
    elif l.startswith('@tags '): tags = l[6:]
    elif l.startswith('@voice '): k, v = l[7:].split('=', 1); names[k] = v
    elif l.startswith('## '):
        s = [x.strip() for x in l[3:].split(' | ')]; assert len(s) == 4, l; C[-1][1].append((s, []))
    elif l.startswith('# '): C.append((l[2:], []))
    elif l:
        m = re.match(r'([A-Z_]+): (.*)', l); k, t = m.groups() if m else ('NARRATOR', l); assert k == 'NARRATOR' or k in names, l
        L = C[-1][1][-1][1]
        if L and L[-1][0] == k == 'NARRATOR': L[-1] = (k, L[-1][1] + ' ' + t)
        else: L.append((k, t))
wc = lambda t: len(t.split()); pos = 0; T = []; ch = []; cnt = {}; words = []
for t, S in C:
    ch.append((pos, t))
    for s, L in S:
        a = pos
        for k, x in L: pos += wc(x); words.append(x); cnt[k] = cnt.get(k, 0) + 1
        T.append((a, pos))
tot = pos; ns = len(T); unused = set(names) - set(cnt); assert not unused, unused
D = '\n'.join(desc) + '\n\nCHAPTERS\n' + '\n'.join(f'{fmt(p)} {t}' for p, t in ch) + '\n\n' + tags
vo = sorted(((k, v) for k, v in cnt.items() if k != 'NARRATOR'), key=lambda a: -a[1]); pl = lambda n: f'{n} line' + 's' * (n > 1)
info = f'About {fmt(tot)}, {tot} words, {ns} scenes, {len(C)} chapters. Times are a plan; the real voice sets the final times.'
md = [f'# {titles[0]}', f'Rio Clips, YouTube long video, 16:9. {info}', '## Titles'] + [f'{i+1}. {t}' for i, t in enumerate(titles)] + ['', '## Description', '```', D, '```', '## Voices', 'The narrator (Rio voice) reads everything that is not a spoken line.', ''] + [f'- {names[k]}: {pl(v)}' for k, v in vo]
E = html.escape; H = []; i = 0
for ci, (t, S) in enumerate(C):
    md.append(f'\n## {fmt(ch[ci][0])} Chapter {ci+1}: {t}'); H.append(f'<h2><span>{fmt(ch[ci][0])}</span> {ci+1}. {E(t)}</h2>')
    for s, L in S:
        a, b = T[i]; i += 1; tm = f'{fmt(a)}–{fmt(b)}'
        md += [f'\n### Scene {i} ({tm}) {s[0]}', f'- **Picture:** {s[1]}', f'- **Camera:** {s[2]}', f'- **Sounds:** {s[3]}', ''] + [f'> **{k}:** {x}  ' for k, x in L]
        H.append(f'<section><header><b>Scene {i}</b><i>{tm}</i><em>{E(s[0])}</em></header><dl><dt>Picture</dt><dd>{E(s[1])}</dd><dt>Camera</dt><dd>{E(s[2])}</dd><dt>Sounds</dt><dd>{E(s[3])}</dd></dl><div class=v>' + ''.join(f'<p class="{"n" if k == "NARRATOR" else "q"}"><b>{k}</b><span>{E(x)}</span></p>' for k, x in L) + '</div></section>')
open('VIDEO_SCRIPT.md', 'w').write('\n'.join(md) + '\n')
css = '@page{size:A4;margin:14mm 13mm}*{box-sizing:border-box}body{font:11.5pt/1.45 "DejaVu Sans","Liberation Sans",sans-serif;color:#23201c;margin:0}h1{font-size:23pt;line-height:1.15;margin:0 0 6pt}h2{font-size:15pt;margin:20pt 0 8pt;padding-bottom:4pt;border-bottom:2pt solid #f0b81e;break-after:avoid}h2 span{color:#a86d00}h3{font-size:12.5pt;margin:14pt 0 4pt;break-after:avoid}pre{break-inside:avoid;white-space:pre-wrap;font-family:inherit;font-size:10pt;line-height:1.45;background:#faf3e0;padding:9pt;border-radius:4pt;margin:0}section{margin:0 0 13pt}header{display:flex;gap:9pt;align-items:baseline;break-after:avoid;margin-bottom:3pt}header i{font-style:normal;color:#a86d00}header em{font-style:normal;margin-left:auto;color:#6b645a}dl{display:grid;grid-template-columns:54pt 1fr;gap:1pt 8pt;margin:0 0 5pt;padding:6pt 9pt;background:#faf3e0;border-radius:4pt;font-size:10pt;break-inside:avoid;break-after:avoid}dt{color:#7d5a10}dd{margin:0}.v p{display:grid;grid-template-columns:78pt 1fr;gap:8pt;margin:3pt 0;break-inside:avoid}.v b{font-size:8pt;padding-top:3pt;color:#7a7266}.q b{color:#c2355c}.q span{font-weight:bold}ol,ul{margin:4pt 0;padding-left:18pt}'
open('VIDEO_SCRIPT.html', 'w').write(f'<!doctype html><html lang=en><meta charset=utf-8><title>{E(titles[0])}</title><style>{css}</style><h1>{E(titles[0])}</h1><p>Rio Clips, YouTube long video (16:9). {info}</p><h3>Titles</h3><ol>' + ''.join(f'<li>{E(t)}</li>' for t in titles) + '</ol><h3>Voices</h3><p style="margin:0">The narrator (Rio voice) reads everything that is not a spoken line.</p><ul>' + ''.join(f'<li>{E(names[k])}: {pl(v)}</li>' for k, v in vo) + f'</ul><h3>Description for YouTube</h3><pre>{E(D)}</pre>' + ''.join(H))
sen = [wc(x) for w in words for x in re.split(r'(?<=[.!?])\s+', w) if x]
print(info, '| median sentence', st.median(sen), 'longest', max(sen), '| title length', [len(t) for t in titles])
for (p, t) in ch: print(f'{p/tot*100:5.1f}%  {fmt(p)}  {t}')
