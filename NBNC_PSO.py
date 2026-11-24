import math
import numpy as np

# Module-level equivalents of MATLAB globals (share via a state module if split across files)
FEs = 0
maxFEs = 0


def nbnc_pso(func_num, x, pbest, v, pbest_costs, xmin, xmax, vmin, vmax):
    """
    Phase 1 of NBNC-PSO evolution.
    Assumes `get_maxfes`, `get_lb`, `get_ub`, `nbnc`, and `balance_species` are in scope.
    """
    global FEs, maxFEs

    x = np.asarray(x, dtype=float).copy()
    pbest = np.asarray(pbest, dtype=float).copy()
    v = np.asarray(v, dtype=float).copy()
    pbest_costs = np.asarray(pbest_costs, dtype=float).copy()

    maxFEs = get_maxfes(func_num)
    lb = get_lb(func_num)
    ub = get_ub(func_num)
    popsize, dim = x.shape

    generation = 1
    eval_cmaes = 0.2 * maxFEs
    max_gen_pso = math.floor((maxFEs - eval_cmaes - FEs) / popsize)

    # Search space parameters
    w = 0.729
    c1 = 2.05 * w
    c2 = 2.05 * w
    print("The phase 1 of NBNC-PSO for Function......")

    species = []
    while generation < max_gen_pso:
        species, guide, num, meandis = nbnc(
            pbest_costs, pbest, popsize, generation, max_gen_pso
        )
        if generation == math.floor(0.25 * max_gen_pso):
            species, x, v, pbest, pbest_costs, guide = balance_species(
                pbest_costs, pbest, x, v, func_num, species, num, meandis, guide
            )
        generation += 1

    cost_values = [float(np.min(s["subcost"])) for s in species]
    return pbest, pbest_costs, cost_values