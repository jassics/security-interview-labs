import importlib
import os

impl = importlib.import_module(os.environ.get("IMPL", "dfd_checker_solution"))
check_dfd = impl.check_dfd


def base():
    return {
        "elements": {
            "customer": {"type": "user"},
            "api": {"type": "process"},
            "db": {"type": "store"},
            "psp": {"type": "external"},
        },
        "boundaries": {"internet": ["customer", "psp"], "backend": ["api", "db"]},
        "flows": [],
    }


def flow(id, src, dst, encrypted=True, authenticated=True):
    return {"id": id, "src": src, "dst": dst, "encrypted": encrypted, "authenticated": authenticated}


def test_clean_diagram_has_no_findings():
    d = base()
    d["flows"] = [flow("f1", "customer", "api"), flow("f2", "api", "db"), flow("f3", "api", "psp")]
    assert check_dfd(d) == []


def test_unencrypted_boundary_crossing():
    d = base()
    d["flows"] = [flow("f1", "customer", "api", encrypted=False)]
    assert check_dfd(d) == [("f1", "UNENCRYPTED_CROSSING")]


def test_unauthenticated_boundary_crossing():
    d = base()
    d["flows"] = [flow("f1", "psp", "api", authenticated=False)]
    assert check_dfd(d) == [("f1", "UNAUTHENTICATED_CROSSING")]


def test_same_zone_flow_is_not_a_crossing():
    d = base()
    d["flows"] = [flow("f1", "api", "db", encrypted=False, authenticated=False)]
    assert check_dfd(d) == []


def test_external_to_store_is_direct_access_and_also_a_crossing():
    d = base()
    d["flows"] = [flow("f1", "customer", "db")]
    assert check_dfd(d) == [("f1", "DIRECT_STORE_ACCESS")]


def test_store_to_external_is_also_direct_access():
    d = base()
    d["flows"] = [flow("f1", "db", "psp")]
    assert check_dfd(d) == [("f1", "DIRECT_STORE_ACCESS")]


def test_element_outside_every_boundary_is_untrusted():
    d = base()
    d["elements"]["cron"] = {"type": "process"}  # no boundary listed
    d["flows"] = [flow("f1", "cron", "db", encrypted=False, authenticated=False)]
    assert check_dfd(d) == [("f1", "UNAUTHENTICATED_CROSSING"), ("f1", "UNENCRYPTED_CROSSING")]


def test_unknown_element_does_not_crash():
    d = base()
    d["flows"] = [flow("f1", "api", "ghost")]
    assert check_dfd(d) == [("f1", "UNKNOWN_ELEMENT")]


def test_missing_flags_default_to_unsafe_and_missing_keys_do_not_crash():
    d = base()
    d["flows"] = [{"id": "f1", "src": "customer", "dst": "api"}, {"src": "x"}]
    assert check_dfd(d) == [("?", "UNKNOWN_ELEMENT"), ("f1", "UNAUTHENTICATED_CROSSING"), ("f1", "UNENCRYPTED_CROSSING")]
    assert check_dfd({}) == []


def test_output_is_sorted_and_deduplicated():
    d = base()
    d["flows"] = [flow("b", "customer", "db", False, False), flow("a", "psp", "api", False, True)]
    out = check_dfd(d)
    assert out == sorted(set(out))
    assert ("a", "UNENCRYPTED_CROSSING") in out and ("b", "DIRECT_STORE_ACCESS") in out
