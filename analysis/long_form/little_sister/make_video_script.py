#!/usr/bin/env python3
"""script.txt -> VIDEO_SCRIPT.md + VIDEO_SCRIPT.html (YouTube long video format): python make_video_script.py
Words come straight from script.txt; scenes below only hold paragraph numbers, place, picture, camera, sounds."""
import re, html, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
WPM = 220
P = re.split(r'\n\s*\n', open('script.txt').read().strip())
SPK = ('MIA HERO MIA MIA HERO MUM MIA HERO MIA HERO DARIO HERO DARIO SAM SAM HERO SAM HERO HERO HERO HERO MIA HERO MUM MIA MIA HERO MIA HERO MIA HERO HERO MIA HERO SAM HERO SAM SAM SAM SAM SAM MAYOR MAYOR HERO MIA MIA SAM HERO DARIO DARIO MIA HERO HERO MIA HERO MIA HERO MIA MIA MIA MIA HERO MIA MIA HERO MIA HERO MIA MIA DARIO TINY_BOY MIA MIA WALKIE BRUNO').split()
C = [  # chapter title, [(first, last paragraph, place, picture, camera, sounds)]
 ('The luckiest boy in the world', [
  (0, 1, 'School street', 'He walks and smiles at his phone. High above, a flowerpot tips off a window sill.', 'Start close on him, fly up the wall to the pot', 'steps, phone tap, clay scrape'),
  (2, 4, 'School street', 'He bends down to his lace. The pot flies over his back and bursts. He looks at the sky and smiles.', 'Follow the pot down, then quick zoom to his happy face', 'whistle of the fall, clay crash'),
  (5, 5, 'School street', 'Mia slips tiny scissors into her raincoat pocket. She looks left and right like an agent.', 'Go down from his head to hers, zoom on the scissors', 'scissor snip, pocket button'),
  (6, 6, 'Dream pictures', 'Quick jokes: a wasp turns away from him, a piece of dog poo is pulled out from under his shoe on a string.', 'Travel sideways past each joke', 'buzz, string pull, soft step')]),
 ('Breakfast is a mission', [
  (7, 9, 'His bedroom', 'He sleeps with his mouth open. Under the bed: Mia, a torch, a yellow walkie-talkie.', 'Slow glide from his face down under the bed', 'snore, walkie-talkie crackle'),
  (10, 11, 'Kitchen', 'Mia grabs his spoon, tastes his cereal like a cook, and stares at the milk.', 'Zoom on the spoon, then on her thinking eyes', 'cereal pour, big crunch'),
  (12, 14, 'Kitchen', 'A clean bowl slides to him. The old milk is green and thick. Mum does not even look up.', 'Follow the sliding bowl, zoom on the milk', 'bowl slide, milk plop')]),
 ('Statue and lava', [
  (15, 15, 'Street corner', 'They hold hands. He tells his goat story with big arms. A van comes round the corner.', 'Arc round them until the van is behind him', 'tyres on the corner, engine'),
  (16, 19, 'Street corner', 'He freezes with one foot up. The van takes his hat. Mia ticks something in a unicorn notebook.', 'Fast zoom on his frozen face, then out with the van', 'van rush, hat pop, pencil'),
  (20, 21, 'Bruno\'s garden', 'A giant brown dog runs out of an open gate. He is busy with his lace.', 'Low camera in front of the big paws', 'heavy paws, plates shaking'),
  (22, 24, 'Bruno\'s garden', 'Mia lifts one finger. Bruno brakes, sits, gives one paw, then the other. He sees only a sweet dog.', 'Zoom on the finger, then out to the size joke', 'paw brake, sit thump, small whine')]),
 ('The hole in the fence', [
  (25, 25, 'School yard', 'School and nursery side by side. The hole in the fence has Mia\'s shape, with a pompom.', 'Travel along the fence, zoom into the hole', 'children play, wood tap'),
  (26, 27, 'School yard', 'Dario is as wide as a door. His shadow covers our boy.', 'Tilt slowly up from shoes to shoulders', 'heavy steps, stomach growl'),
  (28, 30, 'School yard', 'One marble. A huge split. Dario slides into the bin and the lid falls shut.', 'Roll along with the marble, then zoom out', 'marble roll, slide, bin clang'),
  (31, 32, 'School yard', 'The raincoat is gone. The tiny boy with the snail bag sighs and draws.', 'Slow zoom to the snail bag', 'pencil, sigh'),
  (33, 33, 'Under the bed', 'SUBSCRIBE JOKE. More and more tiny agents with yellow walkie-talkies squeeze under the bed. One has a trumpet.', 'Zoom out again and again as it fills up', 'crackles, bumps, one trumpet note')]),
 ('Sam has a theory', [
  (34, 37, 'School yard', 'Sam unrolls a list of little drawings down to the floor. Behind them a piano lands. He does not turn round.', 'Zoom on Sam, the piano falls in the back', 'paper roll, huge piano crash'),
  (38, 38, 'Sam\'s videos', 'Ladder and pigeon. Broken chair. Sneeze and golf ball. All in quick clips.', 'One clear zoom in each clip', 'paint splash, chair crack, sneeze, golf ball'),
  (39, 40, 'Bakery', 'A lady rubs his arm with a lottery ticket. The coach holds out a goal net. Dario smiles, very politely.', 'Travel along the queue to his proud face', 'shop bell, paper rub')]),
 ('Nothing can happen to me', [
  (41, 43, 'The big hill', 'He skates down with his eyes closed. Sam films. Far behind, a small raincoat runs.', 'Fly down the hill in front of him', 'wheels on road, wind in clothes'),
  (44, 46, 'Church wedding', 'He rolls through the wedding. The cake flies, four men hold it up. Mia lies between the flowers.', 'One long travel through both doors, then turn back', 'wheels on stone, gasp, cake wobble')]),
 ('The softest rock in the world', [
  (47, 49, 'Zoo', 'He leans back on a big yellow rock with an ice cream. The viewer sees the mane. LOOK PICTURE IS READY.', 'Start close on him, zoom out to the lion', 'gate squeak, happy sigh'),
  (50, 52, 'Zoo', 'The rock lifts him up and puts him down. Mia shakes her head: no motor.', 'The camera moves up and down with him', 'deep lion breath, low purr'),
  (53, 54, 'Zoo', 'One hand on the lion\'s head, one at his mouth. One yellow eye opens. It looks at the ice cream.', 'Slow zoom into the eye', 'fur scratch, soft humming'),
  (55, 57, 'Zoo', 'The zookeeper sees it all, puts the bucket on his own head and walks off. Selfie. Pat, pat.', 'Zoom on his face, then travel with the bucket', 'bucket clank, phone click, pat'),
  (58, 59, 'Zoo', 'The lion follows Mia like a puppy and shuts his own gate. She drops down on the ground.', 'Follow them, end low on her tired arm', 'big soft paws, gate click')]),
 ('You are just in the way', [
  (60, 61, 'Lake', 'He smiles and reaches for a swan. Then one quiet picture: feathers in the air.', 'Zoom in, then a dissolve', 'water, one angry hiss'),
  (62, 65, 'Kitchen, evening', 'Mia sleeps in her soup. Mum lifts her out. Plasters everywhere. He laughs and takes a photo.', 'Zoom from the soup to the plasters', 'soup splash, phone click'),
  (66, 67, 'Kitchen, evening', 'A letter with a drawing of the stage and the giant golden horseshoe. Mia looks at the thin rope.', 'Zoom into the drawing, stop at the rope', 'paper, rope creak'),
  (68, 74, 'Front door', 'She holds out her hand. He pulls his away. He shouts.', 'Slow zoom closer with each line', 'clothes, one foot stamp'),
  (75, 77, 'Front door', 'She takes off her hat. She is so small. Her hand opens and lets go.', 'Very slow zoom out, he gets far away', 'soft cloth, almost silence')]),
 ('The day without luck', [
  (78, 81, 'Summer fair', 'Four steps, then dog poo. Wasp, sign, three scoops of strawberry. A little girl cries.', 'Quick zoom on each hit', 'squelch, buzz, bonk, ice cream splat'),
  (82, 82, 'Summer fair', 'The painted pigeon stares at him. Then it takes its revenge.', 'Long slow zoom on the pigeon\'s eye', 'claws on metal, one splat')]),
 ('What the video shows', [
  (83, 87, 'Behind the stage', 'He is pink, wet, one ear is huge. Sam looks at his screen and does not laugh.', 'Zoom from the big ear to Sam\'s face', 'drip, keys'),
  (88, 91, 'Sam\'s videos', 'The same clips again, but bigger. Now we see a yellow raincoat in every one. The rock has a tail.', 'Same shot, zoom to the hidden corner each time', 'broom push, wood, feather, sneeze'),
  (92, 94, 'His memories', 'Laces, cereal, van, plasters, soup fly past. The last picture is only her hand in his.', 'Fly through the pictures, slow down at the hand', 'each old sound, very short'),
  (95, 97, 'Behind the stage', 'He looks at his empty hand. The mayor shouts. The curtain starts to move.', 'Zoom on the empty hand', 'microphone tap, crowd')]),
 ('Statue!', [
  (98, 99, 'Big stage', 'The whole town claps. He stands alone under the horseshoe. He looks up.', 'Go up from his face to the gold', 'clapping, creak'),
  (100, 101, 'High board', 'The rope has snapped. Mia holds the end round a pole, boots against the wood, body flat.', 'Follow the rope all the way to her', 'rope stretch, boots on wood'),
  (102, 105, 'Big stage', 'He jumps back. She lets go. The horseshoe goes through the floor.', 'Fall down together with the horseshoe', 'air rush, giant wood crash'),
  (106, 109, 'High board', 'Dust. Silence. Crack. The board hangs on one side. Sam\'s ladder is too far away.', 'Slow zoom to the crack', 'one crack, dust, ladder rattle'),
  (110, 113, 'Big stage', 'His idea. He shouts. She freezes with one foot in the air.', 'Quick zoom on his eyes, then on her', 'one creak, then nothing'),
  (114, 116, 'Big stage', 'He looks left and right, jumps the hole and pulls down the red curtain. Sam, the mayor, then a huge hand.', 'Run with him, end on the empty corner', 'run, rings ripping, cloth'),
  (117, 121, 'High board', 'She cries but does not move. He looks up at her. They trust each other.', 'Change between them, closer each time', 'small breath, wood creak'),
  (122, 123, 'Big stage', 'She jumps. The board breaks. A yellow raincoat flies over the town and lands in red.', 'Slow arc round her in the air, down with her', 'wood snap, coat in the wind, cloth stretch'),
  (124, 128, 'In the curtain', 'He finds the hat. Then he finds Mia. She checks his arms.', 'Zoom through the red cloth to her face', 'cloth, pompom squeak')]),
 ('The old photo', [
  (129, 131, 'Hospital room', 'Yellow cast. Warm evening light. She opens the unicorn notebook.', 'Slow zoom to the notebook', 'chair, page turn'),
  (132, 133, 'Old hospital (photo)', 'A boy of eight on a chair, his hand through the round window. A tiny baby holds his thumb.', 'Zoom into the photo until it comes alive', 'soft machine beep'),
  (134, 137, 'Hospital room', 'Mia tells it. He looks at her knees and understands.', 'Slow zoom on his face, then hers', 'almost silence, soft music'),
  (138, 141, 'Hospital room', 'The piano joke. He laughs and cries. His thumb goes into her hand, like in the photo.', 'End on the two hands', 'small laugh, sniff'),
  (142, 146, 'Hospital room', 'They make a deal. She looks very strict.', 'Zoom out softly', 'handshake')]),
 ('Lots of drawing', [
  (147, 148, 'Kitchen, then street', 'His turn: he tastes, checks, looks left and right. And walks into a lamp post.', 'Travel with him, straight into the post', 'crunch, metal bong'),
  (149, 151, 'School gate', 'Dario gives him half a sandwich and scratches his head. Both turn round slowly.', 'Turn slowly with their heads', 'sandwich paper, scratch'),
  (152, 155, 'School fence', 'The snail boy talks into a walkie-talkie. The whole nursery stands there in raincoats.', 'Zoom out, more and more tiny agents', 'crackle, many small boots'),
  (156, 158, 'His bedroom, night', 'Mia sleeps on the carpet. He covers her. The walkie-talkie under the bed speaks.', 'Slow glide down under the bed', 'blanket, crackle'),
  (159, 161, 'Garden, moonlight', 'He moves the curtain. Bruno sits outside in a tiny yellow hat and presses the button.', 'Through the window, long zoom to Bruno, end on the paw', 'curtain, crickets, click, one "woof"')])]
