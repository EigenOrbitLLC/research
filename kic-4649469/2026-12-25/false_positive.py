"""False-positive probability with TRICERATOPS 1.1.0, which needs PyTransit 2.2 and an older NumPy and SciPy. python false_positive.py bg  (field stars, once), then
python false_positive.py EXTRA_LIGHT SEED DRAWS POSITION_LIMIT(0 or 1)"""
import sys,os
import numpy as np,pandas as pd,triceratops.triceratops as T
def main(glare,seed,N,which):
    np.random.seed(seed); d=np.load('data/fold.npz'); t,f=d['t'],d['f']; f=1+(f/np.median(f[abs(t)>.08])-1)*(1+glare)   # whole light of the pair, glare removed
    s=pd.DataFrame(dict(ID=['1','2'],Tmag=[15.95,16.90],Vmag=[16.65,17.85],GAIAmag=[16.51,17.58],gaiabp=[np.nan]*2,gaiarp=[np.nan]*2,Jmag=[15.17,16.05],Hmag=[14.85,15.65],Kmag=[14.66,15.45],ebv=[.115]*2,ra=[290.1475608,290.1474924],dec=[39.7892275,39.7891880],mass=[.97,.81],rad=[.955,.775],Teff=[5600.,5020.],logg=[4.46,4.57],plx=[.54,.54],disposition=[None]*2,duplicate_id=[None]*2))
    s['sep (arcsec)']=[0,.235]; s['PA (E of N)']=[0,233.]; dep=(1-f[abs(t)<.03].mean()); fr=np.array([.728,.272]); s['fluxratio']=fr; s['tdepth']=dep/fr
    o=T.target.__new__(T.target); o.ID=4649469; o.mission='Kepler'; o.sectors=np.array([5]); o.search_radius=2; o.N_pix=6; o.stars=s; o.trilegal_url=None; o.trilegal_fname='data/bg.csv'; o.background_population_source='gaia'
    kw=dict(time=t,flux_0=f,flux_err_0=float(np.median(d['e']))*1.15,P_orb=4.5748943,N=N,parallel=True,verbose=0,exptime=29.42/1440,nsamples=9,dilution_corrected=False)
    if which: kw.update(contrast_curve_file='data/contrast.txt',filt='Vis')
    o.calc_probs(**kw); p=o.probs[['ID','scenario','R_p','M_EB','R_EB','prob']]; p=p[p.prob>1e-7]
    print(f'glare {glare} seed {seed} position limit {which}: FPP {float(o.FPP):.3g} NFPP {float(o.NFPP):.3g}'); print(p.sort_values('prob',ascending=False).head(9).to_string(index=False))
if __name__=='__main__':
    if sys.argv[1]=='bg': f=T.query_gaia_background(290.1475608,39.7892275,4649469,verbose=0); print(f,sum(1 for _ in open(f))); os.replace(f,'data/bg.csv')
    else: main(float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
