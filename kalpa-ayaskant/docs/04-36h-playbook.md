> **Status (8 Dec 2026):** This is a forward-looking runbook for a proposed event window, not evidence that the work has occurred or that the schedule/rules are official. Keep past-tense completion claims out until supported by dated records.

# 04 · THE 36-HOUR PLAYBOOK — 16 Jan 10:00 IST → 17 Jan 22:00 IST

**Submit 30 minutes early. No late submissions exist. Target internal deadline: Sun 17:00 IST, hard submit 21:00.**

*Principles: (1) the new algorithm is the only "build"; everything else is assembly. (2) Experiments are sacred — features don't touch that block. (3) Sleep is a weapon: hour 30 with 5 h of sleep beats hour 30 on fumes. (4) Every artifact is drafted already; you are refreshing numbers, not facing blank pages.*

---

## PHASE 0 · PRE-KICKOFF (by Fri 15 Jan)

- [ ] `git tag pre-kickoff` — everything infra frozen.
- [ ] `10-declaration-ai-disclosure.md` complete inventory.
- [ ] Cold-start test: fresh checkout → `python run_baselines.py` works unattended.
- [ ] Meals prepped, workspace cleared, calendar blocked 16–17 Jan, phone on DND.
- [ ] Sleep 8 h Friday night. **Non-negotiable.**

## HOUR-BY-HOUR

### Sat 16 Jan

| Time (IST) | Block | Work | Exit criterion |
|---|---|---|---|
| 10:00–10:45 | **Kickoff read** | Watch/read the challenge statement release. Map it to V1–V4 (strategy §2). Confirm deliverable formats. | Written scope line in repo `SCOPE.md` |
| 10:45–11:00 | **Commit** | Git tag `kickoff`; log exact statement wording (quote it in write-up). | Tag exists |
| 11:00–14:00 | **T1: PARAKH core** | Windowed NIS test, χ² thresholds, channel plumbing (tickets from tech-design §10). Unit tests on synthetic disagreements. | Tests green; synthetic spoof detected |
| 14:00–14:30 | *Break + eat* | Walk outside. Eyes off screen. | — |
| 14:30–17:30 | **T2: slow faults + isolation** | CUSUM detector; O-gated fault classification (GNSS-fault vs map-fault); hysteresis recovery. | Drift spoof detected ≤ N min, classified correctly |
| 17:30–18:00 | *Buffer/fix* | Whatever broke. | Pipeline runs end-to-end on dev flight |
| 18:00–21:00 | **T3+T4a: first campaign** | Protection levels wired; run attack suite on dev flight; first results tables + figures. | `results/` populated; first honest numbers |
| 21:00–22:00 | *Dinner + decision* | Review numbers vs rubric. Decide final claim set (write 5 claims max). | Claim list = `claims.md` |
| 22:00–01:00 | **T4b: full campaign** | Held-out flights × all attacks × all baselines. Long runs queued in background. Save raw outputs. | Complete results matrix |
| 01:00–01:30 | **Shutdown** | Commit everything. Notes for morning: top 3 open issues. | Repo clean |
| 01:30–07:00 | **SLEEP (5.5 h)** | Seriously. Video quality and clarity scores live here. | — |

### Sun 17 Jan

| Time (IST) | Block | Work | Exit criterion |
|---|---|---|---|
| 07:00–07:30 | Wake + review | Read `claims.md` + overnight results with coffee. Fix nothing yet. | — |
| 07:30–09:30 | **T5: demo + footage** | Demo scenario: clean flight → spoof injection (show GPS track flying away) → PARAKH alarm (show timestamp) → held position. Screen-record the run; capture the money shot. | 3–5 usable clips |
| 09:30–11:00 | **T5b: video edit** | Cut 3-min video per `09-demo-video-script.md`. Titles crisp, numbers legible, audio clean. Watch it twice at 1.25×. | Video ≤ 3:00 locked |
| 11:00–12:00 | *Break + walk* | Narrate the deck once outside. | — |
| 12:00–15:00 | **T6a: write-up** | Fill `07-writeup-skeleton.md` with final numbers. ≤1000 words hard. Read aloud — cut anything that stumbles. Honesty section intact. | Final PDF/DOC ready |
| 15:00–16:30 | **T6b: deck** | 10 slides max per `08-deck-outline.md`. One diagram, two results figures, no clip art. | Deck locked |
| 16:30–17:30 | **Honesty audit** | Every number in every artifact traced to `results/` or evidence bank. Declaration refreshed ("built in 36h" list). AI disclosure final. Claims-vs-evidence table checked. | Zero unsourced numbers |
| 17:30–18:30 | **Repo packaging** | README with reproduce instructions (one command), LICENSE, clean tree, tag `submission`, LFS or zip per rules. | Stranger can run it |
| 18:30–19:00 | *Buffer* | — | — |
| 19:00–20:00 | **Full dry submit** | Upload EVERYTHING to Unstop as if final. Download what you uploaded, open it. | Submission verified |
| 20:00–21:00 | **FINAL SUBMIT** | Click submit before 21:00 IST (deadline is 22:00). Screenshot confirmation. | ✅ Done |
| 21:00+ | Collapse | You built a navigation system in 36 hours. Sleep. | — |

## DECISION RULES (write on a sticky note)

1. **If PARAKH works but numbers are weaker than hoped** → report them as-is, move the story to detection performance + honesty. Never inflate. "Honesty of claims" is 10% and poisons the other 90%.
2. **If the drift-spoof detector won't tune** → ship the static/jam detection + explicitly state the slow-ramp limitation and the CUSUM design that addresses it. Partial truth > fake completeness.
3. **If a held-out flight looks bad** → report all flights, explain the bad one via observability metric (that's what O(t) is for), keep it in the appendix. Cherry-picking is discoverable and fatal.
4. **If video capture fails** → screen-record raw footage anyway and cut a rougher video; a demo with real numbers beats polish without evidence.
5. **If time runs short** → cut in this order: extra attacks → additional figures → demo polish → deck polish. Never cut: honesty audit, write-up, results matrix, video.
6. **Feature freeze after Sat 21:00.** Everything after is evidence + story.

## HEALTH LOGISTICS (part of the plan, not optional)

- Pre-made food, 2 L water on desk, real dinner at 21:00 and breakfast at 07:00.
- 5.5 h sleep block 01:30–07:00. One 20-min nap allowed Sunday if needed (before editing, not during).
- DND mode; no social media during experiment block; check organizer announcements only at kickoff and before submit (schedule updates happen "on this page").
- If stuck > 30 min on any bug: write it down, switch tasks, return with fresh eyes at the next break.

## FINALS PREP (23–24 Jan) — light plan, start after submission

- 3 finalists per track present **live to the jury on Sat 23 Jan**; Grand final Sun 24.
- Prepare: 8-min version of the deck + 5-min Q&A drill. Q&A bank = every question in `05-venture-case.md` §7 + tech-design §9 limitations (juries test honesty).
- If live demo is allowed: bring the recorded video as backup; live-run the demo script from `09-demo-video-script.md`.
