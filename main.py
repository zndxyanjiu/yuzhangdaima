import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _matlab_round(val):
    """Round half away from zero to match MATLAB's round()."""
    return np.sign(val) * np.floor(np.abs(val) + 0.5)


def _gplot(adj, coords, color):
    """Matplotlib equivalent of MATLAB's gplot(A, XY, color)."""
    rows, cols = np.nonzero(adj)
    for r_idx, c_idx in zip(rows, cols):
        plt.plot(
            [coords[r_idx, 0], coords[c_idx, 0]],
            [coords[r_idx, 1], coords[c_idx, 1]],
            color=color,
        )


def _build_type_graph(cable_types, cable_conn, target_type, fj):
    """Build adjacency matrix for all cables matching `target_type`."""
    graph = np.zeros((fj + 1, fj + 1), dtype=int)
    matched = np.flatnonzero(cable_types == target_type)
    for idx in matched:
        edge_cols = np.flatnonzero(cable_conn[1, :] == idx + 1)
        for col in edge_cols:
            graph[cable_conn[0, col], cable_conn[1, col]] = 1
    return graph


def main():
    """
    Main optimization script combining NBNC-PSO and cable layout PSO refinement.
    Assumes previously converted functions (`current1`, `get_dimension`, `get_maxfes`,
    `get_lb`, `get_ub`, `get_popsize`, `equal_maxima`, `nbnc_pso`, `fobj`) and shared
    globals (`FEs`, `maxFEs`, `Pos`, `V`, `COST`, `bestindex`) are imported in scope.
    """
    global FEs, maxFEs, initial_flag

    initial_flag = 0
    iteration = 2000
    w = 0.729
    c1 = 2.0 * w
    c2 = 2.0 * w
    FJ = 27

    x = np.zeros(FJ + 1, dtype=float)
    y = np.zeros(FJ + 1, dtype=float)
    x[1 : FJ + 1] = (
        pd.read_excel("桂山数据.xlsx", usecols="A", skiprows=1, nrows=FJ, header=None)
        .iloc[:, 0]
        .to_numpy(dtype=float)
    )
    y[1 : FJ + 1] = (
        pd.read_excel("桂山数据.xlsx", usecols="B", skiprows=1, nrows=FJ, header=None)
        .iloc[:, 0]
        .to_numpy(dtype=float)
    )

    func_num = 2
    _, Ir, _ = current1()

    dim = get_dimension(func_num)
    maxFEs = get_maxfes(func_num)
    lbounds = get_lb(func_num)
    ubounds = get_ub(func_num)
    max_v = (ubounds - lbounds) / 2.0
    min_v = -max_v
    pop_size = get_popsize(func_num)

    # Initialize the swarm
    pSelf = np.random.rand(pop_size, dim) * (ubounds - lbounds) + lbounds
    pFit = equal_maxima(pSelf, func_num)
    pV = np.random.rand(pop_size, dim) * (max_v - min_v) + min_v
    pBest = pSelf.copy()
    pBestFit = pFit.copy()
    FEs = pop_size

    # Evolve with NBNC-PSO
    pBest, pBestFit, costValues = nbnc_pso(
        func_num, pSelf, pBest, pV, pBestFit, lbounds, ubounds, min_v, max_v
    )

    final_fit = np.abs(np.asarray(costValues, dtype=float))
    print("FinalFit:", final_fit)

    popmax1 = FJ + 1
    popmin2, popmax2 = 0.0, 5000.0
    popmin3, popmax3 = 1.0, 6.0
    popmin = 1.0
    Vmax1, Vmin1 = 50.0, -50.0
    Vmax2, Vmin2 = 500.0, -500.0
    Vmax3, Vmin3 = 1.0, -1.0

    popmax = np.array([(popmax1 - i) * i for i in range(1, FJ + 1)], dtype=float)

    n_cases = len(final_fit)
    iterate = np.zeros((n_cases, iteration), dtype=float)
    C_1 = np.zeros(n_cases, dtype=float)
    Z_1 = np.zeros(n_cases, dtype=float)
    Cost_1 = np.zeros(n_cases, dtype=float)
    LIb_1 = np.zeros(n_cases, dtype=float)
    LPb_1 = np.zeros(n_cases, dtype=float)

    for kk in range(n_cases):
        fitnessgbest = COST.copy()
        fitnesszbest = float(final_fit[kk])
        pbest = Pos.copy()
        init_pos = Pos.copy()
        init_vel = V.copy()
        gbest = init_pos[bestindex, :].copy()
        xx = np.zeros(iteration, dtype=float)

        for i in range(iteration):
            fitness = np.zeros(pop_size, dtype=float)
            for j in range(pop_size):
                init_vel[j, :] = (
                    w * init_vel[j, :]
                    + c1 * np.random.rand() * (pbest[j, :] - init_pos[j, :])
                    + c2 * np.random.rand() * (gbest - init_pos[j, :])
                )

                # Velocity clamping (preserves exact MATLAB index behavior; see Verification Notes)
                init_vel[j, np.flatnonzero(init_vel[j, :FJ] > Vmax1)] = Vmax1
                init_vel[j, np.flatnonzero(init_vel[j, :FJ] < Vmin1)] = Vmin1
                init_vel[j, np.flatnonzero(init_vel[j, FJ : FJ + 2] > Vmax2) + FJ] = Vmax2
                init_vel[j, np.flatnonzero(init_vel[j, FJ : FJ + 2] < Vmin2) + FJ] = Vmin2
                init_vel[j, np.flatnonzero(init_vel[j, FJ + 2 : 2 * FJ + 2] > Vmax3)] = Vmax3
                init_vel[j, np.flatnonzero(init_vel[j, FJ + 2 : 2 * FJ + 2] < Vmin3)] = Vmin3

                # Position updates
                init_pos[j, :FJ] = _matlab_round(init_pos[j, :FJ] + init_vel[j, :FJ])
                init_pos[j, FJ : FJ + 2] = init_pos[j, FJ : FJ + 2] + init_vel[j, FJ : FJ + 2]
                init_pos[j, FJ + 2 : 2 * FJ + 2] = _matlab_round(
                    init_pos[j, FJ + 2 : 2 * FJ + 2] + init_vel[j, FJ + 2 : 2 * FJ + 2]
                )

                # Position clamping
                init_pos[j, :FJ] = np.clip(init_pos[j, :FJ], popmin, popmax)
                init_pos[j, FJ : FJ + 2] = np.clip(init_pos[j, FJ : FJ + 2], popmin2, popmax2)
                init_pos[j, FJ + 2 : 2 * FJ + 2] = np.clip(
                    init_pos[j, FJ + 2 : 2 * FJ + 2], popmin3, popmax3
                )

                # Preserves MATLAB's row-i write on active rows without out-of-bounds crash (see Notes)
                if i < pop_size:
                    init_pos[i, FJ] = 3500.0
                    init_pos[i, FJ + 1] = 3000.0

                _, _, fitness[j], _, _, _, _, _ = fobj(
                    init_pos[j, :FJ],
                    init_pos[j, FJ],
                    init_pos[j, FJ + 1],
                    init_pos[j, FJ + 2 : 2 * FJ + 2],
                    Ir,
                    x,
                    y,
                )

            for j in range(pop_size):
                if fitness[j] < fitnessgbest[j]:
                    pbest[j, :] = init_pos[j, :]
                    fitnessgbest[j] = fitness[j]
                if fitness[j] < fitnesszbest:
                    gbest = init_pos[j, :].copy()
                    fitnesszbest = float(fitness[j])

            xx[i] = fitnesszbest
            iterate[kk, i] = xx[i]

            if (i + 1) % 100 == 0:
                print(
                    f"At iteration {i + 1} the solution for 1st case {fitnesszbest}"
                )

        # Final evaluation and plotting for case kk
        plt.figure(kk + 1)
        cable_type, cable_conn, cost, Z, C, srb, lib, lpb = fobj(
            gbest[:FJ],
            gbest[FJ],
            gbest[FJ + 1],
            gbest[FJ + 2 : 2 * FJ + 2],
            Ir,
            x,
            y,
        )

        srb = srb[1:]  # shift left and drop 28th element
        C_1[kk] = C
        Z_1[kk] = Z
        Cost_1[kk] = cost
        LIb_1[kk] = lib
        LPb_1[kk] = lpb

        x_plot = x.copy()
        y_plot = y.copy()
        x_plot[0] = gbest[FJ]
        y_plot[0] = gbest[FJ + 1]
        coords = np.column_stack([x_plot, y_plot])

        plt.scatter(x_plot[1:], y_plot[1:], s=12, c="k")
        plt.scatter(x_plot[0], y_plot[0], c="r")
        for idx in range(len(x_plot)):
            plt.text(x_plot[idx], y_plot[idx], str(idx + 1))

        plt.xlabel("x(m)")
        plt.ylabel("y(m)")

        # Plot Cable_Type graphs 1..5 (MATLAB builds Graph_6 but omits gplot on it)
        for ctype, color in [(1, "b"), (2, "g"), (3, "m"), (4, "k"), (5, "r")]:
            _gplot(_build_type_graph(cable_type, cable_conn, ctype, FJ), coords, color)

        # Plot Srb graphs T1..T6
        for ctype, color in [(1, "b"), (2, "g"), (3, "m"), (4, "k"), (5, "r"), (6, "y")]:
            _gplot(_build_type_graph(srb, cable_conn, ctype, FJ), coords, color)

        plt.legend()

    plt.show()


if __name__ == "__main__":
    main()