"""Recover an injected centroid with independent station groups and no network."""
import unittest
from unittest.mock import patch

import numpy as np

from rupture.multicmt import injection, inversion, STEP


class CentroidTest(unittest.TestCase):
    def test_injected_tensor_and_station_groups(self):
        rng=np.random.default_rng(22)
        n=16
        az=np.arange(n)*360/n
        event=dict(lat=0.,lon=0.,depth_km=20.,mag=7.5)
        clock=np.arange(-120.,400.,2.)
        sites=dict(time=clock,az=az,ids=np.array([str(i) for i in range(n)]),
                   lat=30*np.cos(np.radians(az)),lon=30*np.sin(np.radians(az)),
                   windows=np.tile(clock>=0,(n,1)))
        radiation=rng.normal(size=(n,3,6))
        def waveforms(event,obs,east,north,depth,width):
            t=clock[::4]
            delay=(east*np.cos(np.radians(az))+north*np.sin(np.radians(az)))/4
            tau=t[None,:]-95-delay[:,None]
            packet=np.sin(tau/8)*np.exp(-.5*(tau/17)**2)
            return packet[:,None,:,None]*radiation[:,:,None,:]
        with patch('rupture.multicmt.basis_functions',side_effect=waveforms):
            obs,sec=injection(event,sites,20)
            result,fit=inversion(event,obs,cpus=1,max_sources=2)
        self.assertEqual(len(result['sources']),1)
        source=result['sources'][0]
        self.assertEqual((source['east_km'],source['north_km'],source['time_s']),(0,0,sec))
        self.assertAlmostEqual(source['scalar_moment_Nm']/1.e20,1.,places=5)
        self.assertFalse(np.any(fit['selection']&fit['holdout']))
        self.assertEqual(fit['holdout'].sum(),4)
        self.assertGreater(result['variance_reduction_heldout'],.999)
        self.assertTrue(np.any(fit['profile'][:,2]==sec))