TITLES = ['What If Your Tiny LITTLE SISTER Was Secretly Your BODYGUARD?', 'He Thought He Was the LUCKIEST Boy Alive. Then He Saw the Video.', 'Your Little Sister Has Been HIDING Something']
fmt = lambda w: '%d:%02d' % divmod(round(w / WPM * 60), 60)
# ---- voice lines in order
n = [0]
def voice(p):
    out = []; pos = 0
    for m in re.finditer(r'"([^"]+)"', p):
        a = p[pos:m.start()].strip(); out += [('NARRATOR', a)] if a else []; out.append((SPK[n[0]], m.group(1))); n[0] += 1; pos = m.end()
    a = p[pos:].strip(); return untag(out + ([('NARRATOR', a)] if a else []))
TAG = re.compile(r"^(?:(?:says|asks|shouts|whispers) (?:Mia|Mum|Sam|the bin|the mayor)|(?:he|she|you) (?:says?|asks?|whispers))\b(?:, but |[^.]*\.\s*)", 0)
def untag(L):
    """People speak with their own voice, so "says Mia" is not read out."""
    r = []
    for s, x in L:
        if s == 'NARRATOR' and r:
            m = TAG.match(x)
            if m: x = ('But ' if m.group(0).endswith('but ') else '') + x[m.end():]
        if not x: continue
        if r and r[-1][0] == s: r[-1] = (s, re.sub(r',$', '.', r[-1][1]) + ' ' + x)
        else: r.append((s, x))
    return [(s, x[:-1] + '.' if x.endswith(',') else x) for s, x in r]
