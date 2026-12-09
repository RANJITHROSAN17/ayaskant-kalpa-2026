#!/usr/bin/env python3
"""Publish the documented synthetic benchmark data to the static lab."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[1] / 'pilot-console/assets/robustness-comparison.json'

def main():
    before = json.loads((ROOT / 'results/realtime/robustness-before-guard.json').read_text())
    after = json.loads((ROOT / 'results/realtime/robustness-synthetic.json').read_text())
    def key(row): return (row['case'], row['seed'])
    if sorted(map(key, before['cases'])) != sorted(map(key, after['cases'])):
        raise ValueError('before/after cases and seeds must match')
    if any('error' in row for row in before['cases'] + after['cases']):
        raise ValueError('benchmark contains failed cases')
    payload = {'status': 'synthetic_not_independent_validation',
               'warning': 'Guard chosen after inspecting these cases. Same route and seeds; not independent validation.',
               'before': before['cases'], 'after': after['cases']}
    OUT.write_text(json.dumps(payload, separators=(',', ':'), allow_nan=False) + '\n')
    (OUT.parent / 'robustness-summary.txt').write_text((ROOT / 'results/realtime/ROBUSTNESS_SYNTHETIC.md').read_text())
    print(f'Wrote {OUT}')

if __name__ == '__main__': main()
