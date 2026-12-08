# 07 · Prior-art and comparison status

> **Status (8 Dec 2026):** This document replaces an earlier ranking-oriented comparison that contained unverified novelty, superiority, and build-window claims. The revised GPS-denied estimator has not been rerun on real flights. The old report used reference positions for IGRF correction and an incorrect `ppigrf` coordinate order; its metrics are archived, not current evidence. Do not quote old rankings or attack results as findings for the revised method. See [`../code/GPS_DENIED_VALIDATION.md`](../code/GPS_DENIED_VALIDATION.md).

## Current conclusion

**No Ayaskant-versus-state-of-the-art ranking is supportable from this checkout.** The project has a research question—whether magnetic-anomaly map matching can provide useful independent evidence for GNSS integrity—but neither a completed literature review nor valid revised-method real-flight results. There is no established “first,” “only,” “best,” or “ahead” claim.

The archived benchmark report and its provenance remain available for historical inspection:

- [`../code/results/TEST_REPORT.md`](../code/results/TEST_REPORT.md)
- [`../code/results/real_evidence.md`](../code/results/real_evidence.md)
- [`../PROVENANCE.md`](../PROVENANCE.md)

These artifacts describe an earlier pipeline and must not be presented as current GPS-denied results. Synthetic PoC behavior is separate again; it is not a flight-data benchmark.

## Literature context (not a head-to-head comparison)

Other teams have published magnetic-navigation flight demonstrations, and GNSS-integrity research includes multiple independent-sensor and multi-sensor approaches. The repository's evidence bank records candidate sources, but those citations have not been re-opened or independently verified in this audit. Treat them as reading leads:

- Q-CTRL magnetic-navigation flight trials: [arXiv:2504.08167](https://arxiv.org/abs/2504.08167).
- AMISS prior-art lead: [arXiv:2611.24893](https://arxiv.org/abs/2611.24893). Confirm the paper's current scope and publication status before describing its relation to Ayaskant.
- The repository's [`06-evidence-bank.md`](06-evidence-bank.md) lists additional sources and explicitly marks them for re-verification.

Even when metric names appear similar, results across different aircraft, routes, map products, sensor tiers, baselines, error definitions, and evaluation procedures are not directly comparable without a protocol-level analysis. Published MagNav results establish prior work by those authors; they do not validate Ayaskant.

## Requirements before making a comparison claim

1. Complete and document a reproducible literature search, including databases, search strings, date range, inclusion/exclusion decisions, and adjacent terms such as magnetic navigation, spoofing detection, multi-sensor integrity, and fault isolation.
2. Run the revised method on permitted real-flight data under the declared [GPS-denied protocol](../code/GPS_DENIED_VALIDATION.md). Report initialization assumptions, convergence, held-out splits, all failures, and uncertainty—not only selected segments.
3. Define the exact comparator, shared metric, threat model, sensor configuration, route/map conditions, and false-alarm budget. Mark non-matched published metrics as context rather than rankable results.
4. Separate software fault injection from RF testing and synthetic simulation from measured flight data.
5. Remove “first,” “only,” “best,” “beats,” and “state of the art” language unless the documented search and directly relevant evidence support a narrowly scoped, independently reviewable statement.
6. Keep all build-window statements tied to dated repository history, the official event rules, and a complete declaration. A plan or draft is not proof of when work was completed.

Until these gates are complete, describe Ayaskant as an **experimental research prototype exploring magnetic-map evidence for navigation integrity**, with revised real-flight validation pending.
