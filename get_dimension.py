def get_dimension(nfunc):
    """Return dimensionality of benchmark function `nfunc` (1-based ID: 1..20)."""
    dims = [1, 1, 1, 2, 2, 2, 2, 3, 3, 2, 2, 2, 2, 3, 3, 5, 5, 10, 10, 20]
    return dims[nfunc - 1]