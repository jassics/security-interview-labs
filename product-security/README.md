# Product Security Labs

Runnable exercises for the **Product Security Interview Playbook** (Vol 1: Fundamentals, Vol 2: Scenarios, Spot-the-Vuln and Coding Round). Chapter numbers in the book match the exercise numbers here.

> **Warning: this folder contains intentionally vulnerable code.**
> Every `*_vulnerable.*` / `Vulnerable*.java` file exists to be read, broken in a test and fixed.
> Never deploy it, never import it into a real project, and expect code scanners to flag it.
> The tests only touch temporary files and harmless marker functions. No exploit here does anything outside its own test run.

## How each exercise works

Each exercise folder has the same shape:

| File | Purpose |
| --- | --- |
| `README.md` | The scenario, hints, what an interviewer listens for, the fix explained, and the same bug in other languages |
| `*_vulnerable.*` | The code you are asked to review |
| `*_fixed.*` | One reasonable fix |
| test / check file | Proves the exploit works on the vulnerable version and fails on the fixed one |

Suggested way to practise: read only the vulnerable file, write down every issue you can find, then open the README hints, then run the tests.

## Exercises in this pilot

| ID | Language | Bug | CWE | Book chapter |
| --- | --- | --- | --- | --- |
| SV-01 | Python | Insecure deserialization of a session cookie | CWE-502 | 2, 4 |
| SV-02 | Python | OS command injection via `shell=True` | CWE-78 | 2, 4 |
| SV-03 | Java | Path traversal in a file download | CWE-22 | 2, 3, 4 |
| SV-04 | Java | XML external entity (XXE) | CWE-611 | 2, 4 |
| SV-05 | JavaScript | Prototype pollution in a deep merge | CWE-1321 | 2, 4 |
| SV-06 | Python | Broken object-level authorization and mass assignment | CWE-639, CWE-915 | 3 |
| CF-01 | Python | Build an IAM policy linter | none | 5 |
| CF-02 | Python | Build a Kubernetes pod spec linter | none | 6 |
| CF-03 | Python | Build a CI workflow auditor | none | 7 |
| VM-01 | Python | Build a vulnerability prioritiser (KEV, EPSS, CVSS, exposure) | none | 8 |
| TM-01 | Python | Build a data flow diagram checker for threat modeling | none | 9 |
| SA-01 | Python | Fix a multi-tenant leak (BOLA across tenants) | CWE-639 | 3, 10 |
| AI-01 | Python | Build an agent tool-call gate (scopes, tenant, single-use approvals) | none | 11 |
| CR-01 | Python | Coding round, tier 1: brute-force login detector | none | 12 |
| DS-01 to DS-08 | Python | Warm-ups in LeetCode and HackerEarth style: hash set, stack, string parsing, top K, intervals, sliding window, graph and cycles, binary search | none | 12 |

See `config_review/README.md` for CF-01 to CF-03 and `design_review/README.md` for VM-01, TM-01, SA-01 and AI-01. See `coding_round/README.md` for the coding round material and `coding_round/platform_templates/` for judge-style input templates.

## Running

Requirements: Python 3.11+, JDK 17+ (21 recommended), Node.js 18+.

```bash
cd product-security
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

make test          # everything
make test-python   # SV-01, SV-02, SV-06, CF-01 to CF-03, VM-01, TM-01, SA-01, AI-01, CR-01, DS-01 to DS-08
make test-java     # SV-03, SV-04
make test-js       # SV-05
```

To practise a coding-round problem, implement it in the stub file named in that problem's README and run the tests against your file:

```bash
IMPL=bruteforce_detector pytest coding_round/tier1_bruteforce_detector
```

## Related repositories

- [security-study-plan](https://github.com/jassics/security-study-plan): domain-by-domain study checklists
- [security-interview-questions](https://github.com/jassics/security-interview-questions): conceptual and scenario question banks

This folder adds the part those two do not cover: code you can run, break and fix.
