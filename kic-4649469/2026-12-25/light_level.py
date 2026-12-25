import glob,numpy as np; from astropy.io import fits
for f in sorted(glob.glob('data/nb/*.fits'))+['data/004649469.fits']:
    try: h=fits.open(f)
    except Exception as e: continue
    H,d=h[0].header,h[1].data; m=np.isfinite(d['FLUX'])&(d['SAP_QUALITY']==0)
    G=H['GMAG']; e=1.74e5*10**(-.4*(G-12)); F=np.nanmedian(d['FLUX'][m]) if m.any() else np.nan
    out=[]
    for x in h[2:]:
        hh=x.header; 
        if not hasattr(x,'columns'): continue
        c={k:x.columns.names for k in('n',)}['n']; fl=[n for n in c if n.startswith('PSF') or n in('FLUX','SAP_FLUX')]
        out.append((hh.get('EXTNAME'),*(round(float(np.nanmedian(x.data[n]))) if np.isfinite(x.data[n]).any() else None for n in fl[:4]),round(hh.get('CROWDSAP') or 9,2),round(hh.get('FLFRCSAP') or 9,2),round(hh.get('PSFFRAC') or 9,2)))
    print(f[-14:-5],'G',round(G,2),'BP-RP',round((H.get('BPMAG') or 0)-(H.get('RPMAG') or 0),2),'org',H.get('TPFORG'),'FLUX',F,'expected',round(e),'ratio',round(float(F/e),2)); print('    ',fl[:4],out[:9])
