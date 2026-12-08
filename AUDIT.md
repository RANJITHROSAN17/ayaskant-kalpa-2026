# Repository audit — Ayaskant / Kalpa 2026

**Audit snapshot:** 8 Dec 2026 · **Branch:** `arena/3b2cc43f-ayaskant-kalpa-2026`

This is a repository-based engineering and submission-readiness review, not an external legal opinion, independent literature review, real-flight validation, or prediction of hackathon judging. “Verified” below means checked in this checkout only.

## Executive summary

Ayaskant has a compelling, easy-to-understand research question and unusually candid project documentation: a synthetic interactive PoC, several linked browser experiences, an archived benchmark report, source code, data-provenance/compliance material, and an explicit GPS-denied validation protocol. The README is already strong at explaining what is a demo versus what is evidence.

**The largest blocker is scientific, not cosmetic:** the checked-in flight report predates the revised GPS-denied estimator and is explicitly archived. Five unit tests cover the revised IGRF wrapper/estimator interface, but the revised pipeline has not been rerun on the real flights in this checkout. Do not use archived figures as current GPS-denied results. Raw flight files are absent, and no real-data benchmark was run in this audit.

Planning and comparison documents also contained absolute rank/novelty language, unverified market assertions, and future build-window statements. The most visible unsupported rankings have been removed or relabeled; strategy, evidence-bank, dashboard, and submission material now carries stronger draft/verification warnings. Further primary-source verification is still needed before public use.

## Repository map and hygiene

```text
.github/                       CI, bug/feature issue forms, PR template
README.md                      project overview, browser links, evidence status
index.html / hub.html           Pages entry and frontend hub
ayaskant-poc-demo/              synthetic demo and Node behavior tests
ayaskant-flightdeck/            archived benchmark visualization and data
ayaskant-comparison.html        historical comparison page (now unranked/caveated)
kalpa-ayaskant/dashboard.html   planning dashboard with event/rubric caveats
kalpa-ayaskant/code/            Python evaluation, tests, archived results, maps
kalpa-ayaskant/docs/            strategy, technical notes, evidence, submissions
LICENSE / LICENSE_COMPLIANCE.md project notice and third-party/data terms
PROVENANCE.md                   artifact-to-code provenance notes
make_release.py                 tracked-file convenience ZIP builder
CONTRIBUTING.md / SECURITY.md   contribution and responsible-use guidance
```

- The initial inventory had **112 tracked files**. It included **20 loose AppleDouble `__MACOSX/._*` files** plus another **20 sidecar entries inside two dataset-documentation ZIPs**. The loose files and nested archive entries were removed; these artifacts are now ignored.
- Largest assets include map archives, the generated Flight Deck data JS, and data/documentation archives. They can be legitimate project assets; avoid adding raw flight recordings or generated release bundles to Git.
- `.gitignore` now covers Python environments/caches, common front-end build output, local `.env*` configuration, raw flight recordings/HDF5 files, and macOS metadata. `.env.example` remains explicitly allowlisted if a safe template becomes useful.
- A simple repository-wide secret-pattern scan found no apparent committed credentials. This is not equivalent to a dedicated secret scanner or a complete security review.
- No `Dockerfile`, front-end package manifest, `.env.example`, or dedicated front-end lint setup was added: the current browser deliverables are static files with no package dependencies, and the Python project does not use environment configuration. Adding those would add ceremony without solving a present need.

## README and visitor experience

**Strengths:** clear positioning, direct links to the PoC, hub, Flight Deck, comparison, and dashboard; beginner setup steps; a useful architecture sketch; explicit archived-results warning; safety/data-rights limits; and a meaningful explanation of abstention/unknown behavior. The README states honestly that public source cannot be made technically uncopyable.

**Remaining opportunities:** add genuine, current screenshots only after capturing/reviewing them; complete visual/screen-reader/keyboard testing in real browsers; keep the repository tree and dated status current; and avoid presenting the dashboard as a confirmed competition schedule. No screenshots, awards, or video were fabricated for this audit.

## Quality, reproducibility, and security checks

