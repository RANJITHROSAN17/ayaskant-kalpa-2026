# PROJECT AYASKANT — Kalpa 2026 War Room

**Track 1 · Navigation Without GPS** · Solo contestant · Target: Grand Prize + Track Win + "Best Use of Evidence" + "Best Venture Potential"

> **Evidence status (8 Dec 2026):** the concept demo is synthetic. The committed real-flight report is an archived legacy run: its IGRF correction used reference positions and its ppigrf coordinates were passed in the wrong order. A GPS-denied-after-initial-fix estimator and tests are now in development; no revised real-data results have been verified yet. See `code/GPS_DENIED_VALIDATION.md`.

> **Ayaskant** (आयस्कान्त, Sanskrit: *lodestone*) — a research direction for navigation when the sky lies.
> A spoofing-resilient navigation supervisor fusing GNSS + INS + magnetic-anomaly map-matching,
> built around **PARAKH** (परख, *to assay*): two-way integrity monitoring that detects GPS
> spoofing/jamming in real time and keeps a truthful position when satellites are compromised.

---

## STATUS BOARD

| Date (2026–27) | Milestone | Status |
|---|---|---|
| Mon 7 Dec 2026 | War room live, strategy locked | ✅ |
| by Sun 13 Dec | **Register on Unstop** ([link](https://unstop.com/hackathons/kalpa-2026-deep-tech-hackathon-kairos-creative-1829531)) | ⬜ ACTION #1 |
| Sun 3 Jan 2027 | All data downloaded, baselines reproduce | ⬜ |
| **Thu 7 Jan 2027** | **REGISTRATION CLOSES (23:59 IST — hard deadline)** | 🔴 |
| Mon 11 Jan | Track briefs published → adapt scope | ⬜ |
| Tue 12 Jan | Teams final (we are solo — fine) | ⬜ |
| Sat 9–10 Jan | Dry-run build weekend (4 h mini end-to-end) | ⬜ |
| Fri 15 Jan | **Freeze & tag `pre-kickoff`** + declaration finalized | ⬜ |
| **Sat 16 Jan, 10:00 IST** | **KICKOFF — challenge statement live, 36 h clock starts** | 🔴 |
| **Sun 17 Jan, 22:00 IST** | **SUBMISSION DEADLINE** (no late entries) | 🔴 |
| Sat 23 Jan | Track finals — live presentation | ⬜ |
| Sun 24 Jan | Grand final | ⬜ |
| Wed 27 Jan | Results | ⬜ |

## THE 60-SECOND PITCH

Ayaskant explores a navigation supervisor that pairs magnetic-anomaly map matching with GNSS/INS and uses **PARAKH** to monitor disagreement and choose a degraded mode. The interactive PoC illustrates the behavior in a synthetic world. The earlier real-flight report is not valid evidence of end-to-end GPS-denied operation: its IGRF preprocessing used reference coordinates and the ppigrf coordinate order was wrong. We are correcting the evaluation to use one declared initial fix, then only INS/MagNav estimates for navigation. Until that pipeline is rerun on the licensed flights and passes its convergence checks, describe performance claims as unverified. The idea addresses a real resilience problem; it is not yet a flight-ready navigation system.

## WHY THIS COULD BE COMPETITIVE — conditional on validation

1. **Rubric-aware**: the plan maps to likely judging dimensions (see `docs/01-strategy.md`); confirm against the official challenge brief when it is released.
2. **A falsifiable evidence plan**: public flight data, stated metrics, held-outs, and explicit non-convergence reporting. The legacy results are archived and must not be used as GPS-denied proof.
3. **A focused research question**: magnetic map matching as independent evidence for GNSS/INS integrity may be a useful niche. The prior-art scan is not proof of “first”; narrow novelty claims and verify them before submission.
4. **India-relevant problem framing**: connect GNSS resilience to Indian aviation/UAV needs, with sources checked and limitations stated.
5. **Build-window compliance**: pre-kickoff research and code must be declared exactly; do not imply the current prototype was built entirely during the 36-hour window.

## REPO MAP

```
ayaskant-poc-demo/            ← ⭐ INTERACTIVE DEMO: double-click index.html (no install)
kalpa-ayaskant/
├── README.md                 ← you are here
├── docs/
│   ├── 01-strategy.md        ← rubric mapping, moat, competitive plan
│   ├── 02-prep-plan.md       ← 6-week × 20 h plan (7 Dec → 15 Jan)
│   ├── 03-technical-design.md← system architecture, algorithms, honest limits
│   ├── 04-36h-playbook.md    ← hour-by-hour build + submit plan
│   ├── 05-venture-case.md    ← market, pilots, IP, Venture Lab ask
│   ├── 06-evidence-bank.md   ← every number we quote + citation
│   └── submission/
│       ├── 07-writeup-skeleton.md   (≤1000 words, pre-framed)
│       ├── 08-deck-outline.md       (10 slides, exact titles)
│       ├── 09-demo-video-script.md  (3-min storyboard)
│       └── 10-declaration-ai-disclosure.md
└── code/                     ← pre-kickoff infrastructure (DECLARED)
    ├── README.md             ← setup + data download
    ├── requirements.txt
    ├── src/                  ← data, ins, compensation, magnav, spoofing, metrics…
    └── run_baselines.py / run_experiments.py
```

## THIS WEEK (do in order)

- [ ] **1. Register on Unstop** → the link above. Takes 5 minutes, unlocks everything. (Deadline 7 Jan, but do it today.)
- [ ] 2. `cd code && cat README.md` — install Python env, start the two big downloads **tonight** (EMAG2v3 is 4.5 GB; Zenodo flights are ~280 MB).
- [ ] 3. Skim `docs/01-strategy.md` (15 min) so you know *why* each task exists.
- [ ] 4. Start `docs/02-prep-plan.md` Week 0 tasks.
- [ ] 5. (Optional) Read the two anchor papers: Q-CTRL flight trials (arXiv 2504.08167) and AMISS (arXiv 2611.24893) — 1 h total, and you'll speak the field's language.

## RULES CHEAT-SHEET (from the organizers)

- Build starts at kickoff. **Prior research, papers, public data, open-source tools = allowed.**
- **Anything made before kickoff must be declared** → `docs/submission/10-declaration-ai-disclosure.md` tracks this from day one.
- AI tools allowed — describe how you used them (template ready).
- Submit by Sun 17 Jan 22:00 IST: **≤1000-word write-up + ≤3-min demo video + code/models + ≤10-slide deck**. No late submissions.
- Honesty of claims = 10% of the score. Overstating counts *against* us. Our limitation list is a feature.

## DECISION LOG

| # | Decision | Rationale |
|---|---|---|
| D1 | Track 1 (Navigation Without GPS) | Best evidence base + demo power + least crowded; verifiable metrics |
| D2 | Solo team | Zero coordination overhead; all prep is solo-executable |
| D3 | UVP = **spoofing detection via two-way integrity** (not just "mag-nav works") | Brief literally says "jammed **or spoofed**"; FAA confirms RAIM can't; AMISS leaves it open |
| D4 | Evidence on DAF-MIT open flight data (Ottawa) | Real flights, public domain, benchmark convention established |
| D5 | Pre-kickoff = infrastructure only; PARAKH core built in the 36 h | Maximizes "built in 36 h" score while staying fully declarable |
| D6 | Project name Ayaskant / method name PARAKH | India-rooted, memorable, trademarkable; see strategy doc |
