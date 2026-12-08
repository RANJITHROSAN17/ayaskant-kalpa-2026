# PROJECT AYASKANT — Kalpa 2026 War Room

**Track 1 · Navigation Without GPS** · Solo contestant · Target: Grand Prize + Track Win + "Best Use of Evidence" + "Best Venture Potential"

> **Ayaskant** (आयस्कान्त, Sanskrit: *lodestone*) — navigation that survives when the sky lies.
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

GPS spoofing is now a daily Indian aviation problem (2,354 airline incidents since Nov 2023; DGCA emergency SoP Nov 2025). Existing receivers **cannot detect it** — FAA: *"RAIM does not protect against GNSS spoofing."* We built **Ayaskant**, a navigation supervisor that runs a magnetic-anomaly navigator in parallel with GNSS/INS and cross-checks them — **PARAKH**, two-way integrity monitoring. When GPS lies, the channels disagree; we detect it in seconds, isolate the fault, drop the poisoned measurements, and hold position with Earth's own magnetic field — while reporting honest protection levels so the pilot/autopilot knows how much to trust itself. Validated on real US Air Force/MIT open flight data (40 h, Ottawa), benchmarked honestly against INS drift.

## WHY THIS WINS (the bet, in 5 lines)

1. **Rubric-shaped**: every judging line has a designed answer (see `docs/01-strategy.md`).
2. **Evidence over hype**: real flights, public maps, transparent metrics (% of distance — the same convention Q-CTRL uses), no simulation theater.
3. **Fresh novelty with the frontier mapped**: AMISS (Stanford, Nov 2026) covers map faults on synthetic data; nobody covers *GNSS-spoofing detection via magnetic cross-check* on real data. We cite AMISS and extend it. Honesty is a weapon.
4. **India-rooted to the bone**: DGCA incidents, iDEX problem statements, GSI aeromagnetic data, NavIC resilience — this is India's own PNT-resilience gap. (Special award material.)
5. **Solo-feasible by design**: everything before kickoff is infrastructure; the 36 h is spent only on PARAKH + evidence + story.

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
