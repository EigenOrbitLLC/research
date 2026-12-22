import sys
import numpy as np,gzip,csv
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
(t,y,q),gid=load('004649469'); P,E,w=4.574893,None,3/24
for r in csv.DictReader(gzip.open(D+'/betka.gz','rt',encoding='utf-8')):
    if r['source_id']==gid: print('BETKA',r['signal_id'],r['period_days'],r['disposition'],r['failure_reason'])
yy=y.copy(); tt,ff,qq=flat(t,y,q,P,0,0)
b=B(tt,ff-1).power(np.linspace(4.5745,4.5753,161),[2/24,3/24,4/24],oversample=5); i=np.argmax(b.power); P,E,w=b.period[i],b.transit_time[i],b.duration[i]
print('independent fit P,E,w',P,E,w*24,'snr',b.depth_snr[i])
fb=B(tt,ff-1).power(1/np.linspace(1/15,1,40000),3/24,oversample=3); j=np.argmax(fb.power); print('blind 1-15 d peak',fb.period[j],'depth',fb.depth[j]*1e6)
for fld in('FLUX','PSF_FLAT_FLUX','SAP_FLUX'):
    (t,y,q),_=load('004649469',fld); a,f,qq=flat(t,y,q,P,E,w)
    r=ev(a,f,P,E,w); od=r[r[:,0]%2==1]; e=r[r[:,0]%2==0]; print(fld,'primary',s(r),'odd',s(od),'even',s(e),'half-phase',s(ev(a,f,P,E,w,.5)))
    if fld=='FLUX':
        if len(sys.argv)>2:
            with open(sys.argv[2],'w',newline='\n') as o:
                o.write('transit,quarter,mid_time_bkjd,depth_ppm\n')
                for m,d in r: o.write(f'{int(m)},{qq[np.argmin(abs(a-(m*P+E)))]},{m*P+E:.5f},{1e6*d:.1f}\n')
        sc=[(o,)+s(ev(a,f,P,E,w,o))[2:] for o in np.arange(.05,.96,.03)]; print('deepest other phase',max(sc,key=lambda v:v[1]/v[2]))
        n=(r[:,0]*P+E); print('per quarter',[(int(k),round(1e6*r[np.array([qq[np.argmin(abs(a-c))]==k for c in n]),1].mean())) for k in np.unique(qq) if any(qq[np.argmin(abs(a-c))]==k for c in n)])
        ph=((a-E+P/2)%P-P/2)*24; bins=np.arange(-4,4.01,.5); print('shape ppm',[(round(l+.25,2),round(1e6*(np.mean(f[(ph>=l)&(ph<l+.5)])-1))) for l in bins[:-1]])
