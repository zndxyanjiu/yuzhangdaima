import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator


def WindRandomDistrib(N, maxspeed=20):
    x = np.linspace(0, 2 * np.pi, 100000)

    n = np.random.randint(2, 11)
    Y = np.linspace(0.001, 1, n)
    Y = Y[np.random.permutation(n)]
    Y = np.concatenate([Y, [Y[0]]])
    X = np.linspace(0, 2 * np.pi, n + 1)

    func = PchipInterpolator(X, Y)

    f = np.cumsum(func(x) * np.mean(np.diff(x)))
    f = f / np.max(f)

    direction = np.mod(CubicSpline(f, x)(np.random.rand(N)) * 180 / np.pi, 360)

    speed = maxspeed * np.random.randn(N)
    while np.any(speed > maxspeed):
        speed[speed > maxspeed] = 30 * np.random.randn(int(np.sum(speed > maxspeed)))

    return speed, direction