import numpy as np


def reflect(x, xmin, xmax, popsize, dim, v=None):
    """
    Reflect particle positions back into [xmin, xmax] and zero velocity for reflected particles
    (or all particles if `v` is not provided).
    """
    x = np.asarray(x, dtype=float).copy()
    xmin_arr = np.broadcast_to(np.asarray(xmin, dtype=float), (popsize, dim))
    xmax_arr = np.broadcast_to(np.asarray(xmax, dtype=float), (popsize, dim))
    span = xmax_arr - xmin_arr

    # Lower than xmin
    need_lower = (xmin_arr - x) > 0.0
    refl_lower = np.where(need_lower, np.mod(xmin_arr - x, span), 0.0)
    x = np.where(need_lower, xmin_arr, x) + refl_lower

    # Larger than xmax
    need_upper = (xmax_arr - x) < 0.0
    refl_upper = np.where(need_upper, np.mod(x - xmax_arr, span), 0.0)
    x = np.where(need_upper, xmax_arr, x) - refl_upper

    # Clamp velocity
    if v is not None:
        v = np.asarray(v, dtype=float).copy()
        v = np.where(need_lower | need_upper, 0.0, v)
    else:
        v = np.zeros((popsize, dim), dtype=float)

    return x, v