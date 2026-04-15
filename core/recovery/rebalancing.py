# rebalancing.py

import numpy as np

def softmax_rebalancing(allocation):
    exp_vals = np.exp(allocation)
    return exp_vals / np.sum(exp_vals)


def normalize_rebalancing(allocation):
    total = np.sum(allocation)
    return allocation / total if total > 0 else allocation