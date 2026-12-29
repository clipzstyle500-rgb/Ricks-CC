import sys; sys.path.insert(0,'/tmp/claude-0/s/543218172822/scratchpad/new7'); from grab import *
S='/tmp/claude-0/s/543218172822/scratchpad/new7/'
T=dict(gold=[(8.4,'laugh, glasses fly'),(28.2,'jab fork'),(47.2,'throw grill')],thief=[(0,'push ATM'),(22.3,'limp walk'),(37.3,'shock')],
 rust=[(0,'paint'),(6.6,'face on horn'),(10.9,'wash'),(29.9,'kick tyre')],wifi=[(0,'paint'),(8.9,'laugh, fall'),(20.6,'drag sofa'),(50.6,'sneak')],
 sheriff=[(2.6,'talk+point'),(17.6,'grin'),(31.5,'slam')],chopsticks=[(0,'chew'),(8,'smirk'),(15.5,'bow+talk'),(32.6,'cough')],
 bridge=[(0,'saw'),(5.2,'spin to camera'),(22,'toss ring'),(36.6,'stuff buns'),(48.9,'laugh')])
n=sys.argv[1]; rows=[(f'{n} {t}s {l}',frames(n,[int(t*30)+3*k for k in range(11)])) for t,l in T[n]]
sheet(rows,S+f'act_{n}.jpg',180)
