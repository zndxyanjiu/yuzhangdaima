import numpy as np
from scipy.spatial.distance import cdist


def balance_pop(pbest, pbest_costs, species, sub_nums):
    """
    Merge isolated species (size < 2) into the nearest active species,
    remove merged species, and sort remaining species by descending seed fitness.
    """
    pbest = np.asarray(pbest, dtype=float)
    pbest_costs = np.asarray(pbest_costs, dtype=float)
    species = [
        {
            **s,
            "idx": np.asarray(s["idx"], dtype=int).copy(),
            "subcost": np.asarray(s["subcost"], dtype=float).copy(),
        }
        for s in species
    ]

    m_subsize = 2
    seed_index = np.array([s["seed"] for s in species], dtype=int)
    flag = np.zeros(sub_nums, dtype=bool)

    # Merge isolated particles into the nearest species
    if sub_nums > 1:
        t = 0
        while t < sub_nums:
            if species[t]["num"] >= m_subsize:
                t += 1
            else:
                dist_seed = cdist(pbest[seed_index, :], pbest[seed_index, :])
                dist_seed[t, flag] = np.inf
                dist_seed[t, t] = np.inf
                g2 = int(np.argmin(dist_seed[t, :]))

                species[g2]["idx"] = np.concatenate(
                    [species[g2]["idx"], species[t]["idx"]]
                )
                species[g2]["num"] += species[t]["num"]
                species[g2]["subcost"] = pbest_costs[species[g2]["idx"]]
                max_index = int(np.argmax(species[g2]["subcost"]))
                species[g2]["cost"] = float(species[g2]["subcost"][max_index])
                species[g2]["seed"] = int(species[g2]["idx"][max_index])
                seed_index[g2] = species[g2]["seed"]
                flag[t] = True
                t += 1

    # Delete merged species
    species = [s for s, merged in zip(species, flag) if not merged]
    seed_index = seed_index[~flag]
    sub_nums = len(seed_index)

    # Sort species in descending order of seed fitness
    cost_seed = pbest_costs[seed_index]
    index = np.argsort(-cost_seed, kind="stable")
    species = [species[i] for i in index]

    return species, sub_nums