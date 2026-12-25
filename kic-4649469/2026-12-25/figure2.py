"""Figure 2: (a) where the dip is, (b) the light between transits against what a small star would do, (c) transit timing. Run: python figure2.py OUT.png"""
import sys,pickle,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from phase import prep,fit,P,E
plt.rcParams.update({'font.size':12,'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'font.family':'serif'})
fig=plt.figure(figsize=(6.5,11.2)); G=fig.add_gridspec(3,1,height_ratios=[1.75,1,1]); a,b,c=(fig.add_subplot(g) for g in G)
g=np.arange(-3,3.01,.1); pts=[]; cam=[]
for r in pickle.load(open('data/pos.pkl','rb')):
    if r[2]<5: continue
    K=r[-1]['aligned'][0]; i,j=np.unravel_index(K.argmin(),K.shape)
    f=lambda v,k: g[k]+.05*(v[k-1]-v[k+1])/(v[k-1]-2*v[k]+v[k+1]) if 0<k<len(g)-1 else g[k]
    pts.append((f(K[:,j],i),f(K[i,:],j))); cam.append(r[1])
pts=np.array(pts); cam=np.array(cam); sm=np.array([pts[cam==s].mean(0) for s in range(4)]); m=sm.mean(0); e=sm.std(0,ddof=1)/2
a.plot(*pts.T,'o',ms=4.5,mfc='w',mec='.55',label='Dip, single quarters')
a.errorbar(*m,xerr=e[0],yerr=e[1],fmt='o',color='k',ms=7,capsize=3,label='Dip, mean of four camera positions',zorder=5)
a.plot(0,0,'*',ms=17,mfc='tab:blue',mec='k',label='Brighter star (G = 16.51)',zorder=4); a.plot(-.189,-.142,'*',ms=11,mfc='tab:orange',mec='k',label='Fainter star (G = 17.58)',zorder=4)
a.plot(.2014,.7459,'x',ms=10,mew=2.2,color='tab:red',label='Position in Betka (2026), version 3')
a.set(xlim=(1.3,-1.3),ylim=(-1.05,1.75),aspect='equal',xlabel='East offset (arcsec)',ylabel='North offset (arcsec)'); a.legend(loc='upper left',fontsize=9.5,frameon=False)
S=prep('FLUX'); T=np.concatenate([s[0] for s in S]); F=np.concatenate([s[1] for s in S]); ph=((T-E)/P)%1; q=np.arange(0,1.001,.05); i=np.digitize(ph,q)-1
x=(q[1:]+q[:-1])/2; y=np.array([F[i==k].mean() for k in range(20)])*1e6; er=np.array([np.bincount(np.digitize(((T-E)/p)%1,q)-1,F,20)/np.bincount(np.digitize(((T-E)/p)%1,q)-1,minlength=20) for p in np.r_[np.linspace(4.05,4.45,60),np.linspace(4.7,5.15,60)]]).std(0)*1e6
b.errorbar(x,y,yerr=er,fmt='ko',ms=4.5,capsize=2); u=np.linspace(0,1,300); b.plot(u,94*np.sin(2*np.pi*u)-46*np.cos(4*np.pi*u),color='tab:red',lw=1.6,label='Expected for a 0.1 solar-mass star'); b.axhline(0,color='.5',lw=.8)
b.set(xlim=(0,1),ylim=(-260,300),xlabel='Orbital phase',ylabel='Flux change (ppm)'); b.legend(loc='upper right',fontsize=9.5,frameon=False)
R=np.load('data/timing.npy'); c.errorbar(R[:,0],R[:,1],yerr=R[:,2],fmt='ko',ms=3.5,lw=.8,mfc='w'); c.axhline(0,color='k',lw=.8); c.set(ylim=(-20,20),xlabel='Transit number',ylabel='Timing difference (min)')
for ax,l in((a,'(a)'),(b,'(b)'),(c,'(c)')): ax.text(.985,.03 if ax is not c else .9,l,transform=ax.transAxes,ha='right')
fig.tight_layout(); fig.savefig(sys.argv[1],dpi=200); print('mean',m.round(3),e.round(3),'bin error ppm',er.mean().round(1),'timing scatter',R[:,1].std().round(2))