| Check | Result |
|---|---|
| GPS-denied estimator unit suite | **5 passed** using the project virtualenv (`python -m unittest discover -s tests -v` from `kalpa-ayaskant/code`) |
| Synthetic PoC behavior suite | **Passed** (`node test-sim.js`); covers nominal, slow/static spoof, jamming, map fault, sensor tier, and determinism scenarios |
| Python compilation | **Passed** for the release builder and code/test modules |
| Static HTML checks | `scripts/check_html.py` validates all six primary pages for one H1, duplicate IDs, local references, labeled inputs, image alt attributes, and accessible canvas names |
| Release builder | Created a 19.51 MB ZIP from 92 remaining indexed files; archive check found no `.h5`, raw-flight paths, AppleDouble entries, or `.env` files |
| Real-flight end-to-end benchmark | **Not run**: raw flight data is absent; this audit does not validate revised real-world performance |
| Secret scan | Basic pattern scan only; no apparent secrets found |

A GitHub Actions workflow now runs the Python unit suite, dependency-free static HTML/local-reference checks, and synthetic Node tests for pushes and pull requests. It does **not** run the real-data benchmark, which requires separately obtained data. There is no browser automation, full accessibility suite, dependency lockfile, or automated third-party license validation; these are reasonable follow-up items, not reasons to add unnecessary infrastructure before the core evidence rerun.

`make_release.py` only packages files known to Git, excludes raw flights/HDF5 and common secret filename patterns, and writes to ignored `dist/`. It is a convenience, not a license grant or a method of protecting publicly readable source. Review third-party terms before sharing any generated archive.

## Claims and hackathon-readiness audit

### Improved in this pass

- The comparison page no longer calls Ayaskant “#1/#2 in the world,” claims no published system has done the work, or labels competitors “beaten.” It now presents legacy figures as unranked context, notes cross-study comparability limits, and points to the pending revised evaluation.
- The dashboard now labels event dates/rubric/market items as planning assumptions that require official-source confirmation; build-window completion and pilot readiness are not asserted.
- Strategy, venture, evidence-bank, playbook, and submission-template docs now distinguish hypotheses/templates from completed or verified facts. The evidence bank's former checkmarks were changed to “cited; reverify.” The write-up no longer contains a ready-to-copy false past-tense 36-hour completion statement.
- Contributor guidance, a responsible-use/security policy, issue and pull-request templates, and basic CI were added.

### Still needs human/source review

1. **Rerun the revised pipeline on licensed real flights** and archive commands, environment, convergence diagnostics, split definitions, metrics, and failure cases. The current five tests validate limited estimator mechanics, not end-to-end GPS-denied performance.
2. **Reconcile every surviving historical number** in README, old results, dashboard, Flight Deck, strategy, and submission drafts with its exact source/report and mark it historical wherever shown. Do not silently overwrite archived results; preserve provenance and label new runs separately.
3. **Verify competition rules, dates, rubric, eligibility, and registration status** from current organizer sources before using them. The dashboard's January schedule and draft weights are not established by this repository audit.
4. **Recheck market and incident claims** using primary sources and dated citations. Forecasts are not customer demand, traction, or a serviceable-market calculation. No customer interview, partner commitment, or pilot evidence was found in the checkout.
5. **Do a documented prior-art review** before any “first,” “only,” “unique,” or superiority statement. The current notes themselves acknowledge incomplete coverage; the revised method has no real-flight results yet.
6. **Review redistribution terms** for every map, flight-derived artifact, paper figure, and bundled third-party dataset document. The release tool excludes raw flight data but cannot determine whether all remaining files may be redistributed.

## Missing-file triage

| Item | Decision |
|---|---|
| `CONTRIBUTING.md` | Added; gives safe data, evidence, test, and PR expectations. |
| `SECURITY.md` | Added; research/safety scope and private-reporting route. |
| CI workflow | Added for the existing Python/Node checks. |
| Issue / PR templates | Added to encourage reproducible reports and evidence/rights review. |
| Screenshots folder | Not created; no truthful current screenshots were supplied/captured. |
| Changelog | Deferred; it would be useful once releases/versions are maintained, but current priority is the evidence rerun. |
| `.env.example` | Not needed; no environment-based configuration exists. |
| Docker / container setup | Not needed for a static Pages site and small Python research runner; it would not solve data licensing or validation. |
| Front-end package/lint configuration | Not needed for the dependency-free static pages; consider browser tests when the UI changes materially. |
| Real benchmark artifact | Outstanding blocker: requires licensed source data and a successful revised-method run. |

