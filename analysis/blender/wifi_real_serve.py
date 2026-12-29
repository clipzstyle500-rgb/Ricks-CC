import sys,os,time,traceback
sys.argv=['x','--scale','33']; sys.path.insert(0,'/home/user/Ricks-CC/analysis/blender'); D=os.path.dirname(os.path.abspath(__file__)); os.environ['GTFR']=D
import wifi_anim as Z, wifi_real as Q
t=time.time()
Q.install(Z.W,Z.TW,Z); sc=Z.build(); Q.finish(sc); print('built',time.time()-t,flush=True); open(D+'/ready','w').write('1')
while True:
    if not os.path.exists(D+'/job.txt'): time.sleep(.3); continue
    time.sleep(.1); q=open(D+'/job.txt').read().strip(); os.remove(D+'/job.txt')
    try:
        if os.path.exists(D+'/patch.py'): exec(compile(open(D+'/patch.py').read(),'patch','exec'),dict(Z.__dict__,sc=sc,Q=Q))
        for v in q.split(','):
            v,_,k=v.partition('@'); k=float(k or 33)/100; sc.render.resolution_x,sc.render.resolution_y=round(1080*k),round(1920*k); Z.apply(sc,v[0],int(v[1:])); sc.render.filepath=D+'/'+v+'.png'; t=time.time(); Z.bpy.ops.render.render(write_still=True); print(v,time.time()-t,flush=True)
        open(D+'/done','w').write('ok')
    except Exception: open(D+'/done','w').write(traceback.format_exc()[-1500:])
