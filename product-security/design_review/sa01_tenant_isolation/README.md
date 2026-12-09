# SA-01: Tenant isolation, fix the leak

**Book chapter:** 10 (Vol 2, scenario 10.1) and 3 (BOLA) · **Level:** mid to senior · **Time:** 25 to 30 minutes · **Language:** Python

> This exercise contains intentionally vulnerable code (`tenant_store.py`). Never deploy it.

`tenant_store.py` is a tiny multi-tenant document service. It authenticates the token, then forgets which tenant the caller belongs to. Your job, in order:

1. Read the file and write down every cross-tenant problem you can see (four operations leak, one overwrites).
2. Run the tests against it and watch them fail: `IMPL=tenant_store pytest design_review/sa01_tenant_isolation`
3. Fix `tenant_store.py` so the tests pass. Derive the tenant from the token on every call; never take it from the caller.
4. Compare with `tenant_store_solution.py`.

The tests are the "two-tenant test" from the chapter: one fixture with two tenants, the same operations tried across the boundary, and a check that "not found" looks the same for a missing id and another tenant's id (so the response does not confirm that the id exists).

```bash
IMPL=tenant_store pytest design_review/sa01_tenant_isolation     # your version (fails at first)
pytest design_review/sa01_tenant_isolation                       # reference solution
```

Talking points: why the tenant must come from the credential and not from the request body; why the key should include the tenant; what you would add in a real system (a database-level tenant filter such as row-level security, per-tenant keys, rate limits per tenant, and the same test run against every endpoint).
