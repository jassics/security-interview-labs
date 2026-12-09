# VM-01: Vulnerability prioritiser

**Book chapter:** 8 (Vol 2, scenarios 8.1 and 8.2) · **Level:** fresher to mid · **Time:** 25 to 30 minutes · **Language:** Python

Turn the answer to "which score do you trust?" into code. Implement `rank(findings, epss_threshold=0.1)` and `overdue(findings)` in `vuln_prioritiser.py`.

Each finding is a dict: `id`, `cvss` (0 to 10), `epss` (0 to 1 or `None`), `kev` (bool), `exposed` (bool, internet-facing), `age_days`.

**The rule (an exercise rule of mine, not a standard):**

| Tier | When | Example SLA (days) |
| --- | --- | --- |
| P0 | in KEV and exposed | 3 |
| P1 | in KEV, not exposed | 14 |
| P2 | not in KEV, exposed, and (EPSS at or above the threshold, or CVSS 9.0 or more) | 30 |
| P3 | EPSS at or above the threshold, or CVSS 7.0 or more | 60 |
| P4 | everything else | 90 |

Order inside a tier: higher EPSS first, then higher CVSS, then id. A missing EPSS counts as no signal. Raise `ValueError` for out-of-range scores, a bad threshold or duplicate ids. `overdue` returns the sorted ids whose `age_days` is above the SLA of their tier.

The SLAs and the 0.1 threshold are examples chosen for the exercise. FIRST does not publish an EPSS threshold, and CISA's own deadlines are set in its directives, not here.

```bash
IMPL=vuln_prioritiser pytest design_review/vm01_vuln_prioritiser    # your version
pytest design_review/vm01_vuln_prioritiser                          # reference solution
```

Talking point: why a CVSS 9.8 with EPSS 0.02 can rank below a CVSS 6.5 bug that is in KEV, and what your rule cannot see (reachability, compensating controls, a brand-new bug with no EPSS signal yet).
