> **Template only (8 Dec 2026):** The narrated claims and visuals below are placeholders, not a description of a completed demo or validated result. The current browser PoC is synthetic; do not show it as real-flight evidence. Replace each claim with verified, correctly labeled evidence before recording.

# 09 · DEMO VIDEO SCRIPT — 3:00 max (submission deliverable)

*Format: 1920×1080, 30 fps, screen-recorded demo + voiceover + on-screen captions. Judges watch dozens — the first 15 seconds decide attention. Every number spoken must match the write-up.*

---

## STORYBOARD

### 0:00–0:20 · HOOK — "the sky is lying"
- **Visual**: real footage/photo of aircraft at Delhi airport + headline card: *"623 GPS-spoofing incidents in Delhi airspace in 60 days"* (parliament figure). Cut to GPS map glitching.
- **VO**: "In January and February of this year, airlines reported six hundred and twenty-three GPS-spoofing incidents over Delhi alone. The regulator told pilots to report them manually — because receivers can't tell when they're being lied to. The FAA says it plainly: RAIM does not protect against spoofing."
- **Caption**: source line (Lok Sabha / DGCA SoP / FAA).

### 0:20–0:50 · THE IDEA
- **Visual**: animated 20 s: aircraft, three channels lighting up (GNSS / Magnetic / INS) → PARAKH box cross-checking arrows both ways.
- **VO**: "We built Ayaskant. It runs a second navigator — one that can't be spoofed from the ground: magnetic-anomaly navigation, matching Earth's own magnetic fingerprint against public maps. Then PARAKH, our integrity monitor, cross-checks the two in both directions. When GPS and the magnetic field disagree, one of them is lying — and PARAKH figures out which."
- **Caption**: "Two-way integrity monitoring — our contribution (extends AMISS, Stanford 2026, to real data + GNSS faults)".

### 0:50–2:10 · THE DEMO (the money shot — screen recording of the real run)
- **Visual**: the demo app: map with true track + GPS track + Ayaskant track; live error plot; integrity banner.
  - 0:50–1:15: **clean flight** — all tracks overlap. "40 hours of real flight data from the US Air Force/MIT open dataset — survey-grade magnetometers, real INS, GPS ground truth."
  - 1:15–1:35: **spoof attack begins** (button/slider): GPS track starts drifting; GPS-only error curve explodes. "Now we spoof GPS the way it happens in the real world — slowly, so classic receivers never notice."
  - 1:35–1:55: **alarm** — PARAKH banner flips red at t=[X]: "Detected. CUSUM caught the ramp in [E5] minutes. The poisoned GPS measurements are excluded."
  - 1:55–2:10: **held** — Ayaskant track stays on truth while GPS track is far away; final error callout "[E3]% of distance travelled". "The aircraft keeps a bounded, honest position — and a protection level it can actually trust."
- **VO**: live narration over the recording; captions carry the numbers.

### 2:10–2:35 · EVIDENCE IN 3 CARDS
- **Visual**: 3 stacked result cards (from write-up table): accuracy [E2]% vs INS [E1]% · detection [E4]/[E5] at [E6] false alarms/h · coverage [E7]% under the protection level.
- **VO**: "Real flights. Held-out evaluation. One metric convention — percent of distance — the same one Q-CTRL uses for its world-record flights. We don't claim certified; we claim honest."

### 2:35–2:55 · WHY IT MATTERS + THE ASK
- **Visual**: market strip ($1.35B→$4.83B, India 35.3% CAGR) + pilot strip (sensor kit → UAV trial → provisional patent, 90 days).
- **VO**: "This is the trust layer for Indian navigation — software, sensor-agnostic, ready for a UAV pilot. Give us the Venture Lab's five lakh rupees and ninety days, and we fly it on an Indian drone."

### 2:55–3:00 · CLOSE
- **Visual**: title card + repo link + "Built in 36 hours · pre-kickoff work declared".
- **VO**: "Ayaskant. Navigation that tells the truth."

## PRODUCTION NOTES

- **Captions always on** — many judges watch muted. Numbers on screen ≥ 40 pt.
- Voiceover: calm, one idea per sentence; record in a quiet room, phone mic at 20 cm is fine; remove ums in edit.
- Edit in CapCut/DaVinci/iMovie — whatever you know. Export H.264 1080p, ≤ 3:00 hard limit (organizers enforce).
- **The money shot must be a real recording of the submitted code running** — if a judge asks "was this scripted?", the answer is no, and the repo proves it.
- Backup: keep a raw 5-min unedited recording (transparency asset for the finals).
- If voice recording fails: captions-only video with music-free background still works. Content > polish.

## FINAL CHECKLIST (before upload)

- [ ] ≤ 3:00 exactly (check the file, not the timeline)
- [ ] Every spoken number matches `results/` and the write-up
- [ ] Sources credited on screen (Lok Sabha/DGCA/FAA/Zenodo)
- [ ] Limitation line present ("research prototype, not certified")
- [ ] File size within Unstop limit; plays end-to-end after export
