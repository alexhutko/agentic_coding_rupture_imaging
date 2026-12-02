"""Spherical source grid and 1-D first-P travel times, in degrees, km and seconds."""
from functools import lru_cache

import numpy as np
from obspy.taup import TauPyModel
from pyproj import Geod

SPHERE = Geod(a=6371000, b=6371000)


def distance_deg(lat1, lon1, lat2, lon2):
    a, b = np.radians(lat1), np.radians(lat2)
    h = np.sin((b-a)/2)**2 + np.cos(a)*np.cos(b)*np.sin(np.radians(lon2-lon1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h,0,1))))


@lru_cache(maxsize=12)
def travel_table(depth):
    """Interpolate first direct P over the range used for teleseismic virtual arrays."""
    model = TauPyModel("iasp91")
    delta = np.arange(14.,100.01,.25)
    arrival = []
    for d in delta:
        phases = model.get_travel_times(max(0.,depth),d,phase_list=["P"])
        arrival.append(phases[0].time if phases else np.nan)
    return delta, np.array(arrival)


def p_time(depth, distance):
    delta, travel = travel_table(round(float(depth),1))
    return np.interp(distance,delta,travel,left=np.nan,right=np.nan)


def dimensions(mag):
    half_width_km = max(80., 120.*10**(.56*(mag-7.4)))
    duration_s = max(45., 65.*10**(.53*(mag-7.4)))
    return half_width_km, duration_s


def source_grid(event, spacing=None):
    half_width, _ = dimensions(event["mag"])
    spacing = spacing or max(5., round(half_width/30))
    extent = np.ceil(half_width / spacing)*spacing
    axis = np.arange(-extent,extent + .5*spacing,spacing)
    return local_grid(event, axis)


def local_grid(event, axis):
    """Map east/north offsets in km onto a sphere centered at the epicenter."""
    east,north = np.meshgrid(axis,axis)
    az = np.degrees(np.arctan2(east,north))
    lon,lat,_ = SPHERE.fwd(np.full(east.shape,event["lon"]),np.full(east.shape,event["lat"]),
                           az,1000*np.hypot(east,north))
    return axis, lat, lon


def travel_shifts(event, lat, lon, station_lat, station_lon):
    """A positive differential time means the trial source arrives later at the receiver."""
    reference = distance_deg(event["lat"],event["lon"],station_lat,station_lon)
    offsets = distance_deg(lat.ravel()[:,None],lon.ravel()[:,None],station_lat,station_lon)
    return p_time(event["depth_km"],offsets)-p_time(event["depth_km"],reference)
