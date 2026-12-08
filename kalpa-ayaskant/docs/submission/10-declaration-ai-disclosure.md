> **Template only (8 Dec 2026):** This draft inventory is not a completed or verified declaration. Update it from repository history and actual records; do not reuse the proposed timeline statement as a fact. Competition rules and deadlines must be confirmed from the organizer.

# 10 · DECLARATION & AI-USE DISCLOSURE (submission deliverable — maintain from day one)

*Rules require: "Anything made before kickoff must be declared" and "AI tools are allowed, describe how you used them." Honesty of claims = 10% of judging, and overstated claims count against us. This document is our shield — keep it current every week, finalize on 15 Jan, refresh during the 36 h.*

---

## PART A — PRE-KICKOFF DECLARATION (freeze at `git tag pre-kickoff`, 15 Jan 2027)

### A.1 Timeline statement (use in write-up §1)

> All work described below was completed **before kickoff (16 Jan 2027, 10:00 IST)** and is declared as pre-kickoff work under the competition rules. The **PARAKH integrity algorithm's implementation, its experimental evaluation under the spoofing threat model, the demo, the write-up, the deck, and the video were produced inside the 36-hour build window.**

### A.2 Inventory (fill exact dates as you go)

| Artifact | Built pre-kickoff? | Notes / date |
|---|---|---|
| Literature review (Q-CTRL, AMISS, MIT challenge, FAA guide, market reports) | YES | weeks of Dec 2026 — prior research (explicitly allowed) |
| Public data acquisition (DAF-MIT Zenodo dataset, EMAG2v3, WMM2025) | YES | public data (explicitly allowed) |
| Open-source tooling (Python stack, ppigrf, MagNav.jl reference) | YES | open-source tools (explicitly allowed) |
| `code/src/data.py`, `ins.py`, `compensation.py`, `magnav.py`, `metrics.py` (baselines) | YES | baseline infrastructure for prior-art comparison |
| `code/src/spoofing.py` (attack simulation), `observability.py` | YES | threat-model harness |
| `code/src/killtests.py` + `run_killtests.py` (kill-test harness A/B/C) | YES | exploratory feasibility tooling (validates the premise before the build) |
| `code/specs/PARAKH_spec.md` (algorithm design document) | YES | **design** pre-kickoff (organizers encourage planning "the IP it could create") |
| Throwaway PARAKH pseudocode on synthetic data | YES | exploratory prototype; NOT submitted code |
| **PARAKH implementation (`integrity.py` final version)** | **NO — built in window** | kickoff hours 11:00–17:30, 16 Jan |
| **Full attack evaluation campaign + results tables** | **NO — built in window** | kickoff hours 18:00–01:00 |
| **Demo app final scenario + video** | **NO — built in window** | 17 Jan morning |
| **Write-up, deck, final submission package** | **NO — built in window** | 17 Jan afternoon |

### A.3 Prior-art declarations
- Tolles-Lawson compensation, EKF map-matching, INS mechanization = established published methods (declared as baselines, cited).
- AMISS (arXiv:2611.24893) and Q-CTRL (arXiv:2504.08167) = cited prior art we extend, not ours.
- MIT MagNav.jl = reference implementation; our baselines are independent Python unless otherwise credited in code headers.

### A.4 Data licensing compliance
- DAF-MIT AIA dataset: **US Government work, public domain (17 U.S.C. 105)** per the
  dataset's LICENSE.md ("may be reproduced, copied, modified, and used to create
  derivative works, without restriction"); the access Data Sharing Agreement is
  complied with and the required attribution retained:
  `[DataSet Name] provided by the United States Air Force pursuant to Cooperative
  Agreement Number FA8750-19-2-1000 – [dates used]`.
- NOAA NCEI products (EMAG2v3, WMM2025) public-domain/US-Government works — cited per their guidance.
- SGL/MagNav.jl Ottawa maps: MIT License (MIT Lincoln Laboratory) + SGL compilation credit.
- No confidential lab or employer data used. Own work only. ✓

## PART B — AI-TOOL USAGE DISCLOSURE (rules require describing it)

### B.1 Statement (adapt to reality — then paste into write-up §7)

> **AI tools used**: Claude (Anthropic, via Arena.ai) assisted with (1) literature search and summarization; (2) planning and task decomposition; (3) code scaffolding and drafting of baseline modules; (4) editorial passes on write-up/deck text. **Not used for**: fabricating results, generating data, or producing any claim that was not independently verified. The team member designed the PARAKH algorithm, reviewed every line of submitted code, ran every experiment, and validates every number against the raw outputs in `results/`. All experimental results are reproducible from the submitted repository on the public dataset.

### B.2 AI-assistance log (fill weekly — one line each; this backs the statement above)

| Date | What AI assisted with | Human verification done |
|---|---|---|
| 7 Dec 2026 | Strategy/plan drafting, literature search | plans reviewed & edited |
| (weekly) | | |
| 16–17 Jan | code scaffolding, editorial | line-by-line review + reruns |

## PART C — HONESTY AUDIT CHECKLIST (run at 17:00 on Sun 17 Jan)

- [ ] Every number in write-up/deck/video traces to `results/*.csv` or `06-evidence-bank.md`.
- [ ] No claim uses "first ever" / "unbreakable" / "military-grade" / "production-ready" — except the one scoped claim "first *two-way* GNSS↔MagNav integrity evaluation on real flight data", which is hedged to our knowledge ("to our knowledge, after a November 2026 literature scan").
- [ ] Simulation vs real-data results are labeled distinctly in every artifact.
- [ ] Limitations section present in write-up AND one limitations line in the deck.
- [ ] Pre-kickoff inventory (Part A) complete and consistent with git history (tags tell the truth).
- [ ] AI disclosure (Part B) present in the write-up.
- [ ] "Built in 36 h" list (Part A.2) is accurate — nothing claimed as window-work that wasn't.