## Static HTML review

Reviewed the six project-owned pages: `index.html`, `hub.html`, `ayaskant-comparison.html`, `ayaskant-poc-demo/index.html`, `ayaskant-flightdeck/index.html`, and `kalpa-ayaskant/dashboard.html`.

### Findings addressed

- The two full-screen demos hid overflow and had no small-screen layout, so controls/content could be clipped on phones and short viewports. Added scrollable responsive layouts and stacked chart/control regions.
- The Flight Deck segment selectors were clickable `<div>` elements rather than keyboard-operable buttons. They are now buttons with pressed-state semantics; 3D dragging uses pointer events for touch and mouse.
- The demos lacked accessible names for canvases and labels/pressed states for some controls. Added skip links, visible keyboard focus, explicit range labels, group names, selected-state ARIA, and status/event announcements.
- Initial autoplay now respects `prefers-reduced-motion`; playback controls announce their current action. Global Space shortcuts no longer override activation when focus is on an interactive element.
- Replaced HTML-string insertion in the demo event feeds with DOM/text APIs. This removes unnecessary markup injection sinks in data-driven display code.
- Made dashboard/comparison tables horizontally scrollable with keyboard-focusable named regions; added responsive sizing and semantic headings/metadata.
- Added an “All experiences” route from the standalone demos, comparison page, and dashboard, and changed README demo links to direct GitHub Pages URLs. GitHub `blob/.../*.html` URLs expose source; they are not the deployed UI.
- Flight Deck labels now consistently identify its tracks and detection values as an archived legacy replay, not revised-method validation.
- Added `scripts/check_html.py` and included it in CI. It checks duplicate IDs, local file/fragment references, one page-level H1, input labels, image alt attributes, and accessible names for canvases.

### Limits of this review

No graphical browser engine or assistive technology was available in this environment, so these changes were statically checked, not visually verified at device widths or exercised with an actual screen reader. CSS contrast ratios, layout quality across browsers, touch interactions, and dynamic ARIA announcements still need manual browser/accessibility QA. The HTML checker is a smoke test, not a conformance validator or security scanner.

## Readiness score (engineering assessment, not a judging prediction)

| Dimension | Score | Why |
|---|---:|---|
| Problem framing and differentiation potential | 7/10 | Memorable GNSS/MagNav integrity question; novelty remains a hypothesis, not established priority. |
| Visitor/demo experience | 8/10 | Several directly linked browser experiences and a synthetic interactive walkthrough; no polished captured screenshots/video in the repo. |
| Evidence validity for the revised method | 2/10 | Good candid protocol and limited unit tests, but no real-data rerun; old metrics are unusable as revised-method evidence. |
| Reproducibility and engineering hygiene | 6/10 | Setup, provenance, tests, data handling, CI, and release builder are present; real-data rerun and fuller browser/dependency checks remain. |
| Claim discipline and safety | 8/10 | Strong README caveats and clearer rankings/market/build-window disclaimers; legacy claims still need a line-by-line source audit. |
| **Overall readiness today** | **5/10** | Strong framing and demo, but the evidence blocker and unverified competition/market details dominate readiness. |

## Prioritized next steps

**P0 — evidence:** obtain the permitted flight files; run the revised pipeline on declared held-out data; preserve the exact command/configuration and convergence logs; update report and README only after checks pass. If it fails, report failure and revise the method rather than retaining old headlines.

**P1 — truth and provenance:** perform a source-by-source claim audit, update the historical/revised metric boundary in all frontends, verify official event details, and document the novelty search and market assumptions with access dates.

**P2 — judging polish:** capture genuine demo screenshots, add a short accessible walkthrough/video if desired, and have a reviewer unfamiliar with the project follow the README from the landing page through tests.

**P3 — robustness:** add a small browser smoke/accessibility test if front-end changes become frequent; pin or lock dependencies after confirming compatible environments; consider a changelog when versioned releases begin.
