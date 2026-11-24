import numpy as np
import pandas as pd


def z_best(x=None, y=None):
    """
    Initialize 100 MST-based candidate cable layouts and return the minimum cost.
    Assumes `current1`, `start`, `mst2`, and `fobj` are imported/defined in scope.
    """
    search_number = 100
    FJ = 27

    # Load turbine coordinates if not supplied (missing in original MATLAB z_best.m)
    if x is None or y is None:
        x = np.zeros(FJ + 1, dtype=float)
        y = np.zeros(FJ + 1, dtype=float)
        x[1 : FJ + 1] = (
            pd.read_excel("桂山数据.xlsx", usecols="I", skiprows=1, nrows=FJ, header=None)
            .iloc[:, 0]
            .to_numpy(dtype=float)
        )
        y[1 : FJ + 1] = (
            pd.read_excel("桂山数据.xlsx", usecols="J", skiprows=1, nrows=FJ, header=None)
            .iloc[:, 0]
            .to_numpy(dtype=float)
        )

    _, Ir, _ = current1()
    pop = np.zeros((search_number, 2 * FJ + 2), dtype=float)
    COST = np.zeros(search_number, dtype=float)

    for i in range(search_number):
        uu, vv, order, A1, ii1 = start()
        S1 = mst2(uu, vv, order, Ir)

        S3 = np.zeros(FJ, dtype=float)
        A1_row2 = np.asarray(A1)[1, :]
        for k1 in range(FJ):
            idx = np.flatnonzero(A1_row2 == k1 + 2)
            S3[idx] = S1[k1]

        pop[i, :FJ] = order[:FJ]
        pop[i, FJ] = 3500.0
        pop[i, FJ + 1] = 3000.0
        pop[i, FJ + 2 : 2 * FJ + 2] = S3

        _, _, COST[i], _, _, _, _, _ = fobj(
            pop[i, :FJ],
            pop[i, FJ],
            pop[i, FJ + 1],
            pop[i, FJ + 2 : 2 * FJ + 2],
            Ir,
            x,
            y,
        )

    cost = float(np.min(COST))
    return cost