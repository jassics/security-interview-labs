"""VM-01 reference solution: a small vulnerability prioritisation rule."""

SLA_DAYS = {"P0": 3, "P1": 14, "P2": 30, "P3": 60, "P4": 90}
_ORDER = ["P0", "P1", "P2", "P3", "P4"]


def _validate(findings):
    seen = set()
    for f in findings:
        fid = f["id"]
        if fid in seen:
            raise ValueError(f"duplicate id: {fid}")
        seen.add(fid)
        if not 0 <= f["cvss"] <= 10:
            raise ValueError(f"{fid}: cvss must be 0 to 10")
        epss = f.get("epss")
        if epss is not None and not 0 <= epss <= 1:
            raise ValueError(f"{fid}: epss must be 0 to 1")


def _tier(f, epss_threshold):
    epss = f.get("epss") or 0.0  # unknown EPSS is treated as no signal
    kev = bool(f.get("kev"))
    exposed = bool(f.get("exposed"))
    if kev and exposed:
        return "P0"
    if kev:
        return "P1"
    if exposed and (epss >= epss_threshold or f["cvss"] >= 9.0):
        return "P2"
    if epss >= epss_threshold or f["cvss"] >= 7.0:
        return "P3"
    return "P4"


def rank(findings, epss_threshold=0.1):
    """Return [(id, tier)] ordered most urgent first."""
    if not 0 <= epss_threshold <= 1:
        raise ValueError("epss_threshold must be 0 to 1")
    _validate(findings)
    rows = [(f, _tier(f, epss_threshold)) for f in findings]
    rows.sort(key=lambda r: (_ORDER.index(r[1]), -(r[0].get("epss") or 0.0), -r[0]["cvss"], r[0]["id"]))
    return [(f["id"], tier) for f, tier in rows]


def overdue(findings, epss_threshold=0.1):
    """Return the sorted ids of findings whose age_days is above their tier's SLA."""
    tiers = dict(rank(findings, epss_threshold))
    return sorted(f["id"] for f in findings if f.get("age_days", 0) > SLA_DAYS[tiers[f["id"]]])
