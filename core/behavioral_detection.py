def detect_behavioral_instability(metrics):

    flags = []

    if metrics["mean_volatility"] > 800_000:
        flags.append("High Volatility")

    if metrics["cv_allocation"] > 0.12:
        flags.append("Oscillation Detected")

    if (
        metrics["mean_volatility"] > 700_000 and
        metrics["cv_allocation"] > 0.1
    ):
        flags.append("Behavioral Instability")

    return flags