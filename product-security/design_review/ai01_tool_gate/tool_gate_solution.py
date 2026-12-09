"""AI-01 reference solution: authorise an agent's tool call in code, outside the model."""


def _normalise(args):
    return tuple(sorted((k, repr(v)) for k, v in args.items()))


def authorize(call, ctx, policy, now, approvals):
    """Decide whether the agent may run `call` for the user in `ctx`.

    call:      {"tool": str, "args": dict, "influenced_by_untrusted": bool}
    ctx:       {"user": str, "tenant": str, "scopes": set}
    policy:    {tool: {"scope": str, "risk": "read"|"write"|"high", "args": set, "tenant_arg": str|None}}
    now:       a number (seconds)
    approvals: list of {"user", "tool", "args", "expires_at", "used"}; a used approval is marked in place
    Returns (allowed, reason).
    """
    tool = call.get("tool")
    rule = policy.get(tool)
    if rule is None:
        return False, "unknown_tool"
    if rule["scope"] not in ctx["scopes"]:
        return False, "missing_scope"  # the user's authority, not the agent's
    args = call.get("args", {})
    if set(args) - set(rule["args"]):
        return False, "unexpected_argument"
    tenant_arg = rule.get("tenant_arg")
    if tenant_arg and args.get(tenant_arg) != ctx["tenant"]:
        return False, "cross_tenant"

    needs_approval = rule["risk"] == "high" or (rule["risk"] == "write" and call.get("influenced_by_untrusted"))
    if not needs_approval:
        return True, "allowed"

    wanted = _normalise(args)
    for approval in approvals:
        if approval["user"] != ctx["user"] or approval["tool"] != tool:
            continue
        if _normalise(approval["args"]) != wanted:
            continue
        if approval.get("used"):
            return False, "approval_already_used"
        if now >= approval["expires_at"]:
            return False, "approval_expired"
        approval["used"] = True
        return True, "allowed_with_approval"
    return False, "approval_required"
