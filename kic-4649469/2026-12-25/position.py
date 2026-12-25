"""Where does the dip come from? Difference images of KIC 4649476's pixels at the transits of KIC 4649469, fitted with Kepler's published PRFs.
Every quarter is first aligned on the unsaturated pixels of the whole scene (Gaia DR3 stars), then the dip is fitted. Noise from the same differences at empty phases."""
import glob,sys,csv,warnings; warnings.filterwarnings('ignore')
import numpy as np; from astropy.io import fits; from astropy.wcs import WCS
from scipy.interpolate import RectBivariateSpline as RB; from scipy.optimize import least_squares
from concurrent.futures import ProcessPoolExecutor as Pool
P,E,w=4.5748943,172.42846665799232,2.92/24
A,B=(290.1474917,39.7891877),(290.1475608,39.7892275); O=B; cos=np.cos(np.radians(O[1]))
rows=list(csv.DictReader(open('data/esa3.txt'))) 
G=[(float(r['ra']),float(r['dec']),float(r['phot_g_mean_mag'])) for r in rows if float(r['phot_g_mean_mag'] or 99)<20]
G=[(a,b,16.15 if abs(a-O[0])*3600<1.5 and abs(b-O[1])*3600<1.5 else g) for a,b,g in G]
def prf(mod,out,row,col):
    h=fits.open(f'data/prf/kplr{mod:02d}.{out}_2011265_prf.fits'); S=0;W=0
    for k in range(1,6):
        d=h[k]; wt=1/max(np.hypot(d.header['CRVAL2P']-row,d.header['CRVAL1P']-col),1e-6); S=S+wt*d.data.astype(float); W+=wt
    n,m=S.shape; s=S/W; d=h[1].header; step=d['CDELT1P']; s=s/s.sum()/step**2
    return RB((np.arange(n)-(n-1)/2)*step,(np.arange(m)-(m-1)/2)*step,s,kx=3,ky=3),(n-1)/2*step
