"""Compatibility entry point for archived reproduction commands.

The project beamformer lives in backprojection.py. The independent comparison
with IRIS/EarthScope's published program lives in run_earthscope_reference.py.
"""

from .run_earthscope_reference import main

if __name__ == "__main__":
    main()
