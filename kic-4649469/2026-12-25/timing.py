"""Timing of single transits, change of period, a second dip at any phase, and depth by camera position."""
import numpy as np; from astropy.io import fits; from phase import get
P,E=4.5748943,172.42846665799232; W=2.92/24
t,y,q=get('FLUX'); d=(t-E+P/2)%P-P/2; f=np.full(len(y),np.nan); rows=[]
ex=np.linspace(-.5,.5,9)*29.42/1440
trap=lambda x,T=W,tau=.031:np.clip((T/2-abs(x[:,None]+ex))/tau,0,1).mean(1)
prof=None
for n in range(int((t[0]-E)/P)-1,int((t[-1]-E)/P)+2):
    c=E+n*P; k=abs(t-c)<.45
    if k.sum()<30 or len(set(q[k]))>1: continue
    x,z=t[k]-c,y[k]; i=abs(x)<W/2
    if i.sum()<4 or (x<-W/2).sum()<8 or (x>W/2).sum()<8: continue
    best=[]; g=np.arange(-.04,.0401,.001)
    for s in g:
        X=np.array([-trap(x-s),np.ones(len(x)),x,x*x]).T; co,*_=np.linalg.lstsq(X,z,rcond=None); r=z-X@co; best.append((r@r,co[0]/co[1]))
    b=np.array(best); j=b[:,0].argmin(); s2=b[j,0]/(len(z)-5)
    if 0<j<len(g)-1:
        a,c0,e=b[j-1:j+2,0]; cur=(a-2*c0+e)/1e-6; o=g[j]+.0005*(a-e)/(a-2*c0+e); rows.append((n,o*1440,np.sqrt(2*s2/cur)*1440,b[j,1]*100,int(q[k][0])))
R=np.array(rows); n,o,e,dep,qq=R.T; print('transits timed',len(n),'median error min',np.median(e).round(2))
for deg in(1,2):
    w=1/e; c,cov=np.polyfit(n-n.mean(),o,deg,w=w,cov='unscaled'); r=o-np.polyval(c,n-n.mean()); chi=(r**2/e**2).sum(); print('deg',deg,'chi2',chi.round(1),'dof',len(n)-deg-1,'coeffs',c,'+-',np.sqrt(np.diag(cov)))
print('scatter of timings, min',(1.4826*np.median(abs(r))).round(2),'period now',P+c[-2]/1440)
from math import pi
F=[]; 
for p in np.linspace(3,120,3000): X=np.array([np.sin(2*pi*n/p),np.cos(2*pi*n/p),np.ones(len(n))]).T/e[:,None]; co,*_=np.linalg.lstsq(X,r/e,rcond=None); F.append((((r/e)**2).sum()-((r/e-X@co)**2).sum(),np.hypot(*co[:2])))
F=np.array(F); j=F[:,0].argmax(); print('strongest timing wave: chi2 gain',F[j,0].round(1),'amplitude min',F[j,1].round(2))
S=((qq-1)%4+3)%4
for s in range(4):
    k=(qq%4)==s
    if k.any(): print('depth, camera position',s,'quarters',sorted(set(qq[k].astype(int))),dep[k].mean().round(3),'+-',(dep[k].std(ddof=1)/k.sum()**.5).round(3))
print('all depth',dep.mean().round(4),'+-',(dep.std(ddof=1)/len(dep)**.5).round(4))
# second dip at any phase: local box depth, same length, both columns
def second(col):
    t,y,q=get(col); out=[]
    for ph in np.arange(.06,.945,.01):
        v=[]
        for n in range(-10,320):
            c=E+(n+ph)*P; k=abs(t-c)<.35
            if k.sum()<20 or len(set(q[k]))>1: continue
            x,z=t[k]-c,y[k]; i=abs(x)<W/2*.85; 
            if i.sum()<3 or (~i).sum()<12: continue
            h=(abs(x)>W/2*1.15); dph=(t[k]-E+P/2)%P-P/2; h&=abs(dph)>W*.7; i&=abs(dph)>W*.7
            if i.sum()<3 or h.sum()<8: continue
            c2=np.polyfit(x[h],z[h],1); v.append(1-z[i].mean()/np.polyval(c2,x[i]).mean() if 0 else 1-(z[i]/np.polyval(c2,x[i])).mean())
        v=np.array(v)*1e6; out.append((ph,np.median(v),1.253*1.4826*np.median(abs(v-np.median(v)))/len(v)**.5,len(v)))
    return np.array(out)
for col in('FLUX','SAP_FLUX'):
    o=second(col); s=o[:,1]/o[:,2]; j=s.argmax(); h=np.argmin(abs(o[:,0]-.5)); print(col,'second dip at half phase',o[h,1].round(),'+-',o[h,2].round(),'ppm; deepest elsewhere at',o[j,0].round(2),o[j,1].round(),'+-',o[j,2].round(),'scatter over phases',o[:,1].std().round(1),'n',int(o[h,3]))
np.save('data/timing.npy',R)
