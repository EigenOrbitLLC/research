import sys,os
import numpy as np,io,contextlib
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'light_curve.py'),encoding='utf-8').read().split("(t,y,q),gid=load(")[0];exec(src)
class R: pass
def least_squares(fun,p,bounds,x_scale):
    p=np.array(p,float);lo,hi=map(np.array,bounds);x_scale=np.array(x_scale);r=fun(p);l=1e-2
    for _ in range(40):
        J=np.array([(fun(p+1e-3*x_scale*(np.arange(5)==i))-r)/1e-3 for i in range(5)]).T;H=J.T@J
        q=np.clip(p-np.linalg.solve(H+l*np.diag(np.diag(H)),J.T@r)*x_scale,lo,hi);n=fun(q)
        if n@n<r@r:
            done=r@r-n@n<1e-4;p,r=q,n;l/=5
            if done:break
        else:
            l*=6
            if l>1e8:break
    o=R();o.x=p;o.cost=r@r/2;return o
(t,y,q),_=load('004649469');P=4.574892793862599;E=172.42846665799232
a,f,qq=flat(t,y,q,P,E,3/24);ph=((a-E+P/2)%P-P/2);m=abs(ph)<.2;x,z=ph[m],f[m]
k_=np.linspace(-.2,.2,161);ex=np.linspace(-.5,.5,9)*29.42/1440
def lc(b,aR,k,x,u=(.40,.24)):
    X=(x[:,None]+ex)*2*np.pi/P;d=np.sqrt((aR*np.sin(X))**2+(b*np.cos(X))**2)
    n=60;th=(np.arange(n)+.5)*2*np.pi/n   # planet disc integration
    rr=(k*np.sqrt((np.arange(14)+.5)/14))[:,None];px=(rr*np.cos(th)).ravel();py=(rr*np.sin(th)).ravel()
    s2=(d[...,None]+px)**2+py**2;mu=np.sqrt(np.clip(1-s2,0,1));I=np.where(s2<1,1-u[0]*(1-mu)-u[1]*(1-mu)**2,0).mean(-1)
    return (1-k*k*I/(1-u[0]/3-u[1]/6)).mean(1)
bins=np.arange(-.2,.2001,.005);c=(bins[1:]+bins[:-1])/2;i=np.digitize(x,bins)-1;Z=np.array([np.mean(z[i==j]) for j in range(len(c))]);S=np.array([np.std(z[i==j])/np.sum(i==j)**.5 for j in range(len(c))])
for name,G,plx,fr in(('A',16.275,.3767,None),('B',16.524,.5390,None)):
    FA,FB=10**(-.4*16.275093),10**(-.4*16.52379);fr=(FA if name=='A' else FB)/(FA+FB)
    allr=sorted((least_squares(lambda p:(1+p[3]+fr*(lc(p[0],p[1],p[2],c+p[4])-1)-Z)/S,[b0,a0,.14,0,0],bounds=([0,3,.05,-.001,-.01],[1.1,40,.4,.001,.01]),x_scale=[.2,2,.02,1e-4,1e-3]) for b0,a0 in((.2,11),(.6,9),(.85,7))),key=lambda r:r.cost);best=allr[0];print('starts',[(np.round(r.x[:3],3).tolist(),round(2*r.cost,1)) for r in allr])
    b,aR,k=best.x[:3];rho=3*np.pi/(6.674e-11*(P*86400)**2)*aR**3/1408
    print(name,'light share',round(fr,3),'b',b.round(2),'a/R',aR.round(2),'k',k.round(4),'chi2',round(2*best.cost,1),'bins',len(c),'star density/Sun',rho.round(2),'object R_Jup per 1 Rsun',round(k*9.95,2),'if on this star alone; R for .9/1.0/1.2 Rsun',[round(k*9.95*r,2) for r in(.9,1,1.2)])
