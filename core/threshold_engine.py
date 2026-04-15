import pandas as pd

def analyze_thresholds(results_df):

    threshold_results = []

    # ---------------- GLOBAL BASELINE ----------------
    baseline_row = results_df[results_df["failure"] == "BASELINE"]

    if baseline_row.empty:
        return []  # no baseline → cannot analyze

    base_risk = baseline_row.iloc[0]["risk_score"]
    base_service = baseline_row.iloc[0]["avg_service"]

    # ---------------- LOOP FAILURES ----------------
    for failure, group in results_df.groupby("failure"):

        # skip baseline group
        if failure == "BASELINE":
            continue

        group = group.copy()

        # ---------------- CLEAN PARAM ----------------
        group["param"] = pd.to_numeric(group["param"], errors="coerce")

        # drop invalid params
        group = group.dropna(subset=["param"])

        # sort properly
        group = group.sort_values("param")

        # if nothing left → skip
        if group.empty:
            continue

        degradation_point = None
        critical_point = None
        silent_points = []

        # ---------------- ANALYSIS ----------------
        for _, row in group.iterrows():

            risk_delta = row["risk_score"] - base_risk
            service_delta = row["avg_service"] - base_service

            # 🔴 degradation threshold
            if degradation_point is None and risk_delta > 0.5:
                degradation_point = row["param"]

            # 🔴 critical threshold
            if critical_point is None and risk_delta > 1.5:
                critical_point = row["param"]

            # 🟡 silent degradation
            if (
                0.1 < risk_delta < 1.0 and
                abs(service_delta) < 0.03
            ):
                silent_points.append(row["param"])

        threshold_results.append({
            "failure": failure,
            "degradation_start": degradation_point,
            "critical_point": critical_point,
            "silent_zone": sorted(list(set(silent_points)))
        })

    return threshold_results