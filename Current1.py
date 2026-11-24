import math
import numpy as np
import pandas as pd


def current1():
    """
    Calculate total annual energy production PZ (Wh), average current per turbine Ir (A),
    and average power PZ1 (W).
    Assumes `area` and `Jensen` are imported/defined in scope.
    """
    FJ = 27
    x = pd.read_excel("桂山数据.xlsx", usecols="A", skiprows=1, nrows=FJ, header=None).iloc[:, 0].to_numpy(dtype=float)
    y = pd.read_excel("桂山数据.xlsx", usecols="B", skiprows=1, nrows=FJ, header=None).iloc[:, 0].to_numpy(dtype=float)
    VCpCt = pd.read_excel("桂山数据.xlsx", usecols="D:F", skiprows=1, nrows=12, header=None).to_numpy(dtype=float)
    GSFX = pd.read_excel("桂山风向.xlsx", usecols="B", skiprows=1, nrows=186, header=None).iloc[:, 0].to_numpy(dtype=float)
    the = pd.read_excel("桂山风向.xlsx", usecols="A", skiprows=1, nrows=186, header=None).iloc[:, 0].to_numpy(dtype=float)

    Ur = 35.0          # kV
    Vo = 11.3          # m/s
    R1 = 178.3 / 2.0
    R2 = 178.3 / 2.0   # Rotor radius (m), DTU-10MW
    h = 8760.0         # hr

    VV = np.zeros(FJ, dtype=float)
    PZ = 0.0
    Ir = np.zeros(FJ, dtype=float)

    # Adjust wind direction
    the = np.where(the <= 270.0, 270.0 - the, 630.0 - the)

    for i1 in range(len(the)):
        t = GSFX[i1]
        Pz = 0.0  # Total capacity per wind direction
        for i in range(FJ):
            Vs = 0.0
            for j in range(FJ):
                if i != j:
                    S, r1 = area(x[j], y[j], x[i], y[i], the[i1], R1, R2)
                    V = Jensen(R1, R2, r1, S, Vo, VCpCt)
                    Vs += (1.0 - (V / Vo)) ** 2

            VV[i] = Vo * (1.0 - math.sqrt(Vs))
            # Match MATLAB's round-half-away-from-zero for non-negative wind speeds
            rounded_v = math.floor(VV[i] + 0.5)
            matches = np.flatnonzero(VCpCt[:, 0] == rounded_v)
            Cp = VCpCt[matches[0], 1]

            power = 0.5 * 1.205 * Cp * math.pi * (R2 ** 2) * (VV[i] ** 3)
            Pz += power
            Ir[i] += power / (math.sqrt(3.0) * Ur * 1000.0) * t  # Ah

        PZ += t * Pz  # Wh

    PZ1 = PZ / h  # W
    Ir = Ir / h   # A
    return PZ, Ir, PZ1