VO = [voice(p) for p in P]; assert n[0] == len(SPK), n
got = [i for _, S in C for a, b, *_ in S for i in range(a, b + 1)]; assert got == list(range(len(P))), 'a paragraph is missing or doubled'
W = [sum(len(x.split()) for _, x in v) for v in VO]; tot = sum(W); T = lambda i: sum(W[:i]); ns = sum(len(S) for _, S in C)
cnt = {}; [cnt.__setitem__(s, cnt.get(s, 0) + 1) for s in SPK]; NAMES = dict(HERO='The boy (14)', MIA='Mia (6)', SAM='Sam', DARIO='Dario (15)', MUM='Mum', MAYOR='The mayor', TINY_BOY='Snail boy', WALKIE='Voice in the walkie-talkie', BRUNO='Bruno the dog')
nice = dict(HERO='BOY', TINY_BOY='SNAIL BOY', WALKIE='WALKIE-TALKIE'); lab = lambda s: nice.get(s, s)
DESC = f"""You think you are the luckiest boy in the world. Flowerpots miss you. Wasps miss you. Even a piano missed you.
But luck has a name. She is six, she wears a yellow raincoat, and she lives under your bed.

Join the team under the bed: subscribe to Rio Clips.

CHAPTERS
""" + '\n'.join(f'{fmt(T(S[0][0]))} {t}' for t, S in C) + """

3D MODELS (CC Attribution, Sketchfab)
"Black-Maned Male Lion - Rigged & Animated" by Animal Animator
"Collection with 17 Animals" by Jungle Jim
(more names are added when more scenes are made)

#animation #story #funny"""
md = [f'# {TITLES[0]}', f'YouTube long video, 16:9. About {fmt(tot)} ({tot} spoken words, {ns} scenes, {len(C)} chapters). Made from `script.txt` by `make_video_script.py`. Times are a plan; the real voice sets the final times.', '## Titles'] + [f'{i+1}. {t}' for i, t in enumerate(TITLES)] + ['', '## Description', '```', DESC, '```', '## Voices', 'Narrator (Rio voice) reads everything that is not in quotes.', ''] + [f'- {NAMES[k]}: {v} line{"s" * (v > 1)}' for k, v in sorted(cnt.items(), key=lambda a: -a[1])]
H = []; k = 0
for ci, (t, S) in enumerate(C):
    md.append(f'\n## {fmt(T(S[0][0]))} Chapter {ci+1}: {t}'); H.append(f'<h2><span>{fmt(T(S[0][0]))}</span> {ci+1}. {html.escape(t)}</h2>')
    for a, b, pl, pic, cam, snd in S:
        k += 1; L = [x for i in range(a, b + 1) for x in VO[i]]; tm = f'{fmt(T(a))}–{fmt(T(b + 1))}'
        md += [f'\n### Scene {k} ({tm}) {pl}', f'- **Picture:** {pic}', f'- **Camera:** {cam}', f'- **Sounds:** {snd}', ''] + [f'> **{lab(s)}:** {x}  ' for s, x in L]
        H.append(f'<section><header><b>Scene {k}</b><i>{tm}</i><em>{html.escape(pl)}</em></header><dl><dt>Picture</dt><dd>{html.escape(pic)}</dd><dt>Camera</dt><dd>{html.escape(cam)}</dd><dt>Sounds</dt><dd>{html.escape(snd)}</dd></dl><div class=v>' + ''.join(f'<p class="{"n" if s == "NARRATOR" else "q"}"><b>{lab(s)}</b><span>{html.escape(x)}</span></p>' for s, x in L) + '</div></section>')
