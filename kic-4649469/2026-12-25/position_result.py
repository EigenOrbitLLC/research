import pickle,numpy as np
R=pickle.load(open('data/pos.pkl','rb')); g=np.arange(-3,3.01,.1); rng=np.random.default_rng(1)
for kind in('aligned','wcs'):
    b=[]; S=[]; n=[]
    for r in R:
        K=r[-1][kind][0]; i,j=np.unravel_index(K.argmin(),K.shape)
        # parabola refinement
        def ref(v,k): 
            if 0<k<len(g)-1: a,c,d=v[k-1],v[k],v[k+1]; return g[k]+.1*.5*(a-d)/(a-2*c+d)
            return g[k]
        b.append((ref(K[:,j],i),ref(K[i,:],j))); S.append(r[1]); n.append(r[2])
    b,S,n=np.array(b),np.array(S),np.array(n); k=n>=5
    m=np.median(b[k],0); mean=b[k].mean(0); se=b[k].std(0,ddof=1)/k.sum()**.5
    sm=np.array([b[k&(S==s)].mean(0) for s in range(4)]); sse=sm.std(0,ddof=1)/2
    print(kind,'quarters',k.sum(),'offset from star B  E,N: median',m.round(3),'mean',mean.round(3),'+-',se.round(3),'| four camera positions',sm.round(2).tolist(),'mean',sm.mean(0).round(3),'+-',sse.round(3))
    print('   largest single quarter',np.hypot(*b[k].T).max().round(2),'within 0.5":',int((np.hypot(*b[k].T)<.5).sum()),'/',k.sum())
    for nm,p in(('star B (Gaia DR3 position)',(0,0)),('star A',(-.191,-.143)),('Betka v3 position',(.2014,.7459))):
        d=(sm.mean(0)-p); print('   distance to',nm,np.hypot(*d).round(2),'arcsec; in errors',np.round(d/np.maximum(sse,.05),1))
