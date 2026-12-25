import sys,numpy as np; from scipy.optimize import least_squares; from concurrent.futures import ProcessPoolExecutor as Pool
import phase; from phase import get
P,E,W=4.5748943,172.42846665799232,2.92/24; ex=np.linspace(-.5,.5,9)*29.42/1440
def lc(b,aR,k,x,u):
    X=(x[:,None]+ex)*2*np.pi/P; d=np.sqrt((aR*np.sin(X))**2+(b*np.cos(X))**2); n=48; th=(np.arange(n)+.5)*2*np.pi/n; rr=(k*np.sqrt((np.arange(12)+.5)/12))[:,None]; px=(rr*np.cos(th)).ravel(); py=(rr*np.sin(th)).ravel()
    s2=(d[...,None]+px)**2+py**2; mu=np.sqrt(np.clip(1-s2,0,1)); I=np.where(s2<1,1-u[0]*(1-mu)-u[1]*(1-mu)**2,0).mean(-1); return (1-k*k*I/(1-u[0]/3-u[1]/6)).mean(1)
def fold():
    t,y,q=get('FLUX'); O=[]
    for n in range(-10,330):
        c=E+n*P; k=abs(t-c)<.3
        if k.sum()<16 or len(set(q[k]))>1: continue
        x,z=t[k]-c,y[k]; o=abs(x)>W/2+.02
        if (x[o]<0).sum()<4 or (x[o]>0).sum()<4: continue
        c2=np.polyfit(x[o],z[o],2 if o.sum()>12 else 1); O.append((x,z/np.polyval(c2,x)))
    return O
def one(a):
    seed,which,cont=a; rng=np.random.default_rng(seed); O=fold.O if hasattr(fold,'O') else fold(); fold.O=O
    i=rng.integers(0,len(O),len(O)) if seed else range(len(O)); x=np.concatenate([O[j][0] for j in i]); z=np.concatenate([O[j][1] for j in i]); e=np.arange(-.2,.2001,.005); c=(e[1:]+e[:-1])/2; g=np.digitize(x,e)-1
    Z=np.array([np.mean(z[g==j]) for j in range(len(c))]); S=np.array([np.std(z[g==j])/np.sum(g==j)**.5 for j in range(len(c))])
    share={'main':.728,'second':.272}[which]/(1+(rng.uniform(0,.25) if cont<0 else cont)); u0={'main':(.41,.25),'second':(.53,.18)}[which]; u=tuple(v+(rng.normal(0,.05) if seed else 0) for v in u0)
    fn=lambda p:(p[3]+share*(lc(p[0],p[1],p[2],c+p[4],u)-1)+1-Z)/S
    r=min((least_squares(fn,[b0,a0,.12 if which=='main' else .19,0,0],bounds=([0,4,.03,-.001,-.01],[1,30,.5,.001,.01]),x_scale=[.2,2,.02,1e-4,1e-3],max_nfev=40) for b0,a0 in((.15,13),(.6,10))),key=lambda r:r.cost)
    return which,share,*r.x[:3],2*r.cost
if __name__=='__main__':
    J=[(0,w,c) for w in('main','second') for c in(0,.21)]+[(s,'main',-1) for s in range(1,121)]+[(s,'second',-1) for s in range(1,61)]
    with Pool(14) as p: R=list(p.map(one,J,chunksize=4))
    for r in R[:4]: print(r[0],'share %.3f b %.2f a/R %.2f k %.4f chi2 %.0f of 80 bins'%r[1:])
    h=np.load('data/host.npz'); rng=np.random.default_rng(5); G=6.674e-11; Ms,Rs,RJ,MJ=1.989e30,6.957e8,7.1492e7,1.898e27; q=lambda v:'%.3g (%.3g to %.3g)'%tuple(np.percentile(v,[50,16,84]))
    c=[r for r in phase.fit(phase.prep('FLUX'),P)][0]*1e6; sb,st=20.3,11.4
    for w,m,rr in(('main','m1','r1'),('second','m2','r2')):
        A=np.array([r[1:5] for r in R[4:] if r[0]==w]); i=rng.integers(0,len(A),20000); j=rng.integers(0,len(h[m]),20000); share,b,aR,k=A[i].T; M,Rst=h[m][j],h[rr][j]
        rho=3*np.pi/(G*(P*86400)**2)*aR**3/1408; print(w,'| radius ratio',q(k),'| b',q(b),'a/R',q(aR),'density from the dip (Sun=1)',q(rho),'from the star itself',q(M/Rst**3),'| object radius R_Jup',q(k*Rst*Rs/RJ))
        a=(G*M*Ms*(P*86400)**2/4/np.pi**2)**(1/3); print('   orbit au',q(a/1.496e11),'temperature K',q(h[{'m1':'t1','m2':'t2'}[m]][j]*np.sqrt(Rst*Rs/2/a)))
        mm=np.arange(0,400,1.); L=np.zeros(len(mm))
        for x,n in enumerate(mm):
            Mt=M*Ms+n*MJ; K=28.4329*n*((Mt)/Ms)**(-2/3)*(P/365.25)**(-1/3); aa=(G*Mt*(P*86400)**2/4/np.pi**2)**(1/3)
            be=share*.96*3.7*K/2.998e8*1e6; te=share*.98*1.33*(n*MJ/(M*Ms))*(Rst*Rs/aa)**3*1e6; L[x]=np.mean(np.exp(-.5*((c[0]-be)/sb)**2-.5*((-c[3]-te)/st)**2)); 
            if n in(1,80,105,130): print('   a companion of',int(n),'M_Jup: beaming',be.mean().round(1),'tides',te.mean().round(1),'ppm')
        cum=np.cumsum(L)/L.sum(); print('   mass limit M_Jup 95%',mm[np.searchsorted(cum,.95)],'99.73%',mm[np.searchsorted(cum,.9973)],'| 80 M_Jup is',round(np.sqrt(2*np.log(L.max()/L[80])),1),'sigma worse than the best mass',mm[L.argmax()])
    np.savez('data/size.npz',**{w+'_'+n:np.array([r[1:5] for r in R[4:] if r[0]==w])[:,x] for w in('main','second') for x,n in enumerate(('share','b','aR','k'))})