open('VIDEO_SCRIPT.md', 'w').write('\n'.join(md) + '\n')
css = '@page{size:A4;margin:14mm 13mm}*{box-sizing:border-box}body{font:11.5pt/1.45 "DejaVu Sans","Liberation Sans",sans-serif;color:#23201c;margin:0}h1{font-size:23pt;line-height:1.15;margin:0 0 6pt}img{width:100%;border-radius:6pt;margin:8pt 0}h2{font-size:15pt;margin:20pt 0 8pt;padding-bottom:4pt;border-bottom:2pt solid #f0b81e;break-after:avoid}h2 span{color:#a86d00}h3{font-size:12.5pt;margin:14pt 0 4pt;break-after:avoid}pre{break-inside:avoid}section{margin:0 0 13pt}header{display:flex;gap:9pt;align-items:baseline;break-after:avoid;margin-bottom:3pt}header i{font-style:normal;color:#a86d00}header em{font-style:normal;margin-left:auto;color:#6b645a}dl{display:grid;grid-template-columns:54pt 1fr;gap:1pt 8pt;margin:0 0 5pt;padding:6pt 9pt;background:#faf3e0;border-radius:4pt;font-size:10pt;break-inside:avoid;break-after:avoid}dt{color:#7d5a10}dd{margin:0}.v p{display:grid;grid-template-columns:86pt 1fr;gap:8pt;margin:3pt 0;break-inside:avoid}.v b{font-size:8pt;padding-top:3pt;color:#8b8478}.q b{color:#c2355c}.q span{font-weight:bold}pre{white-space:pre-wrap;font:10pt/1.45 inherit;font-family:inherit;background:#faf3e0;padding:9pt;border-radius:4pt;margin:0}ol,ul{margin:4pt 0;padding-left:18pt}'
vl = ''.join(f'<li>{NAMES[a]}: {b} line{"s" * (b > 1)}</li>' for a, b in sorted(cnt.items(), key=lambda a: -a[1]))
open('VIDEO_SCRIPT.html', 'w').write(f'<!doctype html><meta charset=utf-8><title>{TITLES[0]}</title><style>{css}</style><h1>{TITLES[0]}</h1><p>Rio Clips, YouTube long video (16:9). About {fmt(tot)}, {tot} words, {ns} scenes, {len(C)} chapters. Times are a plan; the real voice sets the final times.</p><img src="stills/lion_rock.png"><h3>Titles</h3><ol>' + ''.join(f'<li>{t}</li>' for t in TITLES) + f'</ol><h3>Voices</h3><p style="margin:0">The narrator (Rio voice) reads everything that is not a spoken line.</p><ul>{vl}</ul><h3>Description for YouTube</h3><pre>{html.escape(DESC)}</pre>' + ''.join(H))
pl = {s[2] for _, S in C for s in S}; print(fmt(tot), tot, ns, len(C), 'places', len(pl), sorted(pl), cnt); print(max(len(t) for t in TITLES)); print(DESC[330:900])
