"""Calculate long-period displacement Green functions in a self-gravitating PREM Earth.

QSSP2017 solves the radial wave equation. Put a unit (10²⁰ N m) deviatoric
source at the equator and place stations due east. Repeating this for five
independent tensors gives the displacement on three components at each
distance. Spherical symmetry lets the inversion rotate these solutions to any
azimuth without rerunning QSSP. See guides/multi-cmt.md for tensor conventions.
"""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from obspy.taup import tau


QSSP_REVISION = "0b663dcf78ebd451e2c2fb754aaf3879d4901ade"
UNIT_MOMENT = 1e20
# Columns of a traceless tensor in the radial, along-path and cross-path frame.
# At the equator looking east, along is phi and cross is theta (south).
CANONICAL = np.array(
    [
        [1, -1, 0, 0, 0, 0],
        [0, -1, 1, 0, 0, 0],
        [0, 0, 0, 0, 1, 0],
        [0, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0, 1],
    ],
    dtype=float,
)


def compile_qssp(source, executable):
    """Build the authors' program. The Fortran module must precede its users."""
    source, executable = Path(source).resolve(), Path(executable).resolve()
    executable.parent.mkdir(parents=True, exist_ok=True)
    if executable.is_file():
        return executable
    files = sorted((source / "src").glob("*.f"))
    module = source / "src" / "qpalloc.f"
    if module not in files:
        raise ValueError("Use the fomosto-qssp2017 source checkout")
    with tempfile.TemporaryDirectory(dir=executable.parent) as tmp:
        target = Path(tmp) / "qssp"
        subprocess.run(
            [
                "gfortran",
                "-O2",
                "-std=legacy",
                "-o",
                str(target),
                str(module),
                *(str(f) for f in files if f != module),
            ],
            cwd=tmp,
            check=True,
        )
        target.chmod(0o755)
        os.replace(target, executable)
    return executable


def earth_model():
    """Isotropic PREM depths, velocities, density and P/S attenuation from ObsPy."""
    model = Path(tau.__file__).parent / "data" / "prem.nd"
    rows = [
        line.strip()
        for line in model.read_text().splitlines()
        if line.strip() and line.lstrip()[0].isdigit()
    ]
    return [f"{len(rows)} 1", *[f"{i} {row}" for i, row in enumerate(rows, 1)]]


def parameters(centroid_depth, long_orbit, tensor, stations, make_spectra, name):
    """Displacement in metres for a one-second source. Station coordinates are geocentric."""
    dt, end, fmax = (12.0, 34560.0, 0.009) if long_orbit else (4.0, 5100.0, 0.025)
    lines = [
        "0",
        f"{end} {dt}",
        str(fmax),
        "0.4",
        "0.015",
        "0 0 6371",
        "6371 1",
        "0.012 250",
        "1 1 50 500",
        "1 1.0 './'",
        f"{centroid_depth} 'spectra' {int(make_spectra)}",
        "1 1",
        f"1e20 {' '.join(str(x) for x in tensor)} 0 0 {centroid_depth} -0.5 1",
        "1 0 0 0 0 0 0 0 0 0 0",
        f"'{name}'",
        str(end),
        f"0 0 {fmax}",
        "0 0.4",
        str(len(stations)),
    ]
    lines.extend(f"{lat} {lon} 's{i:03}' 0" for i, (lat, lon) in enumerate(stations))
    return "\n".join(lines + earth_model()) + "\n"


def run_qssp(executable, directory, text, name):
    path = directory / "qssp.in"
    path.write_text(text)
    with (directory / (name + ".log")).open("w") as log:
        subprocess.run(
            [str(executable.resolve())],
            input="qssp.in\n",
            text=True,
            cwd=directory,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
    components = []
    for c in "zen":
        file = directory / f"{name}_disp_{c}.dat"
        if not file.exists():
            raise RuntimeError(
                "QSSP did not produce displacement:\n"
                + (directory / (name + ".log")).read_text()[-3000:]
            )
        values = np.loadtxt(file, skiprows=1)
        times = values[:, 0]
        components.append(values[:, 1:].T)
    return times, np.stack(components, axis=1)  # station, (up, east, north), time


def build(executable, root, depth, long_orbit=False):
    """Save five tensor responses in ZRT on a half-degree epicentral-distance grid."""
    root = Path(root)
    root.mkdir(exist_ok=True, parents=True)
    output = root / (f"PREM_{depth:g}km" + ("_9h" if long_orbit else "") + ".npz")
    if output.is_file():
        return output
    distances = np.arange(10.0, 126.0, 0.5)
    stations = [(0.0, d) for d in distances]
    with tempfile.TemporaryDirectory(prefix=f"depth-{depth:g}-", dir=root) as tmp:
        directory = Path(tmp)
        cols = []
        for k, tensor in enumerate(CANONICAL):
            name = f"b{k}"
            text = parameters(depth, long_orbit, tensor, stations, k == 0, name)
            t, disp = run_qssp(executable, directory, text, name)
            disp[
                :, 2
            ] *= -1  # For this due-east path transverse is south, radial is east.
            cols.append(disp.astype(np.float32))
        path = directory / "bank.npz"
        np.savez_compressed(
            path,
            distance=distances,
            time=t,
            depth_km=depth,
            moment_Nm=UNIT_MOMENT,
            green=np.stack(cols, axis=1),
            model="isotropic PREM",
            program="QSSP2017 " + QSSP_REVISION,
        )
        os.replace(path, output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qssp-source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--depth", type=float)
    parser.add_argument("--long-orbit", action="store_true")
    args = parser.parse_args()
    exe = compile_qssp(args.qssp_source, args.out / "qssp")
    if args.depth is not None:
        print(build(exe, args.out, args.depth, args.long_orbit), flush=True)
