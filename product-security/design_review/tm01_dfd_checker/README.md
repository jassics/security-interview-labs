# TM-01: Data flow diagram checker

**Book chapter:** 9 (Vol 2, scenarios 9.1 and 9.2) · **Level:** mid · **Time:** 30 minutes · **Language:** Python

A threat model starts from a data flow diagram (DFD). Implement `check_dfd(dfd)` in `dfd_checker.py` as a first-pass check that finds the flows worth asking STRIDE questions about. Return a sorted list of unique `(flow_id, code)` tuples.

`dfd` is a dict:

```python
{
  "elements":   {"api": {"type": "process"}, "db": {"type": "store"}, "customer": {"type": "user"}},  # types: user, external, process, store
  "boundaries": {"internet": ["customer"], "backend": ["api", "db"]},                                 # trust zones
  "flows":      [{"id": "f1", "src": "customer", "dst": "api", "encrypted": True, "authenticated": True}],
}
```

| Code | When |
| --- | --- |
| `UNKNOWN_ELEMENT` | a flow names a source or destination that is not in `elements` (use id `"?"` if the flow has none) |
| `DIRECT_STORE_ACCESS` | a `user` or `external` element talks straight to a `store` (either direction) |
| `UNENCRYPTED_CROSSING` | the flow crosses between two different zones and `encrypted` is not true |
| `UNAUTHENTICATED_CROSSING` | the flow crosses zones and `authenticated` is not true |

An element that is in no boundary belongs to an untrusted default zone. Missing keys never crash the checker, and missing flags count as false.

```bash
IMPL=dfd_checker pytest design_review/tm01_dfd_checker    # your version
pytest design_review/tm01_dfd_checker                     # reference solution
```

Talking point: this finds where to look, not what is wrong. A checker cannot see that a flow is missing from the diagram, and a diagram can be wrong. Say what you would ask the team next (spoofing on a crossing, information disclosure on an unencrypted one, tampering on a direct store write).
