import pandas as pd,numpy as np,glob,json,sys
C='/home/user/Ricks-CC/analysis/camera_measure/'
def summ(n,d,shots=None):
  d=d.copy();cut=(d['diff']>18)|(d.inl<0.35);cut|=cut.shift(1,fill_value=False)
  if shots is None: shots=np.cumsum(((d['diff']>18)&(d.inl<0.5)).values)
  d['shot']=shots;d['spd']=np.hypot(d.tx,d.ty)+d.zoom.abs()*0.9;ok=~cut&(d.index>0)
  e=d[ok];S=[]
  for s,g in e.groupby('shot'):
    if len(g)<8:continue
    z=(np.prod(1+g.zoom/100)-1)*100;px=g.tx.sum();py=g.ty.sum()
    kind='zoom' if abs(z)*0.9>np.hypot(px,py)*0.5 else 'pan/travel'
    if abs(z)<5 and np.hypot(px,py)<8: kind='hold'
    S.append(dict(shot=s,len_s=len(g)/30,zoom_pct=z,pan=np.hypot(px,py),kind=kind,resid=g.resid.median()))
  S=pd.DataFrame(S)
  hp=(e.tx.values[1:-1]-0.5*(e.tx.values[:-2]+e.tx.values[2:]))
  return dict(video=n,shots=len(S),spd_med=e.spd.median(),spd_p90=e.spd.quantile(.9),moving_share=(e.spd>0.3).mean(),
    frozen_share=(e.flow_mag<0.05).mean(),flow_mag=e.flow_mag.median(),parallax_resid=e.resid.median(),parallax_p90=e.resid_p90.median(),
    jitter=np.median(np.abs(hp)),abs_zoom_shot_med=S.zoom_pct.abs().median(),abs_zoom_shot_p75=S.zoom_pct.abs().quantile(.75),
    pan_shot_med=S.pan.median(),hold_share=(S.kind=='hold').mean(),zoom_shot_share=(S.kind=='zoom').mean(),pan_shot_share=(S.kind=='pan/travel').mean(),
    rot_frames=(e.rot.abs()>0.05).mean()),S
if __name__=='__main__':
  R=[]
  for f in sorted(glob.glob(C+'*.csv')):
    n=f.split('/')[-1][:-4]
    if n.startswith('_'):continue
    d=pd.read_csv(f);ft='frame_timeline/'+n+'.csv'
    sh=None
    try: sh=pd.read_csv(ft).shot.values[:len(d)]; sh=np.pad(sh,(0,len(d)-len(sh)),'edge')
    except FileNotFoundError: pass
    r,S=summ(n,d,sh);R.append(r)
  R=pd.DataFrame(R).set_index('video');pd.set_option('display.width',250)
  ricks=R[~R.index.str.startswith('MILO')]
  print(R.round(3).T.to_string())
  print('\nRICKS median\n',ricks.median().round(3).to_string())
  R.round(3).to_csv(C+'_summary.csv')
