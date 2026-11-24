import numpy as np


def get_lb(fno):
    """Return lower bound for benchmark function `fno`."""
    if fno in (1, 2, 3):
        return -5
    return np.array([])