# LICENSE & COMPLIANCE — dataset rights (read before redistributing anything)

*Status after the external audit's challenge (2026-12-08). Verdict: USE IS SOUND;
RAW-FILE REDISTRIBUTION REMOVED; written clarification recommended before
commercial/prize-sensitive use.*

## The two documents (both real — the audit was right)

1. **LICENSE.md** (Zenodo record): "created by the Department of the Air Force under
   17 U.S.C. 105 ... may be reproduced, copied, modified, and used to create derivative
   works, without restriction and is in the public domain." (US Government work.)
2. **DATA_SHARING_AGREEMENT.md** (access agreement): a limited, personal,
   **non-transferable** license to use the data for non-profit research, non-profit
   education, or government purposes, with conditions on publishing derived results.

These answer different questions: (1) copyright status; (2) contractual access terms.
Section 105 does not settle (2). The conservative reading: **we may use and publish
derived results (with citation) for research/education; we may NOT transfer the raw
files to third parties.**

## What we therefore do (policy of this project)

| Activity | Status | Why |
|---|---|---|
| Use the data for research/evaluation | ✅ permitted | DSA: non-profit research/education |
| Publish derived results, figures, numbers | ✅ permitted | DSA: derived-results conditions met — citation included everywhere |
| Publish flight tracks in the flight-deck visualizer | ✅ derived data | equivalent to figures; citation included |
| **Redistribute raw/trimmed flight files in the ZIP** | ❌ **REMOVED** | "non-transferable" license; users now fetch directly from Zenodo |
| Prize-bearing hackathon submission | ⚠️ likely fine (research/education, non-profit intent) | **written clarification requested — see draft below** |
| Future commercial use (venture) | ⚠️ requires fresh license/clarification | do before any paid product ships |

The release package therefore ships **`get_data.py`** — one command downloads the
flights directly from Zenodo (each user accepts the agreement at the source) and
converts them to the pipeline's working format. Maps are separate (MIT license via
MagNav.jl — redistribution fine).

## Draft email to the dataset administrators (send before the finals)

> Subject: Clarification request — use of DAF-MIT AIA Open Flight Data in a
> non-profit research hackathon and its derived results
>
> Dear DAF-MIT AIA dataset administrators,
> We are researchers using the DAF-MIT AIA Open Flight Data (Zenodo
> doi:10.5281/zenodo.4271803) strictly for non-profit magnetic-navigation research.
> We publish derived results and figures with the required citation, and we do not
> redistribute the raw data files. We are submitting this research to a non-profit
> educational hackathon (Kalpa 2026) which may confer prizes, and we may later seek
> non-profit research funding based on the results. Could you confirm whether this
> usage falls within the Data Sharing Agreement's non-profit research/education
> purposes, and whether publishing derived benchmark results is permitted as we do?
> Thank you.

**Update this file when a reply lands.** Until then, the language used publicly is:
"US Government work (public domain per LICENSE.md), used under its Data Sharing
Agreement for non-profit research; raw files are not redistributed."

## Required citation (present in every artifact)

`[DataSet Name] provided by the United States Air Force pursuant to Cooperative
Agreement Number FA8750-19-2-1000 - Flt1002/1003/1007/2001_train (2020-2021)`
