def detect_degradation(baseline, current):

    # -------------------------
    # BASIC CHANGES
    # -------------------------
    risk_change = current["risk_score"] - baseline["risk_score"]
    service_change = current["avg_service"] - baseline["avg_service"]
    loss_change = current["loss_ratio"] - baseline["loss_ratio"]

    # -------------------------
    # 🟣 CURRENT BEHAVIOR SCORE
    # -------------------------
    behavior_score = (
        (current["mean_volatility"] / 1_000_000) +
        current["cv_allocation"] * 2
    )

    # -------------------------
    # 🔴 CURRENT STRUCTURE SCORE
    # -------------------------
    structure_score = (
        current["overstock_ratio"] +
        (1 - current["capital_efficiency"]) +
        current["mape"]
    )

    # -------------------------
    # 🟣 BASELINE BEHAVIOR
    # -------------------------
    baseline_behavior = (
        (baseline["mean_volatility"] / 1_000_000) +
        baseline["cv_allocation"] * 2
    )

    # -------------------------
    # 🔴 BASELINE STRUCTURE
    # -------------------------
    baseline_structure = (
        baseline["overstock_ratio"] +
        (1 - baseline["capital_efficiency"]) +
        baseline["mape"]
    )

    # -------------------------
    # INSTABILITY CALCULATION
    # -------------------------
    baseline_instability = baseline_behavior + baseline_structure
    current_instability = behavior_score + structure_score

    instability_change = current_instability - baseline_instability

    # -------------------------
    # TOTAL INSTABILITY
    # -------------------------
    total_instability = risk_change + instability_change

    silent = (
        instability_change > 0.15 and
        instability_change < 1.0 and
        risk_change > 0.03 and
        abs(service_change) < 0.03   # 🔥 MUST HAVE
    )

    # safeguard
    if (
        risk_change < 0.01 or
        loss_change > 0.01 or
        instability_change > 1.0
    ):
        silent = False

    # -------------------------
    # GENERAL DEGRADATION
    # -------------------------
    degradation = (
        total_instability > 1 or
        loss_change > 0.01
    )

    # -------------------------
    # SEVERITY
    # -------------------------
    if total_instability < 0.5:
        severity = "STABLE"
    elif total_instability < 1.5:
        severity = "DEGRADED"
    else:
        severity = "CRITICAL"

    return {
        "degradation": degradation,
        "silent": silent,
        "severity": severity,

        # explainability
        "risk_change": risk_change,
        "instability_change": instability_change,
        "total_instability": total_instability,
        "service_change": service_change,
        "loss_change": loss_change
    }