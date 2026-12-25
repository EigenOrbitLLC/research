"""Control: hide a dip of 57 e/s at a known spot in the empty phases of the same pixels and measure it with the same code. Would an offset of 0.77 arcsec have been seen?"""
import glob,numpy as np,position as pos
from concurrent.futures import ProcessPoolExecutor as Pool
def f(a):
    fn,e,n,o=a; s=open('position.py').read(); s=s[s.index('def one(fn):'):s.index("if __name__")]
    s=s.replace("D=diff(0)\n",f"D=diff({o})\n    if len(D): dx,dy=M@[{e},{n}]; D=D+57*im(x0+dx,y0+dy)\n").replace("(('aligned',sh),('wcs',(0,0)))","(('wcs',(0,0)),)")
    g=dict(vars(pos)); exec(s,g); r=g['one'](fn)
    if not r: return None
    K=r[-1]['wcs'][0]; q=np.arange(-3,3.01,.1); i,j=np.unravel_index(K.argmin(),K.shape); return r[1],q[i],q[j]
if __name__=='__main__':
    fs=sorted(glob.glob('data/tpf/*.gz'))
    with Pool(12) as p:
        for e,n in((0,0),(.2,.75)):
            R=[r for r in p.map(f,[(x,e,n,o) for x in fs for o in(.3,.7)]) if r]; v=np.array([r[1:] for r in R]); print('hidden at',(e,n),'found at',v.mean(0).round(2),'+-',(v.std(0,ddof=1)/len(v)**.5).round(2),'scatter per quarter',v.std(0,ddof=1).round(2),'n',len(v))
