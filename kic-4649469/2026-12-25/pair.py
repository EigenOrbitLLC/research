"""Do the two stars belong together, and when can the transit be seen in 2027?"""
import numpy as np,pandas as pd,csv
s={r['source_id'][-3:]:r for r in csv.DictReader(open('data/sea.csv'))}; A,B=s['521'],s['523']; f=lambda r,k:float(r[k])
d=1840.; dp=np.hypot(f(A,'pmra')-f(B,'pmra'),f(A,'pmdec')-f(B,'pmdec')); e=np.hypot(.0187,.0203)*2**.5
sep=f(B,'distance_to_parent_source')/1000; print('pm difference mas/yr',round(dp,3),'+-',round(e,3),'speed km/s',round(4.74*dp*d/1000,2),'separation au',round(sep*d),'escape speed at that projected distance',round((2*887.1*1.78/(sep*d))**.5,2))
b=pd.read_csv('data/bg.csv'); print(b.columns.tolist()[:14],len(b))
P,T0,sP=4.5748943,2455279.92187,1.6e-6
from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation,AltAz,get_sun; import astropy.units as u
c=SkyCoord(290.14756,39.78923,unit='deg'); from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.iers_degraded_accuracy='ignore'
sites={'McDonald, Texas':(30.67,-104.02,2070),'Teide, Canary Islands':(28.3,-16.51,2390),'central Europe':(48,11,500)}
n0=int((Time('2027-05-01').jd-T0)/P)+1; t=T0+np.arange(n0,n0+36)*P; print('timing error min',round(((t[-1]-T0)/P*sP)*1440,1),'epochs',n0)
from astropy.time import TimeDelta
T=Time(t,format='jd',scale='tdb'); T=T-TimeDelta(0,format='sec')
for nm,(la,lo,h) in sites.items():
    L=EarthLocation(lat=la*u.deg,lon=lo*u.deg,height=h*u.m); lt=T.light_travel_time(c,'barycentric',location=L); g=T-lt; ok=np.ones(len(T),bool)
    for o in(-2.2,0,2.2): x=g+TimeDelta(o/24,format='jd'); fr=AltAz(obstime=x,location=L); ok&=(c.transform_to(fr).alt.deg>30)&(get_sun(x).transform_to(fr).alt.deg<-12)
    print(nm,[x.utc.iso[:16] for x in g[ok]])
