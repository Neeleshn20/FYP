# recovery_engine.py
from .policy_correction import apply_policy_correction
from .stabilization import rolling_stabilization
from .rebalancing import softmax_rebalancing


def apply_root_cause_recovery(
    allocation,
    demand,
    behavior_flags,
    structural_flags,
    silent_flag
):
    import numpy as np
    import pandas as pd

    # ---------------- BEHAVIORAL ----------------
    if len(behavior_flags) > 0:
        prev_alloc = np.roll(allocation, 1)
        prev_alloc[0] = allocation[0]

        change = allocation - prev_alloc
        allocation = prev_alloc + np.clip(change, -0.2 * np.mean(allocation), 0.2 * np.mean(allocation))
        allocation = pd.Series(allocation).rolling(3, min_periods=1).mean().values

    # ---------------- STRUCTURAL ----------------
    elif len(structural_flags) > 0:
        # Prevent overflow (VERY IMPORTANT)
        allocation = allocation - np.max(allocation)

        exp_alloc = np.exp(allocation)
        sum_exp = np.sum(exp_alloc)

        if sum_exp == 0:
            allocation = np.ones_like(allocation)
        else:
            allocation = exp_alloc / sum_exp

        # Scale back to original magnitude
        allocation = allocation * np.sum(np.abs(allocation))

    # ---------------- SILENT ----------------
    elif silent_flag:
        hist_avg = pd.Series(demand).rolling(5, min_periods=1).mean().values
        demand = 0.5 * demand + 0.5 * hist_avg

    # after stabilizer
    allocation = 0.7 * allocation + 0.3 * demand

    return allocation, demand