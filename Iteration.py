import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

iteration = 2000
df = pd.read_excel(
    "Whisker data.xlsx",
    usecols="G,H,I,L",
    skiprows=1,
    nrows=iteration,
    header=None,
)

xx = df.iloc[:, 0].to_numpy()
yy = df.iloc[:, 1].to_numpy()
zz = df.iloc[:, 2].to_numpy()
ww = df.iloc[:, 3].to_numpy()

iters = np.arange(1, iteration + 1)

plt.figure()
plt.plot(iters, xx)
plt.plot(iters, yy)
plt.plot(iters, zz)
plt.plot(iters, ww)
plt.xlabel("No of iterations")
plt.ylabel("Cost/Yuan")
plt.show()