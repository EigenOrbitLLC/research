"""Independent telescope: does the dip show in ZTF (Palomar, 2018 on), a 1.2 m telescope that is not Kepler? Barycentric times, one median per light-curve id, box depth at the Kepler ephemeris."""
import pandas as pd,numpy as np
P,T0,sP,sT=4.5748943,2455279.92187,1.6e-6,1.9e-4; d=pd.read_csv('data/ztf.csv'); print(d.groupby('filtercode').size().to_dict(),'years',round((d.hjd.min()-2451545)/365.25+2000,1),round((d.hjd.max()-2451545)/365.25+2000,1),'clean',int((d.catflags==0).sum()))
print('timing error in',2026,'min',round(((2461400-T0)/P*sP)*1440,1))
def norm(g):
    g=g[(g.catflags==0)&(g.chi<4)&(abs(g.sharp)<.25)].copy(); o=[]
    for _,h in g.groupby('oid'):
        if len(h)<15: continue
        m=h.mag-h.mag.median(); s=1.4826*np.median(abs(m)); k=abs(m)<4*s; h=h[k]; m=m[k]-m[k].median(); b=h.assign(m=m,s=max(s,.004)); o.append(b)
    return pd.concat(o) if o else None
tot=[]
for f in('zg','zr','zi'):
    g=norm(d[d.filtercode==f]); 
    if g is None: print(f,'too few'); continue
    ph=lambda e:((g.hjd-T0-e*P+P/2)%P-P/2).values*24
    def depth(e,w=2.6): x=ph(e); i=abs(x)<w/2; o=abs(x)>2.0; W=1/g.s.values**2; f_=10**(-.4*g.m.values); a=(f_[i]*W[i]).sum()/W[i].sum(); b=(f_[o]*W[o]).sum()/W[o].sum(); return b-a,1/W[i].sum()**.5,i.sum()
    D,e,n=depth(0); C=np.array([depth(s)[0] for s in np.linspace(.05,.95,46)]); print(f,'points',len(g),'scatter mag',round(g.s.median(),4),'in dip',n,'depth %',round(D*100,2),'+-',round(e*100,2),'| other phases: scatter %',round(C.std()*100,2),'as deep',int((C>=D).sum()),'/',len(C)); tot.append((D,max(e,C.std())))
t=np.array(tot); w=1/t[:,1]**2; print('all filters depth %',round((t[:,0]*w).sum()/w.sum()*100,2),'+-',round(1/w.sum()**.5*100,2))
