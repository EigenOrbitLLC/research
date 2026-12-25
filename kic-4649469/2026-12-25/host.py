"""Host star: two main-sequence stars at one distance behind one dust column, light ratio from Gaia DR4 (16.51 and 17.58), fitted to the pair's total light."""
import numpy as np
L=[l.split() for l in open('data/mamajek.txt') if l[:2] and l.split() and l.split()[0][:1] in 'FGKM' and l.split()[0].endswith('V') and len(l.split())>25]
H=[l for l in open('data/mamajek.txt') if l.startswith('#SpT')][0].split(); ix={h:i for i,h in enumerate(H)}
def c(r,n):
    try: return float(r[ix[n]].rstrip(':'))
    except ValueError: return np.nan
T=np.array([[c(r,n) for n in('Msun','R_Rsun','Teff','M_G','Bp-Rp','G-Rp','M_J','M_Ks','H-K' if 'H-K' in ix else 'H-Ks')] for r in L]); T=T[np.isfinite(T[:,[0,1,2,3,4,5,6,7]]).all(1)]; T=T[(T[:,0]>.35)&(T[:,0]<1.6)]; T=T[T[:,0].argsort()]
f=lambda m,j:np.interp(m,T[:,0],T[:,j]); print('table',len(T),H[:4])
obs={'BP':(16.569,.03),'RP':(15.563,.02),'J':(14.767,.04),'K':(14.232,.07)}  # total light of the pair; Gaia BP and RP agree within .02 between releases
G1,G2=16.51,17.58
rng=np.random.default_rng(3); N=400000; m1=rng.uniform(.6,1.4,N); evo=rng.normal(0,.12,N) # scatter of luminosity at given mass (age, metals)
m2g=f(m1,3)+(G2-G1)+rng.normal(0,.08,N); order=np.argsort(T[:,3]); m2=np.interp(m2g,T[order,3],T[order,0]); ebv=np.clip(rng.normal(.115,.025,N),0,None); dm=rng.uniform(9.5,13,N)
kG,kB,kR,kJ,kK=2.50,3.05,1.85,.82,.35
tot=lambda a,b:-2.5*np.log10(10**(-.4*a)+10**(-.4*b)); chi=np.zeros(N)
MG1=f(m1,3)+evo; g1=MG1+dm+kG*ebv; chi+=((g1-G1)/.05)**2
for n,j,k in(('BP',None,kB),('RP',5,kR),('J',6,kJ),('K',7,kK)):
    M=lambda m,e:{'BP':f(m,3)-f(m,5)+f(m,4),'RP':f(m,3)-f(m,5),'J':f(m,6),'K':f(m,7)}[n]+e
    v=tot(M(m1,evo),M(m2,evo))+dm+k*ebv; chi+=((v-obs[n][0])/np.hypot(obs[n][1],.03))**2
d=10**(dm/5+1); chi_p=((1e3/d-(.539+.04))/.10)**2   # Gaia's distance for the main star, error widened because the pair disturbs it
for nm,x in(('colours only',chi),('colours + Gaia distance',chi+chi_p)):
    w=np.exp(-.5*(x-x.min())); i=rng.choice(N,20000,p=w/w.sum()); q=lambda v:'%.3g (%.3g to %.3g)'%tuple(np.percentile(v[i],[50,16,84])); R1=f(m1,1)*10**(-.2*evo)
    print(nm,'chi2',x.min().round(1),'| main star mass',q(m1),'radius',q(R1),'Teff',q(f(m1,2)),'| second mass',q(m2),'radius',q(f(m2,1)),'Teff',q(f(m2,2)),'| distance pc',q(d),'separation au',q(.2349*d))
np.savez('data/host.npz',m1=m1[i],r1=R1[i],t1=f(m1,2)[i],m2=m2[i],r2=f(m2,1)[i],t2=f(m2,2)[i],d=d[i])
