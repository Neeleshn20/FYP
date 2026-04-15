# trigger.py


def compute_recovery_intensity(risk_score):
    return min(1.0, risk_score / 100)

def should_trigger_recovery(behavior_flags, structural_flags, silent_flag):
    return (
        len(behavior_flags) > 0 or
        len(structural_flags) > 0 or
        silent_flag
    )