import numpy as np
import pandas as pd

# Module-level equivalents of MATLAB globals
bestfitness = None
bestindex = None
Pos = None
V = None
COST = None


def equal_maxima(P, func_num=2):
    """
    Evaluate population costs and update global optimization state.
    Assumes `current1`, `start`, `mst2`, and `fobj` are imported/defined in scope.
    """
    global bestfitness, bestindex, Pos, V, COST

    func_num = 2
    FJ = 27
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

    popsize = 100
    _, Ir, _ = current1()

    Pos = np.zeros((popsize, 2 * FJ + 2), dtype=float)
    V = np.zeros((popsize, 2 * FJ + 2), dtype=float)
    COST = np.zeros(popsize, dtype=float)

    for i in range(popsize):
        uu, vv, order, A1, ii1 = start()
        S1 = mst2(uu, vv, order, Ir)

        S3 = np.zeros(FJ, dtype=float)
        A1_row2 = np.asarray(A1)[1, :]
        for k1 in range(FJ):
            # Assumes A1 uses 1-based turbine IDs (2..FJ+1) matching MATLAB
            idx = np.flatnonzero(A1_row2 == k1 + 2)
            S3[idx] = S1[k1]

        Pos[i, :FJ] = order[:FJ]
        Pos[i, FJ] = 3500.0
        Pos[i, FJ + 1] = 3000.0
        Pos[i, FJ + 2 : 2 * FJ + 2] = S3

        V[i, :FJ] = 100.0 * np.random.rand(FJ) - 50.0
        V[i, FJ : FJ + 2] = 1000.0 * np.random.rand(2) - 500.0
        V[i, FJ + 2 : 2 * FJ + 2] = 2.0 * np.random.rand(FJ) - 1.0

        _, _, COST[i], _, _, _, _, _ = fobj(
            Pos[i, :FJ],
            Pos[i, FJ],
            Pos[i, FJ + 1],
            Pos[i, FJ + 2 : 2 * FJ + 2],
            Ir,
            x,
            y,
        )

    bestindex = int(np.argmin(COST))
    bestfitness = float(COST[bestindex])
    fit = np.asarray(P, dtype=float) * bestfitness
    return fit