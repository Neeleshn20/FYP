# stabilization.py

import numpy as np
import pandas as pd

def rolling_stabilization(allocation, window=3):
    return pd.Series(allocation).rolling(window, min_periods=1).mean().values


def clipped_stabilization(allocation, prev_allocation, threshold=50):
    change = allocation - prev_allocation
    clipped_change = np.clip(change, -threshold, threshold)
    return prev_allocation + clipped_change