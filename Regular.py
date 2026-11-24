import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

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

plt.figure()
plt.scatter(x[1:], y[1:], s=12, c="k")
plt.scatter(x[0], y[0], c="r")
for j in range(len(x)):
    plt.text(x[j], y[j], str(j + 1))

plt.xlabel("x(m)")
plt.ylabel("y(m)")
K = np.zeros((FJ + 1, FJ + 1), dtype=float)
plt.show()