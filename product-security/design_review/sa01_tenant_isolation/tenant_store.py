"""SA-01: a small multi-tenant document service. THIS VERSION IS INTENTIONALLY VULNERABLE.

Read it, run the tests, then fix it. Do not deploy anything like this.
"""


class TenantStore:
    def __init__(self, tokens):
        # tokens maps a bearer token to {"tenant": ..., "user": ...}
        self._tokens = dict(tokens)
        self._docs = {}  # doc_id -> {"tenant": ..., "text": ...}

    def _who(self, token):
        try:
            return self._tokens[token]
        except KeyError:
            raise PermissionError("invalid token")

    def create(self, token, doc_id, text):
        who = self._who(token)
        self._docs[doc_id] = {"tenant": who["tenant"], "text": text}

    def get(self, token, doc_id):
        self._who(token)
        return self._docs[doc_id]["text"]

    def list_ids(self, token):
        self._who(token)
        return sorted(self._docs)

    def search(self, token, term):
        self._who(token)
        return sorted(i for i, d in self._docs.items() if term in d["text"])

    def delete(self, token, doc_id):
        self._who(token)
        del self._docs[doc_id]
