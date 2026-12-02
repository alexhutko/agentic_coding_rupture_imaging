# EarthScope backprojection reference

Backprojection asks which trial source position and emission time make an observed P-wave feature arrive coherently across a seismic array. The EarthScope program removes the instrument response, checks signal quality, aligns station onsets and samples relative P travel times across a source grid. It combines sign-preserving roots of the trace amplitudes, restores the stack amplitude, smooths it in time and computes relative beam power. The maximum for a given frame locates coherent radiation towards that array in the chosen frequency band. A point source imaged through the same geometry gives a measure of resolution and sidelobes. [EarthScope source and documentation](https://github.com/iris-edu/backprojection/tree/f435643bb1be3387d273dae7b6e7ba22bca16eb2)

## Starting reference

The 2018 Palu Australian product has an archived origin of 10:02:43 UTC on September 28, at 0.1781° S, 119.8401° E, depth 10 km, Mw7.5. The archived Australian passband is 0.25–1.0 Hz. Use the same origin when comparing UTC, position and source-time tracks. This historical product supplies an independent observational comparison. The current public Python implementation was released later. Its source and input inventory are available for exact same-input tests. [Palu event product](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/) · [Archived Australian peak table](https://data.earthscope.org/archive/seismology/products/back_projections/events/2018/es-dp-bp_eseid-10953070/2018.09.28.10.02.BP.N.2.0.25to1.0Hz.AU.PeakAmps.txt?type=file)

## Running the reference

Use a separate upstream checkout and the dependencies in pyproject.toml. The reference machine has ObsPy, SciPy, Matplotlib, Basemap with high-resolution map data, and FFmpeg. Create a new output directory name on each run. The program refuses to overwrite existing results. The example below starts in the project checkout and uses an already staged copy of the public archive metadata.

```sh
git clone https://github.com/iris-edu/backprojection.git ../data/upstream/earthscope-backprojection
git -C ../data/upstream/earthscope-backprojection checkout --detach f435643bb1be3387d273dae7b6e7ba22bca16eb2
python3 operations/resources.py --cpus 4 --ram-gb 12 -- \
  python -m rupture_imaging.earthscope \
  --upstream ../data/upstream/earthscope-backprojection \
  --cache ../data/restart/fdsn \
  --event-metadata ../data/sources/earthscope-bp-products/palu/meta_data.json \
  --array AU --root 2 --grid-factor 1 --movies \
  --output ../results/restart/palu-au-earthscope
```

The role of rupture_imaging is to supply raw data and save provenance. The upstream main script controls the scientific calculation. The settings changed from the public defaults include searches for BHZ and HHZ, the 30°–90° direct-P interval, and local output paths. An adapter removes a duplicate Matplotlib line-width keyword affecting marker outlines. The software records the unmodified upstream commit. Use `--replay PATH/manifest.json` with the original response cache for a same-input run. Use `--root 1` for the linear-stack comparison. EarthScope’s `--movies` mode computes the synthetic response as well as the movies. A grid factor above one is a coarse diagnostic.

## Scientific acceptance

Match frame times and compare trajectories, timing of distinct bursts, source locations and array resolution. Report the receiver list, channel codes, original and aligned waveform evidence and resolution before attributing peak migration to rupture. The workflow retains upstream’s station selection for the reference. Its pre-request thinning precedes waveform QC, and must be evaluated against the investigator’s requested QC-first local thinning as a separate controlled experiment. The existing catalog and other methods are on hold during reference qualification. [Investigator’s review](../Project_iteration.md) · [Palu rupture study](https://doi.org/10.1038/s41561-018-0297-z)
