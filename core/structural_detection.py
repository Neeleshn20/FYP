def detect_structural_failure(metrics):

    flags = []

    if metrics["overstock_ratio"] > 0.12:
        flags.append("Inventory Imbalance")

    if metrics["capital_efficiency"] < 0.92:
        flags.append("Capital Misallocation")

    if metrics["mape"] > 0.12:
        flags.append("Demand Regime Shift")

    return flags