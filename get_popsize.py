def get_popsize(func_num):
    """Return initial population size for benchmark function `func_num` (1-based ID: 1..16)."""
    popsize_all = [1000, 100] + [2000] * 14
    return popsize_all[func_num - 1]