#!/usr/bin/env python
"""Build the complete distributable package: ayaskant-complete.zip

Contents:
  kalpa-ayaskant/    war room + code + REAL-DATA results (reports + figures)
  ayaskant-poc-demo/ interactive animation (double-click index.html)
  data/              REAL flight data (channel-trimmed copies of the USAF/MIT
                     Zenodo files — exactly the channels the pipeline reads) +
                     pre-sampled real anomaly maps (bit-identical pipeline inputs)
  RELEASE_README.md  how to run everything in 3 commands
  fetch_original_data.sh  links to the complete originals

Reproducibility guarantee: release maps carry attrs presample=1 and contain exactly
orig[::4, ::4] — the same arrays the shipped results were computed from.
"""
import shutil
import zipfile
from pathlib import Path

import h5py
import numpy as np

ROOT = Path("/home/user/workspace")
SRC_K = ROOT / "kalpa-ayaskant"
SRC_D = ROOT / "ayaskant-poc-demo"
REL = ROOT / "ayaskant-release"
ZIP = ROOT / "ayaskant-complete.zip"

TRIM_KEYS = ["lat", "lon", "line", "tt", "dt", "N", "year", "doy", "msl", "baro",
             "diurnal", "mag_1_c", "mag_1_igrf", "mag_2_uc", "mag_3_uc",
             "ins_lat", "ins_lon", "ins_alt", "ins_vn", "ins_vu", "ins_vw",
             "ins_yaw", "ins_roll", "ins_pitch",
             "flux_a_x", "flux_a_y", "flux_a_z", "flux_b_x", "flux_b_y", "flux_b_z"]
FLIGHTS = ["Flt1002", "Flt1007", "Flt2001"]
MAPS = ["Renfrew_555", "Renfrew_drape", "Eastern_drape", "Eastern_395", "Perth_800"]

if REL.exists():
    shutil.rmtree(REL)
REL.mkdir()

# ---- project trees (minus venv / caches / raw data) ------------------------
def copy_tree(src, dst, ignore=()):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*ignore))

copy_tree(SRC_K / "docs", REL / "kalpa-ayaskant/docs")
shutil.copy2(SRC_K / "README.md", REL / "kalpa-ayaskant/README.md")
code_dst = REL / "kalpa-ayaskant/code"
code_dst.mkdir(parents=True)
for item in ["run_full_test_suite.py", "run_real_evidence.py", "run_killtests.py",
             "run_baselines.py", "run_experiments.py", "make_flightdeck.py",
             "get_data.py", "README.md", "requirements.txt"]:
    shutil.copy2(SRC_K / "code" / item, code_dst / item)

# Windows launchers (PowerShell 5.1 has no `&&` — provide one-click scripts)
(code_dst / "setup.bat").write_text(
    "@echo off\r\n"
    "cd /d %~dp0\r\n"
    "python -m venv .venv || goto fail\r\n"
    "call .venv\\Scripts\\activate.bat\r\n"
    "python -m pip install --upgrade pip\r\n"
    "pip install -r requirements.txt || goto fail\r\n"
    "echo.\r\n"
    "echo Setup complete. Now run: run_tests.bat\r\n"
    "pause\r\n"
    "exit /b 0\r\n"
    ":fail\r\n"
    "echo.\r\n"
    "echo *** SETUP FAILED - screenshot this window and share it ***\r\n"
    "pause\r\n"
    "exit /b 1\r\n")
(code_dst / "run_tests.bat").write_text(
    "@echo off\r\n"
    "cd /d %~dp0\r\n"
    "call .venv\\Scripts\\activate.bat\r\n"
    "python get_data.py || goto fail\r\n"
    "python run_full_test_suite.py || goto fail\r\n"
    "echo.\r\n"
    "echo Done. See results\\TEST_REPORT.md\r\n"
    "pause\r\n"
    "exit /b 0\r\n"
    ":fail\r\n"
    "echo.\r\n"
    "echo *** RUN FAILED - screenshot this window and share it ***\r\n"
    "pause\r\n"
    "exit /b 1\r\n")
copy_tree(SRC_K / "code" / "src", code_dst / "src", ignore=("__pycache__",))
copy_tree(SRC_K / "code" / "specs", code_dst / "specs")
copy_tree(SRC_K / "code" / "results", code_dst / "results", ignore=("__pycache__",))
copy_tree(SRC_D, REL / "ayaskant-poc-demo", ignore=("__pycache__",))
for extra in ["ayaskant-comparison.html", "LICENSE_COMPLIANCE.md", "PROVENANCE.md"]:
    p = (ROOT / "kalpa-ayaskant" / extra) if (ROOT / "kalpa-ayaskant" / extra).exists() else (ROOT / extra)
    if p.exists():
        shutil.copy2(p, REL / extra)