def one(fn):
    with fits.open(fn,memmap=False) as f:
        h0,h=f[0].header,f[1].header; d=f[1].data; ok=(d['QUALITY']==0)&np.isfinite(d['TIME']); t=d['TIME'][ok]; F=np.asarray(d['FLUX'][ok],float); wc=WCS(h,keysel=['pixel'],naxis=2) if 0 else None
        ext=h; r0,c0=h['2CRV5P'],h['1CRV5P']; q,s=h0['QUARTER'],h0['SEASON']
        H=fits.Header(); 
        for a,b in(('CRPIX1','1CRPX5'),('CRPIX2','2CRPX5'),('CRVAL1','1CRVL5'),('CRVAL2','2CRVL5'),('CDELT1','1CDLT5'),('CDELT2','2CDLT5'),('PC1_1','11PC5'),('PC1_2','12PC5'),('PC2_1','21PC5'),('PC2_2','22PC5')): H[a]=h[b]
        H['CTYPE1'],H['CTYPE2']='RA---TAN','DEC--TAN'; wc=WCS(H)
    good=np.isfinite(F).mean(0)>.99; Y,X=np.indices(good.shape); med=np.nanmedian(F,0)
    x,y=wc.all_world2pix([g[0] for g in G],[g[1] for g in G],0); mag=np.array([g[2] for g in G])
    J=np.array([[0,0],[1,0],[0,1]])/3600; jx,jy=wc.all_world2pix(O[0]+J[:,0]/cos,O[1]+J[:,1],0); M=np.array([[jx[1]-jx[0],jx[2]-jx[0]],[jy[1]-jy[0],jy[2]-jy[0]]]) # arcsec E,N -> px
    x0,y0=jx[0],jy[0]
    sp,half=prf(h0['MODULE'],h0['OUTPUT'],r0+y0,c0+x0); 
    def im(xc,yc):
        dy,dx=(Y-yc),(X-xc); v=sp.ev(dy,dx); v[(abs(dy)>half)|(abs(dx)>half)]=0; return v
    cad=29.4/1440
    def diff(off):
        r=[]
        for n in range(int((t[0]-E)/P)-1,int((t[-1]-E)/P)+2):
            c=E+(n+off)*P; k=abs(t-c)<w/2-cad*.7; b=(t<c-w*.62)&(t>c-w*2.2); a=(t>c+w*.62)&(t<c+w*2.2)
            if k.sum()>1 and b.sum()>3 and a.sum()>3: r.append((F[b].mean(0)+F[a].mean(0))/2-F[k].mean(0))
        return np.array(r)
    D=diff(0)
    if not len(D): return None
    empt=[diff(o) for o in np.arange(.06,.95,.04)]; Z=np.concatenate(empt)[:,good]; em=np.array([e.mean(0)[good] for e in empt if len(e)==len(D) or len(e)>.6*len(D)])
    # alignment: scene of all stars on unsaturated pixels, common shift
    sat=med>1.2e5/ (1625.35/1000) if 0 else med>.55*np.nanmax(med); near=np.zeros_like(sat); 
    for dy in(-1,0,1): near|=np.roll(sat,dy,0)
    col=np.nonzero(sat.any(0))[0]; satcol=np.isin(X,col); br=int(np.argmin(mag)); 
    use=good&~satcol&(np.hypot(X-x[br],Y-y[br])>1.6)
    def scene(p):
        T=[im(a+p[0],b+p[1]) for a,b,m in zip(x,y,mag) if m<19 and -3<a<good.shape[1]+2 and -3<b<good.shape[0]+2]; Q=np.array([v[use] for v in T]+[np.ones(use.sum())]).T
        wgt=1/np.sqrt(np.maximum(med[use],20)+(.03*np.maximum(med[use],0))**2); c,*_=np.linalg.lstsq(Q*wgt[:,None],med[use]*wgt,rcond=None); return (Q@c-med[use])*wgt,c
    L=min((least_squares(lambda p:scene(p)[0],s0,bounds=(-1,1),diff_step=.02) for s0 in([0,0],[.2,-.2],[-.2,.2])),key=lambda r:r.cost); sh=L.x
    star=[i for i,(a,b,m) in enumerate(zip(*(lambda k:(x[k],y[k],mag[k]))([i for i,(a,b,m) in enumerate(zip(x,y,mag)) if m<19 and -3<a<good.shape[1]+2 and -3<b<good.shape[0]+2]))) if m==16.15]; flux=scene(sh)[1][star[0]] if star else np.nan
    # dip fit, pixels within 3.2 px of the star and off the saturated columns
    near=good&(np.hypot(X-x0,Y-y0)<3.2)&~satcol; ii=near[good]; v=D.mean(0)[near]; C=np.cov(Z[:,ii].T)/len(D); C=C+np.eye(len(C))*np.trace(C)/len(C)*.02; Ci=np.linalg.inv(C)
    grid=np.arange(-3,3.01,.1); out={}
    for name,s_ in(('aligned',sh),('wcs',(0,0))):
        K=np.empty((len(grid),len(grid))); amp=K.copy()
        for i,e in enumerate(grid):
            for j,n in enumerate(grid):
                dx,dy=M@[e,n]; m=im(x0+dx+s_[0],y0+dy+s_[1])[near]; T=np.array([m,np.ones(len(m))]).T; N=T.T@Ci@T; c=np.linalg.solve(N,T.T@Ci@v); r=v-T@c; K[i,j]=r@Ci@r; amp[i,j]=c[0]
        out[name]=(K,amp)
    return q,s,len(D),near.sum(),near.sum()==(np.hypot(X-x0,Y-y0)<3.2).sum(),[x0,y0],list(good.shape),sh@np.linalg.inv(M).T if 0 else np.linalg.solve(M,sh),flux,out
if __name__=='__main__':
    fs=sorted(glob.glob('data/tpf/*.gz'))
    with Pool(9) as p: R=[r for r in p.map(one,fs) if r]
    import pickle; pickle.dump(R,open('data/pos.pkl','wb')); g=np.arange(-3,3.01,.1)
    for r in R:
        o=[]
        for k in('aligned','wcs'):
            K,a=r[-1][k]; i,j=np.unravel_index(K.argmin(),K.shape); o.append(f"{k} E{g[i]:+.1f} N{g[j]:+.1f} chi2 {K.min():.0f} at B +{K[30,30]-K.min():.1f} drop {a[i,j]:.1f}")
        print('Q',r[0],'S',r[1],'n',r[2],'px',r[3],'at',np.round(r[5],1),r[6],'align shift E,N"',np.round(r[7],2),'flux',round(r[8]),'|',' | '.join(o))
