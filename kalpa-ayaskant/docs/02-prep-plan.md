# 02 · SIX-WEEK PREP PLAN — 7 Dec 2026 → 15 Jan 2027

**Budget**: ~20 h/week (≈120 h total). **Rule**: every week ends with a tangible artifact. Prep = infrastructure + knowledge + story. **The new algorithm (PARAKH) is NOT built here** — it is designed here and built at kickoff (see `10-declaration-ai-disclosure.md`).

> Suggested rhythm (solo): 2 weekday evenings × 2 h + 1 weekend block × 5–6 h + 2 × 1 h micro-sessions (reading/commute). Protect the weekend block — it's where artifacts get finished.

---

## WEEK 0 · 7–13 Dec — MOBILIZE (20 h)

**Goal: registered, data downloading, environment alive.**

- [ ] **Register on Unstop** (0.5 h) — [Kalpa 2026](https://unstop.com/hackathons/kalpa-2026-deep-tech-hackathon-kairos-creative-1829531). Save the confirmation. (Do this FIRST — deadline is 7 Jan but don't gamble.)
- [ ] **Start big downloads tonight** (1 h active, runs in background):
  - DAF-MIT flight data (Zenodo v3): `Flt1002_train.h5`, `Flt1007_train.h5`, `Flt2001_train.h5` + datasheet + readmes → ~280 MB. Accept the Data Sharing Agreement (non-profit research use — we're compliant; cite per their terms).
  - EMAG2v3 ASCII grid (NOAA NCEI, doi:10.7289/V5H70CVX) → 4.5 GB.
  - WMM2025 coefficients + `ppigrf` pip package (core-field model).
- [ ] **Environment** (2 h): Python 3.11 venv, `pip install -r code/requirements.txt`; verify `code/run_baselines.py --help` runs. Optional: Julia + MagNav.jl as reference implementation (install only if Python path stalls).
- [ ] **Read** (5 h): Q-CTRL flight-trial paper (arXiv 2504.08167) → our benchmark convention; AMISS (arXiv 2611.24893) → the frontier we extend; FAA GNSS Interference Resource Guide (Dec 2025) → threat taxonomy + the RAIM quote.
- [ ] **Open the evidence bank** (`06-evidence-bank.md`) and paste any number you plan to quote with its link. Discipline starts now.
- [ ] **Data license audit** (1 h): confirm DAF-MIT terms allow our use + required citation string; note in declaration doc.

**Done when**: registration confirmed; both datasets downloaded & checksummed; venv runs; 3 papers annotated. **+ KILL-TEST A** (see `00-worth-assessment.md`): anomaly–map correlation > 0.5 on Flt1002. If it fails after debugging the pipeline → STOP and reassess before spending more hours.

## WEEK 1 · 14–20 Dec — FIRST SIGNAL (20 h) — **gated by kill-tests A/B/C**

**Goal: see a magnetic anomaly correlate with position on real data.**
*(Kill-test schedule: A must pass by end of Week 0. B runs end of Week 1–2 (slow-ramp spoof: does the mag auditor beat the INS auditor?). C runs Week 2 (stinger vs in-cabin channels = sensor-tier check). If B fails → reframe to "integrity + availability layer". If C fails >10× → pilot becomes boom-sensor-only, adjust venture claims. Details + pass criteria in `00-worth-assessment.md`.)*

- [ ] `data.py`: load Flt1002 → tidy DataFrame; plot flight track over Ottawa; plot stinger vs in-cabin TMI.
- [ ] Core-field removal: WMM2025 via `ppigrf` at (lat, lon, alt, date) → anomaly series. Sanity: anomaly std >> diurnal drift.
- [ ] `compensation.py`: fit Tolles-Lawson on calibration segments (target: in-cabin residual std ≪ uncompensated; report the number).
- [ ] `ins.py`: integrate NED velocity → position; measure pure-INS drift growth on a 100 km flight (this is the baseline we must beat — get its final error in % of distance).
- [ ] **First map-matching prototype**: batch correlation of measured anomaly vs map along candidate offsets → first "% of distance" number. Any plausible number (0.1–1%) is a win this week.
- [ ] Weekly log entry in `06-evidence-bank.md` (numbers table).

**Done when**: one plot shows measured anomaly tracking the map under the true track; INS drift number recorded; first map-match error recorded. ⚠️ If map correlation is weak → check altitude/continuation handling before panicking (see technical-design §5).

## WEEK 2 · 21–27 Dec — THE FILTER (20 h)

**Goal: a real MagNav solution across multiple flights.**

- [ ] `magnav.py`: EKF map-matching filter (state: position, velocity, biases; measurement: anomaly innovation with local map-gradient model). Tune process/measurement noise on ONE development flight only.
- [ ] Evaluate on **held-out flights** (e.g., dev = Flt1002, eval = Flt1007, Flt2001) — this separation is our rigor story. Never tune on eval.
- [ ] `metrics.py`: % of distance, CEP50/95, error-vs-time curves. Target: **5–10× lower final error than velocity-aided INS** (Q-CTRL reports 11–46×; matching the low end on public maps is credible and strong).
- [ ] `observability.py` v1: map gradient-energy metric along route → "mag-nav availability" zones. (Feeds PARAKH thresholds later; also a venture feature.)
- [ ] Tag `baselines-v1`. Freeze baseline code (it's declared pre-kickoff; do not extend it after this).

**Done when**: results table (3 flights × INS vs MagNav) in the evidence bank; eval protocol written in 5 lines (for the write-up).

## WEEK 3 · 28 Dec – 3 Jan — THE THREAT MODEL (20 h)

**Goal: attacks simulated, PARAKH fully designed on paper.**

- [ ] `spoofing.py`: measurement-level attacks per FAA taxonomy — (a) jamming = dropout window, (b) static offset spoof, (c) slow drift/takeover spoof, (d) time jump; plus map-fault injection for the mag channel. ⚠️ **Simulation only — no RF transmission** (legal + rules: nothing radiated, ever).
- [ ] Attack validation: show GPS/INS solution diverges under attack while truth is known. Record "how bad is the damage without us" numbers (the drama of the demo).
- [ ] **PARAKH design spec** (6–8 h, the most important pre-kickoff document): exact test statistics, windows, thresholds, fault-classification logic, protection-level formulas, expected behavior per attack type. Write `code/specs/PARAKH_spec.md` — at kickoff, implementing this spec IS the 36 h build.
- [ ] Sketch throwaway pseudocode on synthetic data to de-risk the spec (declared as exploration; shipped code is written fresh at kickoff).

**Done when**: attack suite runs on real flights; PARAKH spec reviewed line-by-line against the rubric; you can explain the method aloud in 90 seconds.

## WEEK 4 · 4–10 Jan — DRESS REHEARSAL (20 h)

**Goal: registration closed, story drafted, dry run done.**

- [ ] 🔴 **Register by Thu 7 Jan, 23:59 IST** (if not already). Double-accept on Unstop. No exceptions, no extensions.
- [ ] Draft **write-up skeleton** (fill every section with real current numbers; it will be refreshed at kickoff) + **deck outline** + **video storyboard**. Story before polish.
- [ ] Demo app shell (`demo/`): map + flight track + "spoof attack" slider + error curves. Static Plotly HTML is enough for the video.
- [ ] **Sat 9–10 Jan: DRY RUN** (4 h): from clean checkout → run baselines → run attack sim → produce one figure → write 200 words. Time it. This exposes every plumbing bug while it's still cheap. Fix everything.
- [ ] AI-usage log started (what AI assisted with this week — see declaration template).

**Done when**: all three submission skeletons exist with real content; dry-run completed and timed; environment reproducible from `code/README.md` alone.

## WEEK 5 · 11–15 Jan — ADAPT & FREEZE (15 h + rest)

**Goal: adapt to the real brief, freeze pre-kickoff work, arrive fresh.**

- [ ] **Mon 11 Jan**: track briefs published → re-read `01-strategy.md` §2/§8; adjust; update playbook hour 1.
- [ ] **Tue 12 Jan**: teams final (solo — nothing to do; note it in declaration).
- [ ] Refresh story with any brief-specific language (mirror their words in the write-up's first paragraph — judges notice).
- [ ] Final PARAKH spec pass + write kickoff "implementation tickets" (each ticket = one function, 1–3 h of work, ordered).
- [ ] **Fri 15 Jan**: git tag `pre-kickoff` → finalize `10-declaration-ai-disclosure.md` (complete inventory of pre-kickoff artifacts). Prepare meals, charge everything, clear the calendar for 16–17 Jan. Sleep 8 h.
- [ ] Rehearse: demo script aloud once (10 min), deck's first 60 seconds aloud (the hook).

**Done when**: `pre-kickoff` tag exists; declaration complete; you are *rested* — that's a competitive advantage on hour 30.

---

## WEEKLY SCORECARD (copy into your notes each Sunday)

```
Week __  (date range)
Hours spent: __   Artifact finished: __
Numbers added to evidence bank: __
Biggest risk this week: __     Mitigation: __
Confidence in 36-h plan (1-10): __   Why: __
```

## MICRO-HABITS (they compound)

1. **Every number gets a source** in `06-evidence-bank.md` the day you first use it.
2. **One figure per week** that could go in the deck. By Jan 15 you should have 4–5, and the deck writes itself.
3. **Say it out loud once a week** — 90-second explanation to an imaginary jury. Clarity is 5% of the score and 50% of the finals.
4. **Never edit baseline code after 27 Dec** (Week 2 freeze). New ideas go into PARAKH specs, not into drifting infrastructure.