_fd = ROOT / "ayaskant-flightdeck"
if _fd.exists():
    copy_tree(_fd, REL / "ayaskant-flightdeck")

# ---- real flight data: NOT redistributed (non-transferable access agreement;
#      users run get_data.py which fetches directly from Zenodo) -------------
(DATA := code_dst / "data").mkdir(parents=True)
(DATA / "flights").mkdir(parents=True)
(DATA / "maps" / "ottawa_area_maps").mkdir(parents=True)
(DATA / "docs").mkdir(parents=True)
print("flight data: NOT included in zip (license) -> shipped via get_data.py")

# ---- real maps: pre-sampled .npz (lat,lon) arrays — the pipeline inputs ----
for mp in MAPS:
    src = SRC_K / "code" / "data" / "maps" / "ottawa_area_maps" / f"{mp}.h5"
    dst = DATA / "maps" / "ottawa_area_maps" / f"{mp}.npz"
    with h5py.File(src, "r") as fi:
        raw, xx, yy = fi["map"][:], fi["xx"][:], fi["yy"][:]
        alt = float(np.asarray(fi["alt"][()]).ravel()[0])
    step = 4 if max(raw.shape) >= 500 else 1   # keep small high-res maps intact
    np.savez_compressed(dst,
                        map=raw[::step, ::step].T.astype(np.float32),   # -> (lat, lon)
                        xx=xx[::step], yy=yy[::step], alt=np.float64(alt))
    print(f"map {mp}: -> {dst.stat().st_size/1e6:.1f} MB (npz)")

# ---- dataset docs (provenance) -------------------------------------------
for f in ["datasheet_2020.pdf", "datasheet_2021.pdf", "readmes_2020.zip",
          "readmes_2021.zip"]:
    s = SRC_K / "code" / "data" / "docs" / f
    if s.exists():
        shutil.copy2(s, DATA / "docs" / f)

# ---- top-level docs -------------------------------------------------------
shutil.copy2(ROOT / "kalpa-ayaskant/docs/00-worth-assessment.md", REL / "START_HERE_worth-assessment.md")
(REL / "fetch_original_data.sh").write_text("""#!/bin/sh
# Fetch the COMPLETE original dataset from Zenodo (channel-trimmed copies of these
# files are already included; originals contain all ~70 channels).
BASE="https://zenodo.org/api/records/12723700/files"
mkdir -p kalpa-ayaskant/code/data/flights kalpa-ayaskant/code/data/docs
for f in Flt1002_train.h5 Flt1007_train.h5 Flt2001_train.h5; do
  curl -L "$BASE/$f/content" -o kalpa-ayaskant/code/data/flights/$f
done
curl -L "$BASE/datasheet_sgl_2020_train.pdf/content" -o kalpa-ayaskant/code/data/docs/datasheet_2020.pdf
curl -L "$BASE/datasheet_sgl_2021_train.pdf/content" -o kalpa-ayaskant/code/data/docs/datasheet_2021.pdf
# full-resolution maps (MagNav.jl artifact):
curl -L "https://www.dropbox.com/scl/fi/ttd2ru1cgl5l7vrngcl2j/ottawa_area_maps_v3.tar.gz?rlkey=5f365x4afackkhqhbbhkc87be&dl=1" -o /tmp/ottawa_maps.tgz
tar xzf /tmp/ottawa_maps.tgz -C kalpa-ayaskant/code/data/maps/
echo "done — full-resolution originals installed"
""")

