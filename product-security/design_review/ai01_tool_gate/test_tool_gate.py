import importlib
import os

import pytest

impl = importlib.import_module(os.environ.get("IMPL", "tool_gate_solution"))
authorize = impl.authorize

POLICY = {
    "search_docs": {"scope": "docs:read", "risk": "read", "args": {"tenant", "query"}, "tenant_arg": "tenant"},
    "create_ticket": {"scope": "tickets:write", "risk": "write", "args": {"tenant", "title"}, "tenant_arg": "tenant"},
    "send_email": {"scope": "mail:send", "risk": "high", "args": {"to", "body"}, "tenant_arg": None},
}
CTX = {"user": "alice", "tenant": "acme", "scopes": {"docs:read", "tickets:write", "mail:send"}}


def call(tool, args, untrusted=False):
    return {"tool": tool, "args": args, "influenced_by_untrusted": untrusted}


def test_read_call_with_scope_is_allowed():
    assert authorize(call("search_docs", {"tenant": "acme", "query": "q"}), CTX, POLICY, 100, []) == (True, "allowed")


def test_unknown_tool_is_denied():
    assert authorize(call("delete_everything", {}), CTX, POLICY, 100, []) == (False, "unknown_tool")


def test_missing_scope_denies_even_if_the_agent_could_do_it():
    ctx = dict(CTX, scopes={"docs:read"})
    assert authorize(call("create_ticket", {"tenant": "acme", "title": "t"}), ctx, POLICY, 100, []) == (False, "missing_scope")


def test_extra_argument_is_denied():
    c = call("search_docs", {"tenant": "acme", "query": "q", "admin": True})
    assert authorize(c, CTX, POLICY, 100, []) == (False, "unexpected_argument")


def test_cross_tenant_argument_is_denied():
    c = call("search_docs", {"tenant": "globex", "query": "q"})
    assert authorize(c, CTX, POLICY, 100, []) == (False, "cross_tenant")


def test_missing_tenant_argument_is_denied():
    assert authorize(call("search_docs", {"query": "q"}), CTX, POLICY, 100, []) == (False, "cross_tenant")


def test_write_without_untrusted_influence_needs_no_approval():
    assert authorize(call("create_ticket", {"tenant": "acme", "title": "t"}), CTX, POLICY, 100, []) == (True, "allowed")


def test_write_influenced_by_untrusted_content_needs_approval():
    c = call("create_ticket", {"tenant": "acme", "title": "t"}, untrusted=True)
    assert authorize(c, CTX, POLICY, 100, []) == (False, "approval_required")


def test_high_risk_needs_approval():
    c = call("send_email", {"to": "x@example.com", "body": "hi"})
    assert authorize(c, CTX, POLICY, 100, []) == (False, "approval_required")


def approval(**kw):
    base = {"user": "alice", "tool": "send_email", "args": {"to": "x@example.com", "body": "hi"}, "expires_at": 200}
    base.update(kw)
    return base


def test_matching_approval_allows_once():
    approvals = [approval()]
    c = call("send_email", {"to": "x@example.com", "body": "hi"})
    assert authorize(c, CTX, POLICY, 100, approvals) == (True, "allowed_with_approval")
    assert authorize(c, CTX, POLICY, 101, approvals) == (False, "approval_already_used")


def test_approval_for_other_parameters_does_not_transfer():
    approvals = [approval(args={"to": "x@example.com", "body": "hi"})]
    c = call("send_email", {"to": "attacker@example.net", "body": "hi"})
    assert authorize(c, CTX, POLICY, 100, approvals) == (False, "approval_required")


def test_approval_for_another_user_or_tool_does_not_apply():
    c = call("send_email", {"to": "x@example.com", "body": "hi"})
    assert authorize(c, CTX, POLICY, 100, [approval(user="bob")]) == (False, "approval_required")
    assert authorize(c, CTX, POLICY, 100, [approval(tool="create_ticket")]) == (False, "approval_required")


def test_expired_approval_is_denied_at_the_expiry_time():
    c = call("send_email", {"to": "x@example.com", "body": "hi"})
    assert authorize(c, CTX, POLICY, 200, [approval()]) == (False, "approval_expired")
    assert authorize(c, CTX, POLICY, 199, [approval()]) == (True, "allowed_with_approval")


def test_scope_is_checked_before_approval():
    ctx = dict(CTX, scopes=set())
    c = call("send_email", {"to": "x@example.com", "body": "hi"})
    assert authorize(c, ctx, POLICY, 100, [approval()]) == (False, "missing_scope")
