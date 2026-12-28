import json
W=json.load(open('/home/user/Ricks-CC/analysis/rio_clips/voice/wifi_road_dialogue_words.json')); END=66.4
# last word of the shot (n-th time it is said) | place | action | face | camera | sounds
P=[l.split('|') for l in '''road.#1|street, day|painter rolls the last letter of WIFI PASSWORD STRAWBERRY, knees bend, bucket swings|tongue out, busy|high, falls back to show the words|wet roller, bucket clank
slowly.#1|street from above|the giant words fill the whole road; he runs along the letters|proud|flies up along the letters|quick steps, paint drips
fast.|street|3 cars shoot past, his hat flies off, he grabs it|shock|low, pulls back|engines, wind flap
hard|rich man's drive|rich man points, body rocks, belly shakes|laughing|push in|his laugh
car.#1|race car|ice cream flies, lands on the white Porsche 911 GT3, he freezes|laugh to shock|follows the ice cream|splat
down!#1|race car|HE SPEAKS: wipes ice cream away, fist up|proud, talking|close, slow push|cloth squeak, chain clink
comes.|street|small blue car races in|driver bored|low travel with the car|engine
Wi-Fi?!|in the car|DRIVER SPEAKS: head pops out of the window|round eyes, talking|snap close|brakes, window
bus.#1|street|blue car creeps, yellow bus rolls in behind it|people smile|side travel|bus brakes, hiss
bus.#2|bus|second bus stops; all faces and phones on the glass|curious|pull back|glass squeak, phone pings
car.#2|street from above|queue of cars; white Porsche stuck at the end|angry|high, slow turn|horns
horn.|rich man's drive|he bolts a giant golden horn on the car, blows it, his own hair flies|evil smile|push in|huge horn
car.#3|rich man's drive|new jet car slides in, stops at the same queue|flat|quick pull out|jet, brakes
door.|rich man's drive|monster truck drops down, ground shakes, he climbs a ladder|proud|low, looks up|heavy thud, springs
down!#2|monster truck|HE SPEAKS: stands on the roof, arms wide|shouting|from below, circles him|engine roar
lettuce,|roadside|painter sits on a box with a basket of lettuce|calm|slow push|birds, leaf crunch
watch.|roadside|close on his watch (hands only, no numbers), he nods|small smile|close|ticking
it.#2|monster truck, morning|foot stamps the pedal, wheels spin, smoke|angry grin|low at the wheel|tyres scream
Faster!|monster truck|races at us, cheeks pushed back by the wind|teeth|travels in front of the truck|engine climbs
password,|cab|one eye slides down to the road, head follows|side eye|close on the eye|small ding
end.|street|he brakes, leans out, reads with his finger: STRAW... BERRY|curious|over his shoulder, down|brakes, springs
wheels,|giant wheel|wheel stops; something small moves in its shadow|-|down the wheel to the ground|creak
road.#2|road|tiny old turtle walks between the giant wheels|turtle: calm|ground level|tiny steps
slowly.#2|road|turtle stops, looks at him, walks on; he bites his lip|big eyes|two-shot, very slow push|one tiny step
slow.|other street|flashback: a plain red round road sign spins as cars race past|sign has no words|side travel|cars, sign spin
Wi-Fi.|street|the whole queue creeps, everyone reads and smiles|happy|high, slow glide|soft engines
worked.|phones|phones up in the air: one sad grey Wi-Fi sign on each|confused|across the phones|sad beep
turtle.|painter's room|only a table, a candle and lettuce; he lifts a cloth: a turtle in a tiny bed, he pats it|calm, then warm smile|slow turn, ends close|clock, cloth, soft pat
himself.|street, summer|monster truck stops alone, he sits on the step and waits|patient|pull out|engine off, birds
turtles.|street, summer|HE SPEAKS: hand on his heart, turtle passes his shoe|soft, wet eyes|slow push|sniff
going?|rich man's garden|turtle goes under the fence|-|follows at ground level|grass
strawberries.|rich man's garden|turtle bites his best strawberry; he sees it, hat drops|turtle happy / shock|low, then up to his face|big juicy bite, gasp'''.split('\n')]
seen={}; T=[]; i0=0
for r in P:
    k,_,n=r[0].partition('#'); n=int(n or 1); low=k.lower(); nn=lambda s:s.lower().replace('-','')
    c=0
    for i,w in enumerate(W):
        if nn(w['w']).strip('.,!?')==nn(k).strip('.,!?') and i>=i0:
            if k[-1] in '.,!?' and w['w'][-1:]!=k[-1] and not ((k[-1]=='!' and k!='Faster!') or k=='password,' or k=='lettuce,'): continue
            break
    else: raise SystemExit('missing '+r[0])
    T.append(i); i0=i+1
b=[0.]+[(W[i]['e']+W[i+1]['s'])/2 for i in T[:-1]]+[END]; assert T[-1]==len(W)-1
o=['# Shot plan: Why He Painted a Wi-Fi Password on the Road','Voice: `rio_clips/voice/wifi_road_dialogue.mp3` (66.4 s). 30 fps. Every cut sits between two words.','','| # | Time | s | Words | Place | Action | Face | Camera | Sounds |','|---|---|---|---|---|---|---|---|---|']; a=0
for j,(r,i) in enumerate(zip(P,T)):
    o.append('| %d | %.2f-%.2f | %.1f | %s | %s |'%(j+1,b[j],b[j+1],b[j+1]-b[j],' '.join(w['w'] for w in W[a:i+1]),' | '.join(r[1:]))); a=i+1
d=[b[j+1]-b[j] for j in range(len(P))]; o+=['','**Rules:** the only words on screen are WIFI PASSWORD STRAWBERRY on the road, no numbers; the race car is the white Porsche 911 GT3 RS; travels eased and slow; whole bodies in frame; faces white; one real sound for every action; mouths move only for the person who speaks (rich man, driver), the narrator is never on screen.','**First test:** shots 1-6 (0 to %.1f s).'%b[6]]
open('SHOTS.md','w').write('\n'.join(o)+'\n'); s=sorted(d); print(len(d),'shots, mean %.2f median %.2f min %.2f max %.2f'%(sum(d)/len(d),s[len(s)//2],s[0],s[-1])); print('\n'.join(x[:120] for x in o[5:5+len(P)]))
