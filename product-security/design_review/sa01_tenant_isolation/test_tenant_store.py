import importlib
import os

import pytest

impl = importlib.import_module(os.environ.get("IMPL", "tenant_store_solution"))
TenantStore = impl.TenantStore

A, B = "tok-a", "tok-b"


@pytest.fixture
def store():
    s = TenantStore({A: {"tenant": "acme", "user": "alice"}, B: {"tenant": "globex", "user": "bob"}})
    s.create(A, "d1", "acme secret plan")
    s.create(B, "d2", "globex budget")
    return s


def test_owner_can_read_own_document(store):
    assert store.get(A, "d1") == "acme secret plan"


def test_other_tenant_cannot_read_by_id(store):
    with pytest.raises(KeyError):
        store.get(B, "d1")


def test_not_found_looks_the_same_for_missing_and_foreign_ids(store):
    with pytest.raises(KeyError) as foreign:
        store.get(B, "d1")
    with pytest.raises(KeyError) as missing:
        store.get(B, "nope")
    assert type(foreign.value) is type(missing.value)


def test_list_shows_only_own_documents(store):
    assert store.list_ids(A) == ["d1"]
    assert store.list_ids(B) == ["d2"]


def test_search_never_returns_other_tenants_documents(store):
    assert store.search(B, "secret") == []
    assert store.search(A, "secret") == ["d1"]


def test_other_tenant_cannot_delete(store):
    with pytest.raises(KeyError):
        store.delete(B, "d1")
    assert store.get(A, "d1") == "acme secret plan"


def test_same_document_id_in_two_tenants_does_not_collide(store):
    store.create(B, "d1", "globex own d1")
    assert store.get(A, "d1") == "acme secret plan"
    assert store.get(B, "d1") == "globex own d1"


def test_unknown_token_is_rejected_everywhere(store):
    for call in (lambda: store.get("bad", "d1"), lambda: store.list_ids("bad"),
                 lambda: store.search("bad", "x"), lambda: store.create("bad", "x", "y"),
                 lambda: store.delete("bad", "d1")):
        with pytest.raises(PermissionError):
            call()
