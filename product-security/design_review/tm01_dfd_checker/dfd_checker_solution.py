"""TM-01 reference solution: first-pass checks on a data flow diagram."""

_EXTERNAL = {"user", "external"}


def check_dfd(dfd):
    elements = dfd.get("elements", {})
    boundaries = dfd.get("boundaries", {})
    zone_of = {}
    for zone, members in boundaries.items():
        for member in members:
            zone_of[member] = zone

    findings = set()
    for flow in dfd.get("flows", []):
        fid = flow.get("id", "?")
        src, dst = flow.get("src"), flow.get("dst")
        if src not in elements or dst not in elements:
            findings.add((fid, "UNKNOWN_ELEMENT"))
            continue
        src_type, dst_type = elements[src].get("type"), elements[dst].get("type")
        # an outside party talking straight to a data store skips every process that should check it
        if (src_type in _EXTERNAL and dst_type == "store") or (src_type == "store" and dst_type in _EXTERNAL):
            findings.add((fid, "DIRECT_STORE_ACCESS"))
        # elements not placed in any boundary sit in the untrusted default zone
        if zone_of.get(src, "<untrusted>") != zone_of.get(dst, "<untrusted>"):
            if not flow.get("encrypted", False):
                findings.add((fid, "UNENCRYPTED_CROSSING"))
            if not flow.get("authenticated", False):
                findings.add((fid, "UNAUTHENTICATED_CROSSING"))
    return sorted(findings)