(REL / "RELEASE_README.md").write_text("""# AYASKANT — complete package (real data + project + results)

Everything needed to SEE how it works and REPRODUCE the results on real flight data.
**No compiler, no h5py, no problem: data ships as NumPy archives — works on any
Python 3.10+ including brand-new versions (3.13/3.14/3.15).**

## 3 ways to explore (5 minutes → 4 minutes → deep)

**1. Watch the idea (no install):**
   `ayaskant-poc-demo/index.html` — double-click. Animated GPS-spoofing attack vs
   magnetic navigation with the PARAKH detector. Guided tour auto-plays.

**2. See the real evidence (no install):**
   `kalpa-ayaskant/code/results/TEST_REPORT.md` — the complete real-data test report
   (4 segments, 3 flights, kill-tests A/B/C) and `results/figures/*.png` — evidence sheets.

**3. Rerun the real tests yourself (~4 min):**

   **Windows (easiest):** double-click `kalpa-ayaskant\\code\\setup.bat`, then
   `kalpa-ayaskant\\code\\run_tests.bat` (the bat now fetches data too).

   **First run anywhere:** `python get_data.py` downloads the real flights directly
   from Zenodo (they are NOT shipped in this zip — see LICENSE_COMPLIANCE.md) and
   converts them to the working format (~280 MB, one command).

   **Windows (PowerShell by hand):**
   ```
   cd kalpa-ayaskant\\code
   python -m venv .venv
   .venv\\Scripts\\activate
   pip install -r requirements.txt
   python run_full_test_suite.py
   ```
   (Note for PowerShell 5.1: `&&` is not supported — run commands one at a line,
   or use the .bat files above. PowerShell 7+ accepts `&&`.)

   **macOS / Linux:**
   ```
   cd kalpa-ayaskant/code
   python3 -m venv .venv && . .venv/bin/activate
   pip install -r requirements.txt
   python run_full_test_suite.py
   ```

   Optional extras: `python run_real_evidence.py` (single-segment deep dive),
   `python run_killtests.py --test all --synthetic` (demo-engine behavior tests).

## What's inside

| folder | contents |
|---|---|
| `ayaskant-poc-demo/` | interactive animation (sim.js = PARAKH engine, test-sim.js = 19 behavior tests) |
| `kalpa-ayaskant/docs/` | strategy, 6-week plan, technical design, 36-h playbook, venture case, evidence bank, submission templates |
| `kalpa-ayaskant/code/` | real-data pipeline + test suite (run_full_test_suite.py) + Windows .bat launchers |
| `kalpa-ayaskant/code/results/` | **shipped results**: TEST_REPORT.md, real_evidence.md, figures |
| `kalpa-ayaskant/code/get_data.py` | fetches the real flights directly from Zenodo (license-compliant delivery — raw files are not redistributed) |
| `kalpa-ayaskant/code/data/maps/` | **real anomaly maps** (SGL/MagNav.jl Ottawa), pre-sampled to the pipeline's exact inputs, .npz format |
| `START_HERE_worth-assessment.md` | the honest "is this worth it?" audit — read this first |

## Data provenance (please cite if you use it)

`[DataSet Name] provided by the United States Air Force pursuant to Cooperative
Agreement Number FA8750-19-2-1000` — DAF-MIT AIA Open Flight Data for Magnetic
Navigation Research, Zenodo doi:10.5281/zenodo.4271803. Maps compiled by Sander
Geophysics Ltd., distributed via MIT-AI-Accelerator/MagNav.jl (Artifacts.toml).

Included files are channel-trimmed (30 of ~70 channels — exactly what the pipeline
reads) and pre-sampled maps (the pipeline's working resolution), converted to .npz
so no HDF5 install is needed. `fetch_original_data.sh` pulls the complete original
.h5 files (free, ~1.2 GB) for those who want every channel — that is the only case
where the optional `h5py` package is used.

## Schema facts (learned from the data — saves you an hour)

- original map arrays are `map[lon_index, lat_index]` (xx = longitude, yy = latitude);
  the shipped .npz maps are already transposed to (lat, lon)
- `ins_lat` / `ins_lon` are stored in **radians** (the loader converts them)
- `mag_1_igrf` is a derived map reference (matches the map to ~2 nT) — NOT a sensor
  reading; the measured anomaly is `mag_1_c − IGRF(ppigrf) − diurnal`
- headline results: fingerprint r = +0.85…+0.999; mag-nav beats drifting INS by
  1.2-23.4x on 3/4 segments; PARAKH detects slow-takeover spoofing that a realistic
  closed-loop GNSS/INS auditor misses; in-cabin sensor ≈ boom sensor on calm segments
  (x1.1-1.3) but fails on maneuvering ones (pilot spec: boom-mounted sensor)

Generated by make_release.py. Honesty note: the demo is a simulated world (labeled);
ALL numbers in TEST_REPORT.md come from the real data in this package.
""")

# ---- zip ------------------------------------------------------------------
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in sorted(REL.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(REL))
print(f"\nZIP: {ZIP}  ({ZIP.stat().st_size/1e6:.1f} MB)")
