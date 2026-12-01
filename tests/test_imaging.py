"""Check travel-delay signs against a resolvable off-origin synthetic pulse."""
import unittest

import numpy as np
from rupture.backprojection import bp
from rupture.geometry import SPHERE,source_grid,travel_shifts
from rupture.spectral import spectral_image


class ImagingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.event=dict(lat=0.,lon=0.,depth_km=20.,mag=7.2)
        az=np.arange(0.,360.,18.)
        lon,lat,_=SPHERE.fwd(np.zeros_like(az),np.zeros_like(az),az,1000*(5200+400*np.cos(np.radians(az))))
        axis,gy,gx=source_grid(cls.event,20)
        idx=np.where((axis[:,None]==-20)&(axis[None,:]==20))
        delay=travel_shifts(cls.event,gy[idx],gx[idx],lat,lon).ravel()
        t=np.arange(-55,115,.1)
        tau=t[None,:]-20-delay[:,None]
        rng=np.random.default_rng(17)
        tr=np.exp(-.5*(tau/2.)**2)*(np.sin(2*np.pi*.6*tau)+np.sin(2*np.pi*.9*tau)+.6*np.sin(2*np.pi*1.25*tau))
        tr+=.004*rng.standard_normal(tr.shape)
        cls.data=dict(time=t,raw=tr,aligned=tr,lat=lat,lon=lon,ids=np.array([str(i) for i in range(len(az))]),cc=np.ones(len(az)))

    def test_shifted_injection(self):
        for method in ['bp','music','cs']:
            with self.subTest(method=method):
                if method=='bp':out=bp(self.event,self.data,spacing=20)
                else:out=spectral_image(method,self.event,self.data,spacing=20)
                frame=np.argmin(abs(out['time']-20))
                y,x=np.unravel_index(np.nanargmax(out['images'][frame]),out['images'][frame].shape)
                self.assertEqual((out['axis'][x],out['axis'][y]),(20,-20))
