import numpy as np


def cmaes(func_num, pop_best, lb, ub, bestval, stopval):
    """
    CMA-ES local search optimizer.
    Assumes `equal_maxima(x, func_num)` is imported/defined in scope.
    """
    pop_best = np.asarray(pop_best, dtype=float).copy()
    bestval = np.asarray(bestval, dtype=float).ravel().copy()
    lb = np.asarray(lb, dtype=float).ravel()
    ub = np.asarray(ub, dtype=float).ravel()

    # -------------------- Initialization --------------------------------
    popsize, dim = pop_best.shape
    mu = popsize // 2
    pop = pop_best[:mu, :]
    xmean = np.mean(pop, axis=0).reshape(dim, 1)
    sigma = 0.10 if dim < 3 else 0.20

    # Strategy parameter setting: Selection
    weights = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1, dtype=float)).reshape(mu, 1)
    weights = weights / np.sum(weights)
    mueff = float((np.sum(weights) ** 2) / np.sum(weights ** 2))

    # Strategy parameter setting: Adaptation
    cc = (4.0 + mueff / dim) / (dim + 4.0 + 2.0 * mueff / dim)
    cs = (mueff + 2.0) / (dim + mueff + 5.0)
    c1 = 2.0 / ((dim + 1.3) ** 2 + mueff)
    cmu = 2.0 * (mueff - 2.0 + 1.0 / mueff) / ((dim + 2.0) ** 2 + 2.0 * mueff / 2.0)
    damps = 1.0 + 2.0 * max(0.0, np.sqrt((mueff - 1.0) / (dim + 1.0)) - 1.0) + cs

    # Initialize dynamic (internal) strategy parameters and constants
    pc = np.zeros((dim, 1))
    ps = np.zeros((dim, 1))
    B = np.eye(dim)
    D = np.eye(dim)
    C = B @ D @ (B @ D).T
    chiN = (dim ** 0.5) * (1.0 - 1.0 / (4.0 * dim) + 1.0 / (21.0 * (dim ** 2)))

    # -------------------- Generation Loop --------------------------------
    countval = 0
    while countval < stopval:
        # Generate and evaluate lambda offspring
        arz = np.random.randn(dim, popsize)
        arx = np.zeros((dim, popsize))
        for k in range(popsize):
            arx[:, k : k + 1] = xmean + sigma * (B @ D @ arz[:, k : k + 1])
            countval += 1

        arx = arx.T  # shape: (popsize, dim)
        for i in range(dim):
            hi = arx[:, i] > ub[i]
            arx[hi, i] = ub[i] - np.mod(arx[hi, i] - ub[i], ub[i] - lb[i])
            lo = arx[:, i] < lb[i]
            arx[lo, i] = lb[i] + np.mod(lb[i] - arx[lo, i], ub[i] - lb[i])

        x = arx
        arfitness = np.asarray(equal_maxima(x, func_num), dtype=float).ravel()
        arx = x.T  # shape: (dim, popsize)

        # Sort by fitness (maximization) and compute weighted mean
        arindex = np.argsort(-arfitness, kind="stable")
        arfitness = arfitness[arindex]
        pop_best = pop_best[arindex, :]
        bestval = bestval[arindex]
        xmean = arx[:, arindex[:mu]] @ weights
        zmean = arz[:, arindex[:mu]] @ weights

        # Cumulation: Update evolution paths
        ps = (1.0 - cs) * ps + np.sqrt(cs * (2.0 - cs) * mueff) * (B @ zmean)
        hsig = float(
            np.linalg.norm(ps)
            / np.sqrt(1.0 - (1.0 - cs) ** (2.0 * countval / popsize))
            / chiN
            < 1.4 + 2.0 / (dim + 1.0)
        )
        pc = (1.0 - cc) * pc + hsig * np.sqrt(cc * (2.0 - cc) * mueff) * (B @ D @ zmean)

        # Adapt covariance matrix C
        bd_arz_mu = B @ D @ arz[:, arindex[:mu]]
        C = (
            (1.0 - c1 - cmu) * C
            + c1 * (pc @ pc.T + (1.0 - hsig) * cc * (2.0 - cc) * C)
            + cmu * bd_arz_mu @ np.diag(weights.ravel()) @ bd_arz_mu.T
        )

        # Adapt step-size sigma
        sigma = sigma * np.exp((cs / damps) * (np.linalg.norm(ps) / chiN - 1.0))

        # Update B and D from C
        C = np.triu(C) + np.triu(C, 1).T  # enforce symmetry
        eigvals, B = np.linalg.eigh(C)
        D = np.diag(np.sqrt(np.abs(eigvals)))

        # Update bestval (preserves exact MATLAB indexing; see Verification Notes)
        improved = arfitness > bestval
        arx = arx.T
        pop_best[improved, :] = arx[improved, :]
        bestval[improved] = arfitness[improved]
        arx = arx.T

        # Break if fitness satisfies stop condition
        if abs(arfitness[0] - arfitness[popsize - 1]) < 1e-7:
            best_idx = int(np.argmax(bestval))
            bestcosts = float(bestval[best_idx])
            break

    best_idx = int(np.argmax(bestval))
    bestcosts = float(bestval[best_idx])
    return pop_best, bestval, bestcosts, best_idx, countval