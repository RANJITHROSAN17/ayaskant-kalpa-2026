# Contributing

Ayaskant is a research prototype. Contributions should improve reproducibility,
measurement integrity, usability, or safety without overstating what has been
validated. Please distinguish synthetic demonstrations from measured results and
identify whether results came from the archived pipeline or the revised method.

## Before opening a change

1. Read `README.md`, `kalpa-ayaskant/code/GPS_DENIED_VALIDATION.md`, and
   `kalpa-ayaskant/LICENSE_COMPLIANCE.md`.
2. Keep raw flight recordings, credentials, private keys, and personal data out of
   commits. Check dataset terms before adding third-party assets or data.
3. Describe the method and expected behavior; include tests or reproducible steps.
4. Do not present archived metrics as validation of the revised GPS-denied method.

## Local checks

From the repository root:

```sh
python -m pip install -r kalpa-ayaskant/code/requirements.txt
python scripts/check_html.py
(cd kalpa-ayaskant/code && python -m unittest discover -s tests -v)
(cd ayaskant-poc-demo && node test-sim.js)
```

The real-flight evaluation requires separately obtained data. Its absence is not a
reason to substitute synthetic numbers or claim that the benchmark passed.

## Pull requests

Explain the problem, the change, and how it was checked. Call out any limitations,
new data dependencies, external license implications, or changed performance
claims. Small, focused pull requests are easier to review.
