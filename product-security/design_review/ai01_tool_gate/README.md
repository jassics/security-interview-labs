# AI-01: Agent tool-call gate

**Book chapter:** 11 (Vol 2, scenarios 11.2 to 11.4) · **Level:** senior · **Time:** 35 to 40 minutes · **Language:** Python

An agent can be steered by text it reads, so the decision to run a tool must be made in application code, with the user's authority, outside the model. Implement `authorize(call, ctx, policy, now, approvals)` in `tool_gate.py`. It returns `(allowed, reason)`.

Checks, in this order (the first failure wins):

| Reason | When |
| --- | --- |
| `unknown_tool` | the tool is not in the policy |
| `missing_scope` | the user's `scopes` do not include the tool's `scope` |
| `unexpected_argument` | the call has an argument the policy does not list |
| `cross_tenant` | the policy names a `tenant_arg` and the call's value is missing or is not the user's tenant |
| `approval_required` | the tool is `high` risk, or `write` risk and `influenced_by_untrusted` is true, and no approval matches the same user, tool and exact arguments |
| `approval_expired` | the matching approval's `expires_at` is at or before `now` |
| `approval_already_used` | the matching approval was used already |
| `allowed_with_approval` | a valid approval matched; mark it `used` |
| `allowed` | no approval needed and all checks passed |

Approvals are single-use, bound to the user, the tool and the exact arguments, and they expire. `now` is passed in so the code does not read the clock.

```bash
IMPL=tool_gate pytest design_review/ai01_tool_gate    # your version
pytest design_review/ai01_tool_gate                   # reference solution
```

The policy shape and the order of checks are this exercise's design, drawn from the least-privilege and approval guidance in the OWASP AI Agent Security and MCP Security cheat sheets, not a standard format. Talking points: why `missing_scope` is checked with the user's scopes and not the agent's; what the gate cannot do (it does not know whether the arguments are sensible, and a user can approve a bad call, so show the approver the exact arguments); where logging belongs.
