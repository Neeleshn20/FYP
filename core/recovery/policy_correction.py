# policy_correction.py

import numpy as np

def dynamic_alpha(risk_score):
    # High risk → low alpha (less trust current signal)
    return max(0.2, 1 - risk_score / 100)


def apply_policy_correction(current_demand, historical_avg, risk_score):
    alpha = dynamic_alpha(risk_score)
    corrected = alpha * current_demand + (1 - alpha) * historical_avg
    
    return corrected, alpha