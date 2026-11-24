import numpy as np
from scipy.spatial.distance import cdist


def nbnc(cost_x, x, popsize, g, max_g):
    """
    Nearest-Better Neighbor Clustering (NBNC) algorithm to form species and select guides.

    Parameters
    ----------
    cost_x : np.ndarray, shape (popsize,)
        Fitness values of particles (maximization).
    x : np.ndarray, shape (popsize, dim)
        Particle positions.
    popsize : int
        Population size.
    g : int
        Current generation.
    max_g : int
        Maximum number of generations.

    Returns
    -------
    tuple
        (species, guide, sub_nums, meandis)
    """
    cost_x = np.asarray(cost_x, dtype=float).ravel()
    x = np.asarray(x, dtype=float)

    alpha = 2.0  # scale factor for species
    slbest_self = np.arange(popsize, dtype=int)

    # Pairwise Euclidean distance between particles
    matdis = cdist(x, x)
    np.fill_diagonal(matdis, np.inf)

    # Nearest particle for each individual
    nearest_dist = np.min(matdis, axis=1)
    meandis = float(alpha * np.mean(nearest_dist))

    # Find the nearest strictly better individual within meandis radius
    matdis[matdis >= meandis] = np.inf
    rank = np.argsort(-cost_x, kind="stable")
    matdis_ranked = matdis[np.ix_(rank, rank)]
    matdis_ranked[np.triu_indices(popsize)] = np.inf
    matdis[np.ix_(rank, rank)] = matdis_ranked

    slbest_dist = np.min(matdis, axis=1)
    slbest_neighbor = np.argmin(matdis, axis=1)
    no_better = np.isinf(slbest_dist)
    slbest_neighbor[no_better] = slbest_self[no_better]

    # Trace each particle to its species seed (root of nearest-better chain)
    sgbest_seed = np.zeros(popsize, dtype=int)
    for i in range(popsize):
        j = int(slbest_neighbor[i])
        k = int(slbest_self[i])
        while j != k:
            k = j
            j = int(slbest_neighbor[k])
        sgbest_seed[i] = k

    # Construct raw species
    seed_index = np.unique(sgbest_seed)
    species = []
    for s_idx in seed_index:
        idx = np.flatnonzero(sgbest_seed == s_idx)
        species.append(
            {
                "seed": int(s_idx),
                "idx": idx,
                "num": int(idx.size),
                "cost": float(cost_x[s_idx]),
                "subcost": cost_x[idx].copy(),
            }
        )

    # Sort clusters in ascending order of seed fitness (matching MATLAB sort)
    species = sorted(species, key=lambda s: s["cost"])
    seed_len = len(species)

    seed_x = x[[s["seed"] for s in species], :]
    seed_dis = cdist(seed_x, seed_x)
    np.fill_diagonal(seed_dis, np.inf)

    # Merging mechanism
    mark = np.column_stack([np.arange(seed_len, dtype=int), np.arange(seed_len, dtype=int)])
    for i in range(seed_len):
        midx = int(np.argmin(seed_dis[i, :]))
        if species[i]["cost"] < float(np.min(species[midx]["subcost"])):
            mark[i, 1] = midx

    for i in range(seed_len):
        j = int(mark[i, 1])
        k = int(mark[i, 0])
        while j != k:
            k = j
            j = int(mark[k, 1])
        mark[i, 1] = k

    flag = np.zeros(seed_len, dtype=bool)
    for i in range(seed_len):
        if mark[i, 0] != mark[i, 1]:
            flag[i] = True
            target = int(mark[i, 1])
            sgbest_seed[species[i]["idx"]] = species[target]["seed"]
            species[target]["idx"] = np.concatenate(
                [species[i]["idx"], species[target]["idx"]]
            )
            species[target]["num"] = int(species[target]["idx"].size)
            species[target]["subcost"] = cost_x[species[target]["idx"]].copy()

    species = [s for s, merged in zip(species, flag) if not merged]
    sub_nums = len(species)

    per = 0.5  # guide switching threshold
    if g > per * max_g:
        guide_indices = sgbest_seed
    else:
        guide_indices = slbest_neighbor

    guide = x[guide_indices, :]
    return species, guide, sub_nums, meandis