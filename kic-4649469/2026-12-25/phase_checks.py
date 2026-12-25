"""How safe is the missing wobble? Different trend lengths, halves of the data, single camera positions, a wobble hidden in the RAW data before any cleaning, and the noise from other periods."""
import numpy as np, phase
from phase import prep,fit,P,E
per=np.r_[np.linspace(3.9,4.45,90),np.linspace(4.70,5.4,90)]
def line(S,l):
    c,e=fit(S,P); R=np.array([fit(S,p)[0] for p in per]); sd=np.sqrt((R**2).mean(0)); print(f'{l:34s} beaming {c[0]*1e6:6.1f} +- {sd[0]*1e6:4.1f}   tides(cos2) {c[3]*1e6:6.1f} +- {sd[3]*1e6:4.1f}   reflection {c[1]*1e6:6.1f} +- {sd[1]*1e6:4.1f}   sin2 {c[2]*1e6:6.1f}'); return c,sd
for col in('FLUX','SAP_FLUX'):
    for L in(8,10,12,16,24): line(prep(col,L),f'{col} trend>{L} d')
S=prep('FLUX',12); line(S[:len(S)//2],'first half'); line(S[len(S)//2:],'second half')
# injection into the raw flux: 0.1 solar mass companion, amplitude 90 ppm sine, -50 ppm cos2; whole cleaning repeated, at the true phase and at 24 other phases
g0=phase.get; out=[]
for sh in np.linspace(0,1,25)[:-1]:
    def g(col,sh=sh): t,y,q=g0(col); w=2*np.pi*((t-E)/P+sh); return t,y*(1+90e-6*np.sin(w)-50e-6*np.cos(2*w)),q
    phase.get=g; S2=phase.prep('FLUX',12); phase.get=g0; E2=E-sh*P; w0=phase.E; phase.E=E2; a=phase.fit(S2,P)[0]; b=phase.fit(S,P)[0]; phase.E=w0; out.append((a-b)*1e6)
o=np.array(out); print('raw injection 90/-50: recovered',o[:,0].mean().round(1),'+-',o[:,0].std().round(1),'|',o[:,3].mean().round(1),'+-',o[:,3].std().round(1))
