import math
import numpy as np
import pandas as pd


def start():
    """
    Generate a random substation location (UU, VV), angular sector partitioning,
    sector-wise MST connections `rr` (1-based node IDs: 1=substation, 2..28=turbines),
    and encoded MST edge order `ORD`.
    """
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

    x[0] = 6000.0 * np.random.rand()
    y[0] = 6000.0 * np.random.rand()
    UU, VV = float(x[0]), float(y[0])

    # Compute polar angles in [0, 360) degrees relative to substation
    u = np.array([1.0, 0.0, 0.0])
    theta_deg = np.zeros(FJ, dtype=float)
    for i in range(FJ):
        vec = np.array([x[i + 1] - x[0], y[i + 1] - y[0], 0.0])
        angle = math.degrees(math.atan2(np.linalg.norm(np.cross(u, vec)), np.dot(u, vec)))
        if vec[1] < 0.0:
            angle = 360.0 - angle
        theta_deg[i] = angle

    od = np.argsort(theta_deg, kind="stable")
    theta_sorted = theta_deg[od]

    # Partition sorted turbines into sectors (3 groups of 7 + 1 group of 6, split if span >= 180 deg)
    sectors = []
    for start_idx, span in [(0, 6), (7, 6), (14, 6), (21, 5)]:
        end_idx = start_idx + span
        if theta_sorted[end_idx] - theta_sorted[start_idx] >= 180.0:
            mid_val = (theta_sorted[end_idx] - theta_sorted[start_idx]) / 2.0 + theta_sorted[start_idx]
            split = int(np.flatnonzero(theta_sorted >= mid_val)[0])
            sectors.append((start_idx, split - 1))
            sectors.append((split, end_idx))
        else:
            sectors.append((start_idx, end_idx))

    od_nodes = od + 1  # 0-based node indices for turbines (1..FJ)
    rr = np.zeros((2, FJ), dtype=int)

    # Sector-wise Prim MST
    for s_start, s_end in sectors:
        a1 = np.zeros((FJ + 1, FJ + 1), dtype=float)
        for i in range(s_start, s_end + 1):
            ni = od_nodes[i]
            a1[0, ni] = math.hypot(x[ni] - x[0], y[ni] - y[0])
            for j in range(s_start, s_end + 1):
                nj = od_nodes[j]
                a1[ni, nj] = math.hypot(x[ni] - x[nj], y[ni] - y[nj])

        A2 = np.zeros((FJ + 1, FJ + 1), dtype=float)
        A2[0, :] = a1[0, :]
        d = [0]

        for i in range(s_start, s_end + 1):
            u_flat = A2.ravel(order="F")
            u1 = np.sort(u_flat)
            value = u1[np.flatnonzero(u1 > 0.0)[0]]
            flat_idx = np.flatnonzero(a1.ravel(order="F") == value)[0]
            sx1, sx2 = np.unravel_index(flat_idx, a1.shape, order="F")

            rr[0, i] = sx1
            rr[1, i] = sx2
            d.append(sx2)
            a1[:, sx2] = 0.0
            a1[sx2, sx1] = 0.0
            A2 = np.zeros((FJ + 1, FJ + 1), dtype=float)
            A2[d, :] = a1[d, :]

    # Encode MST edge order
    a = np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :])
    A2 = np.zeros((FJ + 1, FJ + 1), dtype=float)
    A2[0, :] = a[0, :]
    b = np.arange(1, FJ + 1, dtype=int)
    ORD = np.zeros(FJ, dtype=int)

    for i in range(FJ):
        u_flat = A2.ravel(order="F")
        u1 = np.sort(u_flat)
        g = int(np.flatnonzero(u1 == a[rr[0, i], rr[1, i]])[-1])
        ORD[i] = (FJ + 1) ** 2 - g
        A2[:, rr[1, i]] = 0.0
        b = b[b != rr[1, i]]
        A2[rr[1, i], b] = a[rr[1, i], b]

    # Return 1-based node IDs in rr to match equal_maxima.py / z_best.py
    return UU, VV, ORD, rr + 1, FJ