# Compliance and disclosure register

## Pre-kickoff work

As of this repository state (9 December 2026), the navigator, simulations, website, exploratory dataset checks, benchmarks, documents and plans were developed **before kickoff**. The user described a January 2027 event; its dates and rules must be confirmed with the organiser. No work here is claimed to have been built during a 36-hour event. Preserve the actual pre-event commit and record contributors, timestamps, changes and third-party materials for any subsequent sprint work.

| Sprint item | When / contributor | Evidence / commit | Status |
|---|---|---|---|
| 36-hour additions | To be completed during event | To be recorded | Not yet claimed |
| Kickoff challenge wording / rules | Organiser confirmation needed | Link or official document | Pending |

## AI use

Arena.ai Agent Mode was used before kickoff to assist with research, code, tests, documentation, generated website imagery and review. The AI-generated landing image is labeled as illustrative. Human participants remain responsible for correctness, legal compliance, third-party terms and final submission; they must independently review outputs. This is a high-level disclosure based on the work visible in this session—not a complete time log. Add exact tool, date, task, prompts/materials and human verification during the sprint as required by the organisers. Do not claim AI-generated imagery or code as independently verified research evidence.

## Data, software and legal boundaries

- DAF–MIT AIA Open Flight Data for Magnetic Navigation Research, v3, Gnadt et al., https://doi.org/10.5281/zenodo.12723700; accompanying paper https://doi.org/10.48550/arXiv.2007.12158. Flight data provided by the United States Air Force pursuant to Cooperative Agreement FA8750-19-2-1000; used 9 December 2026. Raw files are not included in Git.
- The release includes a public-domain notice and a data-sharing agreement with restricted purposes, redistribution and derived-result publication conditions. The user has stated that this dataset may be used; this is not a verified provider approval or legal determination. Obtain written clarification for hackathon/prizes, cloud processing, public derived results and any commercial use. If the agreement applies, give the provider a copy or link to published results. Do not redistribute raw files without a lawful basis. See [dataset compliance note](../kalpa-ayaskant/LICENSE_COMPLIANCE.md).
- The checked-in Ottawa magnetic maps have separate provenance and rights; verify each source and any onward-use restrictions before redistribution or deployment. Avoid implying that the flight-data licence automatically covers maps.
- [`requirements.txt`](../kalpa-ayaskant/code/requirements.txt), [Leaflet notice](../pilot-console/vendor/leaflet/) and repository dependencies carry their own licences. The original project [licence](../LICENSE) grants limited review permission; it is not an open-source licence. Independently check all third-party terms and asset attribution before distribution.
- No confidential lab, employer, or customer data is intentionally included. Participants must verify this before submission. Do not upload confidential material into public repositories or AI tools.

## Declaration checklist

- [ ] Confirm official track wording, submission limits, dates and all organiser rules.
- [ ] Declare pre-kickoff files, research, maps, tools and AI assistance; distinguish sprint changes by commit.
- [ ] Confirm dataset access, commercial/prize terms and derived-results publication notification.
- [ ] Verify third-party code, model, map and image attribution and licences.
- [ ] Replace placeholders in submission drafts only with confirmed facts.

## Judging map (weights supplied by the requester; verify with organiser)

| Criterion | Evidence location | Remaining gap |
|---|---|---|
| Unique value, 25% | README thesis and research document | Comparative value is a hypothesis; prior art exists. |
| Technical depth, 25% | Reproducible synthetic cases and recorded-flight checks | Independent GNSS-free flight evaluation, ablations and calibration are incomplete. |
| Commercial potential, 25% | Venture pilot, cost sensitivity and milestones | No validated customers, pricing or unit costs. |
| Honesty, 10% | Claim-to-evidence matrix and disclosure | Dataset terms and input provenance need confirmation. |
| 36-hour build/pilot readiness, 10% | Pre-kickoff declaration and sprint log template | No in-event build or operational pilot is claimed. |
| Clarity, 5% | 60-second README and submission drafts | Jury feedback and official submission rules still needed. |
