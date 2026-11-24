def get_maxfes(nfunc):
    """Return maximum function evaluations for benchmark function `nfunc` (1-based ID: 1..16)."""
    max_fes = [200000, 2000, 200000, 400000, 400000] + [200000] * 4 + [400000] * 7
    return max_fes[nfunc - 1]