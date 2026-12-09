def rank(findings, epss_threshold=0.1):
    """Return [(id, tier)] ordered most urgent first. Implement me."""
    raise NotImplementedError


def overdue(findings):
    """Return the sorted ids of findings older than their tier's SLA. Implement me."""
    raise NotImplementedError
