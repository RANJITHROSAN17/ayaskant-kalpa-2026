# Demo video shot list — maximum 3 minutes

**Production note:** Draft only. Use a local runnable build; show the actual output, not a mocked result. Verify event submission rules and timing. Prominently label synthetic and recorded-data checks. Do not imply the pre-kickoff prototype was built during the event.

| Time | Screen / action | Narration |
|---|---|---|
| 0:00–0:20 | Overview, problem and safety label | “GPS can be jammed or spoofed. Inertial estimates drift. We investigate magnetic maps as another reference, not a certified replacement.” |
| 0:20–0:55 | Guided concept demo; start walkthrough or jamming scenario | “This browser animation is synthetic and idealised. Watch simulated GPS, magnetic and motion estimates diverge; the monitor may degrade or withhold a source.” |
| 0:55–1:25 | Terminal: run the README synthetic benchmark; show generated Markdown | “This is the causal Python test, separate from the browser toy. In this constructed 5 nT case, the endpoint is 153.2 metres versus 227.7 for simulated INS. The 20 nT case shows no endpoint improvement.” |
| 1:25–1:55 | Open recorded-flight integration report | “Recorded flight segments exercise the pipeline, but the INS may use GPS and reference independence is unknown. The three navigator p95 discrepancies are slightly worse than recorded INS. This is not GPS-denied flight validation.” |
| 1:55–2:25 | Show input boundary and guard in `src/realtime.py` | “The navigator uses current and past samples after an initial fix; the guard is an uncalibrated heuristic, not a safety guarantee.” |
| 2:25–2:50 | Show pilot and compliance documents | “Our next step is a permissioned, independently referenced, GPS-free inertial evaluation with a research partner. No customer, aircraft deployment or certification is claimed.” |
| 2:50–3:00 | Show attribution and pre-kickoff disclosure | “Flight dataset and software sources are credited; pre-kickoff work and AI assistance are declared.” |

**Rehearsal:** benchmark takes ~24 s in the development sandbox, plus setup; measure on the actual presentation machine. If runtime exceeds the slot, pre-run it and show the generated file and command, labeling it as a prior run. Do not claim unmeasured live execution.
