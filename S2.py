import numpy as np


def s2(N):
    """Return 27-element cable type array for case N."""
    if N == 1:
        return np.array(
            [1, 1, 4, 3, 1, 2, 3, 4, 3, 1, 5, 1, 1, 2, 1, 4, 5, 1, 4, 5, 3, 3, 5, 1, 2, 4, 3],
            dtype=int,
        )
    elif N == 2:
        return np.array(
            [1, 1, 2, 3, 1, 2, 3, 4, 2, 1, 5, 1, 1, 2, 1, 4, 5, 1, 4, 5, 3, 3, 5, 1, 2, 2, 1],
            dtype=int,
        )
    else:
        return np.array(
            [1, 1, 2, 3, 1, 2, 1, 1, 4, 1, 5, 1, 1, 2, 1, 5, 3, 1, 2, 3, 4, 4, 4, 1, 2, 2, 1],
            dtype=int,
        )