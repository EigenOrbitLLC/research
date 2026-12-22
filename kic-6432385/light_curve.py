"""KIC 6432385: test a possible 35.185-day dip. Usage: light_curve.py DATA_DIR [windows.csv]
Needs 006432385.fits and 006432379.fits (Kepler Bonus light curves)."""
import sys
import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares as B
D=sys.argv[1]
def load(k,field='FLUX'):
    with fits.open(f'{D}/{k}.fits',memmap=False) as f:
        h=f[0].header; d=f[1].data
        if field=='FLUX': print(k,{a:h.get(a) for a in('GAIAID','RA_OBJ','DEC_OBJ','GMAG','TPFORG')})
        m=(d['SAP_QUALITY']==0)&np.isfinite(d['TIME'])&np.isfinite(d[field])&(d[field]>0)
        return [np.asarray(d[c][m],float) for c in('TIME',field)]+[np.asarray(d['QUARTER'][m],int)],str(h.get('GAIAID')).split()[-1]
def flat(t,y,q,P,E,w,win=97):
    # median detrend with in-transit points masked, per segment
    out=np.full(len(y),np.nan); ph=np.abs((t-E+P/2)%P-P/2)<w*.75
    br=np.r_[0,np.flatnonzero((np.diff(t)>.3)|(np.diff(q)!=0))+1,len(t)]
    for a,b in zip(br[:-1],br[1:]):
        if b-a<30: continue
        z=y[a:b].copy(); g=~ph[a:b]
        if g.sum()<20: continue
        z=np.interp(t[a:b],t[a:b][g],z[g])
        pad=win//2; zz=np.pad(z,pad,mode='reflect') if b-a>pad else np.pad(z,pad,mode='edge')
        out[a:b]=y[a:b]/np.median(np.lib.stride_tricks.sliding_window_view(zz,win),axis=1)
    g=np.isfinite(out); return t[g],out[g],q[g]
def ev(t,y,P,E,w,off=0):
    r=[]
    for n in range(int((t[0]-E)/P)-1,int((t[-1]-E)/P)+2):
        c=E+(n+off)*P; i=np.abs(t-c)<w*.4; o=(np.abs(t-c)>w*.8)&(np.abs(t-c)<w*3)
        if i.sum()>=2 and (o&(t<c)).sum()>=3 and (o&(t>c)).sum()>=3: r.append((n,np.mean(y[o])-np.mean(y[i])))
    return np.array(r)
s=lambda r:(len(r),int((r[:,1]>0).sum()),round(1e6*r[:,1].mean()),round(1e6*r[:,1].std(ddof=1)/len(r)**.5))

P,E,w=35.185460107587296,469.4681553715943,.25
for fld in('FLUX','PSF_FLAT_FLUX','SAP_FLUX'):
    (t,y,q),gid=load('006432385',fld); a,f,qq=flat(t,y,q,P,E,w,145); r=ev(a,f,P,E,w); Q=np.array([qq[np.argmin(abs(a-(n*P+E)))] for n in r[:,0]])
    print(fld,'all',s(r),'Q<=8',s(r[Q<=8]),'Q>=9',s(r[Q>=9]))
    if fld=='FLUX':
        if len(sys.argv)>2:
            with open(sys.argv[2],'w',newline='\n') as o:
                o.write('event,quarter,mid_time_bkjd,depth_ppm\n')
                for (n,d),k in zip(r,Q): o.write(f'{int(n)},{k},{E+n*P:.4f},{1e6*d:.1f}\n')
        sh=np.array([(lambda z:z[:,1].mean()/(z[:,1].std(ddof=1)/len(z)**.5))(ev(a,f,P,E,w,o)) for o in np.arange(.02,.99,.01)]); m=r[:,1].mean()/(r[:,1].std(ddof=1)/len(r)**.5)
        print('ephemeris t-score',round(m,2),'shifted phases as high',int((sh>=m).sum()),'of',len(sh))
        bb=B(a,f-1).power(np.exp(np.linspace(np.log(16),np.log(45),8000)),[4/24,6/24],oversample=3); k=np.argsort(bb.depth_snr)[::-1]; print('best blind period',bb.period[k[0]],bb.depth_snr[k[0]],'at 35.185:',bb.depth_snr[np.argmin(abs(bb.period-P))],'rank frac',np.mean(bb.depth_snr>=bb.depth_snr[np.argmin(abs(bb.period-P))]))
(t,y,q),_=load('006432379'); a,f,qq=flat(t,y,q,P,E,w,145); print('neighbour 6432379 at same times',s(ev(a,f,P,E,w)))
