import numpy as np


def get_ub(fno):
    """Return upper bound for benchmark function `fno`."""
    if fno == 1:
        return 30
    elif fno in (2, 3):
        return 5
    return np.array([])