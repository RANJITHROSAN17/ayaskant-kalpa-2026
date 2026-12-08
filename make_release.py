#!/usr/bin/env python3
"""Build a safe source/demo bundle from the files tracked by Git.

The bundle is written to dist/ayaskant-kalpa-2026.zip (dist/ is git-ignored).
Raw DAF-MIT flight files are intentionally excluded; users fetch them themselves
from the dataset source under the access terms described in LICENSE_COMPLIANCE.md.
This script does not download data, delete directories, or include untracked files.
"""
from __future__ import annotations

import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ARCHIVE = DIST / "ayaskant-kalpa-2026.zip"

# Exclude user secrets and licensed source flight files even if a future developer
# accidentally adds them to Git. The dataset policy also requires human review.
SENSITIVE_NAMES = {".env", ".env.local", ".env.production", "id_rsa", "id_ed25519"}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}

RELEASE_README = """# Ayaskant project bundle

This bundle contains the static project pages, research code, documentation, and
tracked map/result artifacts. Raw USAF/MIT flight recordings are intentionally not
included; review `kalpa-ayaskant/LICENSE_COMPLIANCE.md` and fetch data directly from
the official source if you are entitled to use it.

## Explore

- `index.html` redirects to the interactive concept PoC (synthetic data).
- `hub.html` links to all front-end experiences.
- `ayaskant-flightdeck/` is an archived visualization of the legacy benchmark.

## Reproduce the revised evaluation

The checked-in report is an archived legacy run and is not proof of GPS-denied
end-to-end navigation. Read `kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md` first.
The revised runner assumes one initial fix and reports an IGRF/MagNav convergence
gate. Install the requirements, fetch the data under its terms, then run:

    cd kalpa-ayaskant/code
    python -m pip install -r requirements.txt
    python get_data.py
    python run_full_test_suite.py

Do not cite archived numbers as results of the revised method. This is a research
prototype, not certified or operational navigation software.

Project-authored materials are subject to the repository `LICENSE`; third-party
materials and data retain their own terms.
"""


def tracked_files() -> list[Path]:
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    paths = [Path(item.decode("utf-8")) for item in raw.split(b"\0") if item]
    return sorted(paths, key=lambda path: path.as_posix())


def should_exclude(path: Path) -> bool:
    parts = set(path.parts)
    name = path.name.lower()
    return (
        "__MACOSX" in parts
        or path.name.startswith("._")
        or ".git" in parts
        or any(part in {".venv", "node_modules", "__pycache__"} for part in parts)
        or "flights" in parts and "data" in parts
        or name.startswith(".env")
        or name in SENSITIVE_NAMES
        or path.suffix.lower() in SENSITIVE_SUFFIXES
        or path.suffix.lower() == ".h5"
    )


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []
    excluded: list[Path] = []
    for rel_path in tracked_files():
        source = ROOT / rel_path
        if should_exclude(rel_path) or not source.is_file():
            excluded.append(rel_path)
            continue
        # Guard against symlink/path escapes before writing an archive member.
        if not source.resolve().is_relative_to(ROOT):
            raise RuntimeError(f"refusing to package path outside repository: {rel_path}")
        files.append(rel_path)

    if not files:
        raise SystemExit("No tracked files found; commit/stage project files before bundling.")

    with zipfile.ZipFile(ARCHIVE, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        bundle.writestr("RELEASE_README.md", RELEASE_README)
        for rel_path in files:
            bundle.write(ROOT / rel_path, rel_path.as_posix())

    size_mb = ARCHIVE.stat().st_size / 1_000_000
    print(f"Created {ARCHIVE.relative_to(ROOT)}: {len(files)} tracked files, {size_mb:.2f} MB")
    print(f"Excluded {len(excluded)} paths (including raw flights, if present).")
    print("Review LICENSE_COMPLIANCE.md before sharing the bundle.")


if __name__ == "__main__":
    main()
