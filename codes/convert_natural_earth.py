#!/usr/bin/env python3
"""
convert_natural_earth.py - one-time conversion of Natural Earth coastline
files (GeoJSON) into plain two-column text files that the plotting code reads.

This script is NOT needed to run the backprojection.  It is kept so that the
files in map_data/ can be regenerated and their origin is documented.

Source of the data:
    Natural Earth (public domain), https://www.naturalearthdata.com
    obtained from https://github.com/nvkelso/natural-earth-vector
    commit ca96624a56bd078437bca8184e78163e5039ad19 (2022-06-02),
    directory geojson/.

Usage:
    python3 convert_natural_earth.py  <directory with the .geojson files>

Input files (in the given directory):
    ne_110m_coastline.geojson   coarse, used for the global station map
    ne_10m_coastline.geojson    fine,   used for the source-region maps

Output files (written next to this script):
    coast_110m.txt, coast_10m.txt

Output format: one point per line, "longitude latitude" in degrees.
A line "NaN NaN" separates two coastline segments (pen up), so the whole
file can be drawn with one plot(lon, lat) call.

Assumptions: coordinates are rounded to 0.001 deg (about 100 m), and
consecutive identical points after rounding are dropped.
"""
import json
import os
import sys


def convert(geojson_file, text_file):
    """Read one GeoJSON file of LineStrings and write the text file."""
    with open(geojson_file) as f:
        data = json.load(f)

    n_points = 0
    n_segments = 0
    with open(text_file, 'w') as out:
        out.write('# lon lat (deg); "NaN NaN" = segment break. Natural Earth, public domain.\n')
        for feature in data['features']:
            geom = feature['geometry']
            # A feature is either one line or several lines.
            if geom['type'] == 'LineString':
                lines = [geom['coordinates']]
            elif geom['type'] == 'MultiLineString':
                lines = geom['coordinates']
            else:
                continue
            for line in lines:
                previous = None
                for point in line:
                    text = '%.3f %.3f' % (point[0], point[1])
                    if text != previous:
                        out.write(text + '\n')
                        n_points += 1
                    previous = text
                out.write('NaN NaN\n')
                n_segments += 1
    print('%s: %d points in %d segments' % (text_file, n_points, n_segments))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    in_dir = sys.argv[1]
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "map_data")
    for res in ['110m', '10m']:
        convert(os.path.join(in_dir, 'ne_%s_coastline.geojson' % res),
                os.path.join(out_dir, 'coast_%s.txt' % res))
