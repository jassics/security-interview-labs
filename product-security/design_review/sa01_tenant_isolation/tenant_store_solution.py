"""SA-01 reference solution: the tenant comes from the token and scopes every operation."""


class TenantStore:
    def __init__(self, tokens):
        self._tokens = dict(tokens)
        self._docs = {}  # (tenant, doc_id) -> text

    def _tenant(self, token):
        who = self._tokens.get(token)
        if who is None:
            raise PermissionError("invalid token")
        return who["tenant"]

    def create(self, token, doc_id, text):
        tenant = self._tenant(token)
        self._docs[(tenant, doc_id)] = text

    def get(self, token, doc_id):
        tenant = self._tenant(token)
        return self._docs[(tenant, doc_id)]  # another tenant's id is simply not found

    def list_ids(self, token):
        tenant = self._tenant(token)
        return sorted(i for (t, i) in self._docs if t == tenant)

    def search(self, token, term):
        tenant = self._tenant(token)
        return sorted(i for (t, i), text in self._docs.items() if t == tenant and term in text)

    def delete(self, token, doc_id):
        tenant = self._tenant(token)
        del self._docs[(tenant, doc_id)]
