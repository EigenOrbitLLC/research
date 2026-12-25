"""Mass limit from the light curve: a companion of stellar mass must make the star brighten and fade once (Doppler beaming) and twice (tidal shape) per orbit.
Linear fit per quarter: sines and cosines at P and P/2 plus a slow trend (cosines longer than 12 days); transits masked. The noise is read from the same fit at
neighbouring periods, and a known signal is injected and recovered."""
import numpy as np; from astropy.io import fits
P,E=4.5748943,172.42846665799232+0.0002
d=fits.open('data/004649469.fits')[1].data
def get(col): m=(d['SAP_QUALITY']==0)&np.isfinite(d['TIME'])&np.isfinite(d[col])&(d[col]>0); return np.asarray(d['TIME'][m],float),np.asarray(d[col][m],float),np.asarray(d['QUARTER'][m],int)
def prep(col,Lmin=12.):
    t,y,q=get(col); ph=(t-E+P/2)%P-P/2; k=abs(ph)>2.2/24; t,y,q=t[k],y[k],q[k]; S=[]
    for a in np.unique(q):
        i=np.flatnonzero(q==a); br=np.r_[0,np.flatnonzero(np.diff(t[i])>1.5)+1,len(i)]
        for u,v in zip(br[:-1],br[1:]):
            j=i[u:v]; 
            if len(j)<300: continue
            T=t[j]; L=T[-1]-T[0]; f=y[j]/np.median(y[j])-1; n=int(2*L/Lmin); x=(T-T[0])/L; B=np.cos(np.pi*np.outer(x,np.arange(n+1)))
            for _ in range(4):
                c=np.linalg.lstsq(B,f,rcond=None)[0]; r=f-B@c; s=1.4826*np.median(abs(r-np.median(r))); g=abs(r)<4*s; T,f,B=T[g],f[g],B[g]
            Q,_=np.linalg.qr(B); S.append((T,f-Q@(Q.T@f),Q,s))
    return S
def fit(S,p,add=None):
    N=np.zeros((4,4)); V=np.zeros(4)
    for T,f,Q,s in S:
        w=2*np.pi*(T-E)/p; X=np.array([np.sin(w),np.cos(w),np.sin(2*w),np.cos(2*w)]).T
        if add is not None: h=X@add; f=f+h-Q@(Q.T@h)
        X=X-Q@(Q.T@X); N+=X.T@X/s**2; V+=X.T@f/s**2
    return np.linalg.solve(N,V),np.sqrt(np.diag(np.linalg.inv(N)))
if __name__=='__main__':
    for col in('FLUX','PSF_FLAT_FLUX','SAP_FLUX'):
        S=prep(col); c,e=fit(S,P); per=np.r_[np.linspace(4.05,4.50,60),np.linspace(4.65,5.15,60)]; R=np.array([fit(S,p)[0] for p in per]); sd=np.sqrt((R**2).mean(0))
        print(col,'points',sum(len(s[0]) for s in S),'noise/pt ppm',round(1e6*np.median([s[3] for s in S])),'\n  sinP(beaming) cosP(reflection) sin2 cos2(tides) ppm:',np.round(c*1e6,1),'\n  formal',np.round(e*1e6,1),'real scatter at other periods',np.round(sd*1e6,1),'\n  sigma',np.round(c/sd,2))
        inj=np.array([100,0,0,-50])*1e-6; print('  injected 100/-50 recovered',np.round((fit(S,P,inj)[0]-c)*1e6,1))
