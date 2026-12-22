import sys
import numpy as np,glob,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits
D,which=sys.argv[1:3]
C={'464':dict(k='004649476',P=4.574892793862599,E=172.42846665799232,w=2.98/24,stars=[(290.1474917,39.7891877),(290.1475608,39.7892275)],names=['pair A','pair B'],joint=[0]),
 '643':dict(k='006432379',P=35.185460107587296,E=469.4681553715943,w=.25,stars=[(288.1741684,41.8624632),(288.1721485,41.8636397),(288.1719985,41.8638293),(288.1670675,41.8648247),(288.1725902,41.8659192)],names=['6432385','6432379','G16.9','G15.2','G17.4'],joint=[0,1,3])}[which]
P,E,w=C['P'],C['E'],C['w']
def wcs(h,ra,dec):
    r0,d0=np.radians([h['1CRVL5'],h['2CRVL5']]);r,d=np.radians([ra,dec]);c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(r-r0)
    xi=np.degrees(np.cos(d)*np.sin(r-r0)/c);et=np.degrees((np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(r-r0))/c)
    M=np.array([[h['11PC5']*h['1CDLT5'],h['12PC5']*h['1CDLT5']],[h['21PC5']*h['2CDLT5'],h['22PC5']*h['2CDLT5']]]);p=np.linalg.solve(M,[xi,et]);return p[0]+h['1CRPX5']-1,p[1]+h['2CRPX5']-1,M
g=lambda X,Y,x,y,s:np.exp(-((X-x)**2+(Y-y)**2)/2/s**2)/(2*np.pi*s*s)
allamp={};ref={};offs=np.arange(.04,.97,.02)
for fn in sorted(glob.glob(f'{D}/kplr{C["k"]}*')):
    with fits.open(fn,memmap=False) as f:
        h=f[1].header;q=f[0].header['QUARTER'];d=f[1].data;m=(d['QUALITY']==0)&np.isfinite(d['TIME']);t=d['TIME'][m];F=np.asarray(d['FLUX'][m],float)
    ok=np.isfinite(F).mean(0)>.99;Y,X=np.indices(ok.shape);pos=[wcs(h,*s) for s in C['stars']]
    x0,y0,M=pos[0]
    if not(-.5<x0<ok.shape[1]-.5 and -.5<y0<ok.shape[0]-.5): print('Q',q,'target off mask',round(x0,1),round(y0,1),ok.shape);continue
    j=C['joint'];A=np.array([g(X[ok],Y[ok],pos[i][0],pos[i][1],.75) for i in j]+[np.ones(ok.sum())]).T;Ai=np.linalg.pinv(A)
    def evs(o):
        r=[]
        for n in range(int((t[0]-E)/P)-1,int((t[-1]-E)/P)+2):
            c=E+(n+o)*P;i=abs(t-c)<w*.4;b=(t<c-w*.7)&(t>c-w*2.6);a=(t>c+w*.7)&(t<c+w*2.6)
            if i.sum()>1 and b.sum()>2 and a.sum()>2:r.append(((F[b].mean(0)+F[a].mean(0))/2-F[i].mean(0))[ok])
        return r
    e=evs(0)
    for v in e: allamp.setdefault(q,[]).append(Ai@v)
    for o in offs: ref.setdefault(round(o,2),[]).extend([(Ai@v)[0] for v in evs(o)])
    if e and which=='464':
        near=((X[ok]-x0)**2+(Y[ok]-y0)**2)<2.3**2;zf=np.mean(e,0);ctl=np.mean(evs(.5),0) if evs(.5) else zf*0;z=zf[near];XX,YY=X[ok][near],Y[ok][near];print('near px',near.sum(),'half-phase/transit rms',round(float(np.std(ctl[near])/np.std(z)),2),end=' ');best=None
        for sx in np.arange(-1.5,1.51,.05):
            for sy in np.arange(-1.5,1.51,.05):
                for s in(.45,.6,.75):
                    B=np.array([g(XX,YY,x0+sx,y0+sy,s),np.ones(len(XX))]).T;co=np.linalg.pinv(B)@z
                    if co[0]<=0: continue
                    r=((z-B@co)**2).sum()
                    if best is None or r<best[0]:best=(r,sx,sy,s,co[0])
        sk=M@np.array(best[1:3])*3600;print('Q',q,'n',len(e),'dip offset E,N arcsec',np.round(sk,2),'width',best[3],'amp',round(best[4],1),'explained',round(1-best[0]/((z-z.mean())**2).sum(),2),flush=True)
        allamp.setdefault('pos',[]).append(sk)
if 'pos' in allamp:
    p=np.array(allamp.pop('pos'));print('median offset',np.median(p,0),'robust err',1.253*np.std(p,0,ddof=1)/len(p)**.5,'n',len(p))
for q in allamp: print('Q',q,'n',len(allamp[q]),'joint amp e/s',np.round(np.mean(allamp[q],0),1)[:-1])
a=np.array(sum(allamp.values(),[]));ts=lambda v:np.mean(v)/(np.std(v,ddof=1)/len(v)**.5)
for i,k in enumerate(C['joint']):print(C['names'][k],'mean',a[:,i].mean().round(2),'+-',(a[:,i].std(ddof=1)/len(a)**.5).round(2),'t',ts(a[:,i]).round(2),'positive',int((a[:,i]>0).sum()),'/',len(a))
r=np.array([ts(np.array(v)) for v in ref.values()]);print('target t vs shifted phases: as high',int((r>=ts(a[:,0])).sum()),'/',len(r),'max',r.max().round(2),'std',r.std().round(2))
