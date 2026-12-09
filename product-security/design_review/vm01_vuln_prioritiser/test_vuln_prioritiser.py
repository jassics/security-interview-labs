import importlib
import os

import pytest

impl = importlib.import_module(os.environ.get("IMPL", "vuln_prioritiser_solution"))
rank, overdue = impl.rank, impl.overdue


def f(id, cvss, epss=None, kev=False, exposed=False, age_days=0):
    return {"id": id, "cvss": cvss, "epss": epss, "kev": kev, "exposed": exposed, "age_days": age_days}


def test_kev_and_exposed_is_p0_even_with_low_cvss():
    assert rank([f("a", 6.5, 0.01, kev=True, exposed=True)]) == [("a", "P0")]


def test_kev_not_exposed_is_p1():
    assert rank([f("a", 5.0, kev=True)]) == [("a", "P1")]


def test_high_cvss_alone_does_not_beat_kev():
    out = rank([f("crit", 9.8, 0.02, exposed=True), f("known", 6.5, kev=True, exposed=True)])
    assert [i for i, _ in out] == ["known", "crit"]


def test_exposed_high_cvss_is_p2_unexposed_is_p3():
    assert rank([f("a", 9.8, 0.02, exposed=True), f("b", 9.8, 0.02)]) == [("a", "P2"), ("b", "P3")]


def test_epss_threshold_is_a_parameter():
    findings = [f("a", 5.0, 0.05, exposed=True)]
    assert rank(findings) == [("a", "P4")]
    assert rank(findings, epss_threshold=0.05) == [("a", "P2")]


def test_unknown_epss_is_no_signal_not_an_error():
    assert rank([f("a", 4.0, None)]) == [("a", "P4")]


def test_order_within_tier_epss_then_cvss_then_id():
    findings = [f("c", 8.0, 0.2), f("a", 7.5, 0.5), f("b", 8.0, 0.2)]
    assert [i for i, _ in rank(findings)] == ["a", "b", "c"]


@pytest.mark.parametrize("bad", [f("a", 10.1), f("a", -1), f("a", 5, 1.5), f("a", 5, -0.1)])
def test_out_of_range_scores_raise(bad):
    with pytest.raises(ValueError):
        rank([bad])


def test_duplicate_ids_raise():
    with pytest.raises(ValueError):
        rank([f("a", 5), f("a", 6)])


def test_overdue_uses_tier_sla_with_boundary_inclusive_ok():
    findings = [
        f("p0-late", 5, kev=True, exposed=True, age_days=4),   # SLA 3 -> overdue
        f("p0-ok", 5, kev=True, exposed=True, age_days=3),     # exactly on the SLA -> not overdue
        f("p4-ok", 2, age_days=89),
        f("p4-late", 2, age_days=91),
    ]
    assert overdue(findings) == ["p0-late", "p4-late"]
