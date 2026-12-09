# Design and process exercises (VM-01, TM-01, SA-01, AI-01)

Small, dependency-free exercises for the Vol 2 chapters on vulnerability management, threat modeling, security architecture and AI in product security. Each one has a stub (or, for SA-01, a vulnerable file) to work on, tests, and a reference solution.

| ID | What you do | Book chapter |
| --- | --- | --- |
| VM-01 | Build a prioritiser that ranks findings by KEV, exposure, EPSS and CVSS | 8 |
| TM-01 | Build a first-pass data flow diagram checker | 9 |
| SA-01 | Fix a multi-tenant document service that leaks across tenants | 3, 10 |
| AI-01 | Build the gate that decides whether an agent may run a tool call | 11 |

```bash
IMPL=vuln_prioritiser pytest design_review/vm01_vuln_prioritiser    # your version
pytest design_review                                                # reference solutions
```

These are teaching exercises. The rules in them (tiers, SLAs, thresholds, policy shapes) are examples chosen for practice; each README says so. Use real tools and your own policy in practice, and know what yours would miss.
