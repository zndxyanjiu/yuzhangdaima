import numpy as np


def dgraf(A):
    """
    Compute the reachability matrix P of a directed graph with adjacency matrix A.
    """
    A = np.asarray(A, dtype=float)
    n = A.shape[0]
    P = A.copy()
    A_pow = A.copy()

    for _ in range(2, n + 1):
        A_pow = A_pow @ A
        P = P + A_pow

    P = (P != 0).astype(int)
    return P