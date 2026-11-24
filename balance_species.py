import numpy as np


def balance_species(
    pbest_costs,
    pbest,
    x,
    v,
    func_num,
    species,
    sub_nums,
    meandis,
    guide,
):
    """
    Balance species sizes in descending order of seed fitness.

    Parameters
    ----------
    pbest_costs : np.ndarray, shape (n_particles,)
        Personal best fitness values.
    pbest : np.ndarray, shape (n_particles, dim)
        Personal best positions.
    x : np.ndarray, shape (n_particles, dim)
        Current particle positions.
    v : np.ndarray, shape (n_particles, dim)
        Current particle velocities.
    func_num : int
        Objective function identifier passed to `get_lb` and `get_ub`.
    species : list of dict
        Each dict represents a species struct with keys:
        - 'num': int, number of particles in the species
        - 'idx': np.ndarray of int, 0-based particle indices
        - 'subcost': np.ndarray of float, fitness values of particles in the species
        - 'seed': int, 0-based index of the seed particle
        - 'cost': float, fitness value of the seed particle
    sub_nums : int
        Number of species to balance.
    meandis : float or np.ndarray
        Mean distance used to define the local search bounds around a seed.
    guide : np.ndarray, shape (n_particles, dim)
        Guide positions for particles.

    Returns
    -------
    tuple
        (species, x, v, pbest, pbest_costs, guide)
    """
    # Copy inputs to preserve MATLAB's pass-by-value semantics
    pbest_costs = np.asarray(pbest_costs, dtype=float).copy()
    pbest = np.asarray(pbest, dtype=float).copy()
    x = np.asarray(x, dtype=float).copy()
    v = np.asarray(v, dtype=float).copy()
    guide = np.asarray(guide, dtype=float).copy()
    species = [
        {
            **s,
            "idx": np.asarray(s["idx"], dtype=int).copy(),
            "subcost": np.asarray(s["subcost"], dtype=float).copy(),
        }
        for s in species
    ]

    dim = pbest.shape[1]
    max_species_size = 20  # max species size threshold

    # Sort species in descending order of 'num' (Python's sorted is stable, matching MATLAB)
    species = sorted(species, key=lambda s: s["num"], reverse=True)

    # Balance species in descending order of seed fitness
    if sub_nums > 1:
        overload_index = np.array([], dtype=int)  # indices of redundant particles

        for i in range(sub_nums):
            if species[i]["num"] > max_species_size:
                idx = species[i]["idx"]
                # Stable descending sort of pbest_costs[idx] to match MATLAB tie-breaking
                subindex = np.argsort(-pbest_costs[idx], kind="stable")
                worst = subindex[max_species_size:]
                over_index = idx[worst]

                overload_index = np.concatenate([overload_index, over_index])
                species[i]["idx"] = np.delete(idx, worst)
                species[i]["num"] = max_species_size
                species[i]["subcost"] = pbest_costs[species[i]["idx"]]
            else:
                if overload_index.size == 0:
                    break
                else:
                    if i < sub_nums - 1:
                        add_num = min(
                            max_species_size - species[i]["num"],
                            overload_index.size,
                        )
                    else:
                        add_num = overload_index.size

                    add_index = overload_index[:add_num]
                    overload_index = overload_index[add_num:]
                    seed = species[i]["seed"]

                    # Update particle bounds and velocity limits around the seed
                    lb = pbest[seed, :] - meandis
                    ub = pbest[seed, :] + meandis
                    max_v = (ub - lb) / 2.0
                    min_v = -max_v

                    # Randomly generate particles around seed
                    x[add_index, :] = np.random.rand(add_num, dim) * (ub - lb) + lb
                    v[add_index, :] = (
                        np.random.rand(add_num, dim) * (max_v - min_v) + min_v
                    )

                    lbounds = get_lb(func_num)
                    ubounds = get_ub(func_num)

                    # Update current location and velocity
                    x[add_index, :], v[add_index, :] = reflect(
                        x[add_index, :], lbounds, ubounds, add_num, dim
                    )

                    pbest[add_index, :] = pbest[seed, :]
                    pbest_costs[add_index] = pbest_costs[seed]
                    guide[add_index, :] = pbest[seed, :]

                    species[i]["idx"] = np.concatenate([species[i]["idx"], add_index])
                    species[i]["num"] = species[i]["idx"].size
                    species[i]["subcost"] = np.concatenate(
                        [species[i]["subcost"], pbest_costs[add_index]]
                    )

                    max_index = int(np.argmax(species[i]["subcost"]))
                    species[i]["cost"] = species[i]["subcost"][max_index]
                    species[i]["seed"] = species[i]["idx"][max_index]

    return species, x, v, pbest, pbest_costs, guide