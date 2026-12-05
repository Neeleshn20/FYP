import streamlit as st
import pandas as pd
# ---------------- CORE IMPORTS ----------------
from core.data_loader import load_data
from core.scope_engine import get_store_selection, get_department_selection
from core.aggregation_engine import apply_aggregation
from core.phase1_metrics import compute_phase1
from core.graph_engine import render_graph
from core.render_engine import render_metrics_panel
from core.param_config import PARAM_GRID
from core.failure_sweep_engine import run_failure_sweep
# ---------------- FAILURE + REPORTING ----------------
from failure_modes.failure_registry import FAILURES

from core.phase2_report_engine import (
    render_failure_graph,
    render_metric_comparison,
    render_failure_summary,
    render_risk_escalation,
    render_loss_composition
)

from core.phase3_engine import evaluate_all_failures
from core.phase3_renderer import render_phase3_dashboard
from core.degradation_engine import detect_degradation
from core.threshold_engine import analyze_thresholds
from core.behavioral_detection import detect_behavioral_instability
from core.structural_detection import detect_structural_failure

# ---------------- PHASE 4 ----------------
from core.recovery.recovery_engine import apply_root_cause_recovery
from core.recovery.trigger import should_trigger_recovery
from core.recovery.evaluator import compute_metrics as compute_recovery_metrics


def get_column_mapping(df):
    cols = df.columns

    mapping = {}

    # ---------------- DEMAND ----------------
    if "Actual" in cols:
        mapping["demand"] = "Actual"
    elif "Demand" in cols:
        mapping["demand"] = "Demand"
    elif "Weekly_Sales" in cols:
        mapping["demand"] = "Weekly_Sales"
    else:
        raise KeyError(f"No demand column found in {list(cols)}")

    # ---------------- ALLOCATION ----------------
    if "Allocated" in cols:
        mapping["allocation"] = "Allocated"
    elif "Allocation" in cols:
        mapping["allocation"] = "Allocation"
    elif "allocated_inventory" in cols:
        mapping["allocation"] = "allocated_inventory"
    else:
        raise KeyError(f"No allocation column found in {list(cols)}")

    return mapping

# ---------------- APP CONFIG ----------------
st.set_page_config(layout="wide")
st.title("Detection and Analysis of Silent Decision Degradation in AI-Assisted Inventory Decision Systems")

# ---------------- LOAD DATA ----------------
df = load_data()

# ---------------- SIDEBAR: SCOPE ----------------
selected_stores = get_store_selection(st, df)

view_mode = st.sidebar.radio(
    "Analysis Mode",
    ["Custom Selection", "Entire Store View"]
)

selected_depts, available_depts = get_department_selection(
    st, df, selected_stores, view_mode
)

# ---------------- DEBUG PANEL ----------------
with st.expander("🔎 Selected Store–Department Mapping"):
    st.write("Selected Stores:", selected_stores)
    st.write("Departments Available:", available_depts)
    st.write("Count:", len(available_depts))

    store_dept_map = df.groupby("Store")["Dept"].unique().to_dict()

    for store in selected_stores:
        st.write(f"Store {store} → {len(store_dept_map[store])} departments")

# ---------------- ECON PARAMS ----------------
margin = st.sidebar.slider("Gross Margin (%)", 5, 50, 20)
holding_cost = st.sidebar.slider("Holding Cost (%)", 1, 10, 3)

# ---------------- GRAPH LAYERS ----------------
show_actual = st.sidebar.checkbox("Show Actual Demand", True)
show_expected = st.sidebar.checkbox("Show Expected Demand", True)
show_allocated = st.sidebar.checkbox("Show Allocated Inventory", True)
show_loss = st.sidebar.checkbox("Show Weekly Loss", True)
show_service = st.sidebar.checkbox("Show Service Level", False)

# ---------------- FILTER DATA ----------------
filtered_base = df[
    (df["Store"].isin(selected_stores)) &
    (df["Dept"].isin(selected_depts))
].sort_values("Date")

if filtered_base.empty:
    st.warning("No data for selected filters.")
    st.stop()

filtered_view = apply_aggregation(filtered_base.copy(), view_mode)

# ---------------- TABS ----------------
tab1, tab2, tab3, tab4 = st.tabs([
    "Phase 1 — Baseline",
    "Phase 2 — Failure Lab",
    "Phase 3 — System Diagnosis",
    "Phase 4 — Recovery Engine"   
])

# =========================================================
# TAB 1 — BASELINE
# =========================================================
with tab1:

    df_metrics, metrics = compute_phase1(filtered_view, margin, holding_cost)

    render_graph(
        st,
        df_metrics,
        show_actual,
        show_expected,
        show_allocated,
        show_loss,
        show_service
    )

    render_metrics_panel(metrics, df_metrics)

# =========================================================
# TAB 2 — FAILURE LAB
# =========================================================
with tab2:

    st.header("Phase 2 — Failure Injection Laboratory")

    failure_name = st.selectbox(
        "Select Failure Mode",
        list(FAILURES.keys())
    )

    failure_config = FAILURES[failure_name]

    # ---------------- FIX: HANDLE BOTH DESIGNS ----------------
    if isinstance(failure_config, dict):
        failure_function = failure_config["function"]
        param_name = failure_config.get("parameter", None)
        ui_config = failure_config.get("ui", None)
    else:
        # simple function-only registry
        failure_function = failure_config
        param_name = None
        ui_config = None

    param_value = None

    # ---------------- PARAM CONTROL ----------------
    if ui_config is not None:

        control_type = ui_config["type"]

        if control_type == "slider":
            param_value = st.slider(
                ui_config["label"],
                ui_config["min"],
                ui_config["max"],
                ui_config["default"],
                ui_config.get("step", 0.01)
            )

        elif control_type == "number_input":
            param_value = st.number_input(
                ui_config["label"],
                min_value=ui_config["min"],
                max_value=ui_config["max"],
                value=ui_config["default"]
            )

        elif control_type == "checkbox":
            param_value = st.checkbox(
                ui_config["label"],
                value=ui_config["default"]
            )

        elif control_type == "dropdown":
            param_value = st.selectbox(
                ui_config["label"],
                ui_config["options"]
            )

    else:
        st.info("No adjustable parameters for this failure.")

    # ---------------- BASELINE ----------------
    baseline_df, baseline_metrics = compute_phase1(
        filtered_view,
        margin,
        holding_cost
    )

    # ---------------- APPLY FAILURE ----------------
    temp = filtered_base.copy()

    try:
        if param_name is not None:
            temp = failure_function(temp, **{param_name: param_value})
        else:
            temp = failure_function(temp)
    except Exception as e:
        st.error(f"Failure execution error: {e}")
        st.stop()

    temp = apply_aggregation(temp, view_mode)

    failure_df, failure_metrics = compute_phase1(
        temp,
        margin,
        holding_cost
    )

    # ---------------- VISUALIZATION ----------------
    st.markdown("## Baseline vs Failure Behaviour")

    render_failure_graph(
        baseline_df,
        failure_df,
        show_actual,
        show_expected,
        show_allocated,
        show_loss,
        show_service
    )

    st.markdown("## Risk Escalation")
    render_risk_escalation(baseline_metrics, failure_metrics)

    render_metric_comparison(baseline_metrics, failure_metrics)

    st.markdown("## Economic Loss Composition")
    render_loss_composition(baseline_df, failure_df)

    render_failure_summary(baseline_metrics, failure_metrics)

    st.subheader("Service Level vs Time")

    st.line_chart(
        df_metrics.set_index("Date")["service_level"]
    )

    st.subheader("Allocation Volatility vs Time")

    st.line_chart(
        df_metrics.set_index("Date")["allocation_volatility"]
    )

    st.subheader("Cumulative Loss Curve")

    st.line_chart(
        df_metrics.set_index("Date")["cumulative_loss"]
    )


# =========================================================
# PHASE 3 — SYSTEM DIAGNOSIS (FINAL VERSION)
# =========================================================

with tab3:

    # -----------------------------------------------------
    # SYSTEM SUMMARY
    # -----------------------------------------------------

    st.markdown("## 🧠 System Risk Overview")

    # ---------------- RUN FAILURE SWEEP ----------------
    try:
        results_df = run_failure_sweep(
            filtered_base,
            FAILURES,
            PARAM_GRID,
            margin,
            holding_cost,
            view_mode,
            compute_phase1,
            apply_aggregation
        )

        if results_df is None or results_df.empty:
            st.error("No results generated from failure sweep.")
            st.stop()

    except Exception as e:
        st.error(f"Failure Sweep Error: {e}")
        st.stop()
    results_df.to_csv("outputs/results.csv", index=False)

    st.success("Results saved to outputs/results.csv")
    # ---------------- BASELINE ----------------
    _, base_metrics_raw = compute_phase1(
        apply_aggregation(filtered_base, view_mode),
        margin,
        holding_cost
    )

    baseline_metrics = {
        "risk_score": base_metrics_raw["risk_score"],
        "loss_ratio": base_metrics_raw["loss_ratio"],
        "avg_service": base_metrics_raw["avg_service"],
        "mean_volatility": base_metrics_raw.get("mean_volatility", 0),
        "cv_allocation": base_metrics_raw.get("cv_allocation", 0),
        "overstock_ratio": base_metrics_raw.get("overstock_ratio", 0),
        "capital_efficiency": base_metrics_raw.get("capital_efficiency", 1),
        "mape": base_metrics_raw.get("mape", 0)
    }
    # -----------------------------------------------------
    # CLEAN DISPLAY TABLE
    # -----------------------------------------------------

    display_df = results_df[[
        "failure",
        "param",
        "risk_score",
        "loss_ratio",
        "avg_service"
    ]].copy()

    display_df = display_df.rename(columns={
        "failure": "Failure Mode",
        "param": "Parameter",
        "risk_score": "Risk Score",
        "loss_ratio": "Loss Ratio",
        "avg_service": "Service Level"
    })

    display_df["Parameter"] = display_df["Parameter"].astype(str)
    display_df["Parameter"] = display_df["Parameter"].apply(
        lambda x: x.split("=")[-1] if "=" in x else x
    )

    st.subheader("📊 Failure Experiment Table")
    st.dataframe(display_df.sort_values(["Failure Mode", "Parameter"]), height=400)

    # -----------------------------------------------------
    # DEGRADATION CLASSIFICATION
    # -----------------------------------------------------

    st.subheader("🚨 Degradation Classification")

    classification_rows = []

    for _, row in results_df.iterrows():

        current = {
            "risk_score": row["risk_score"],
            "loss_ratio": row["loss_ratio"],
            "avg_service": row["avg_service"],
            "mean_volatility": row["mean_volatility"],
            "cv_allocation": row["cv_allocation"],
            "overstock_ratio": row["overstock_ratio"],
            "capital_efficiency": row["capital_efficiency"],
            "mape": row["mape"]
        }

        status = detect_degradation(baseline_metrics, current)
        behavior_flags = detect_behavioral_instability(current)
        structural_flags = detect_structural_failure(current)

        classification_rows.append({
            "Failure": row["failure"],
            "Parameter": row["param"],
            "Risk Score": round(row["risk_score"], 2),
            "Instability": round(status["total_instability"], 2),
            "Degradation": status["degradation"],
            "Silent": status["silent"],
            "Behavioral Issues": ", ".join(behavior_flags),
            "Structural Issues": ", ".join(structural_flags)
        })

    classification_df = pd.DataFrame(classification_rows)

    classification_df["Parameter"] = classification_df["Parameter"].astype(str)
    classification_df["Parameter"] = classification_df["Parameter"].apply(
        lambda x: x.split("=")[-1] if "=" in x else x
    )

    st.dataframe(classification_df, use_container_width=True)
    degradation_count = classification_df["Degradation"].sum()
    silent_count = classification_df["Silent"].sum()

    # ---------------- TOP METRICS ----------------
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Baseline Risk", f"{baseline_metrics['risk_score']:.2f}")

    with col2:
        st.metric("Max Risk Observed", f"{results_df['risk_score'].max():.2f}")

    

    with col3:
        st.metric("Degradation Cases", int(degradation_count))
    
    col4, col5 = st.columns(2)

    with col4:
        st.metric("Silent Cases", int(silent_count))

    with col5:
        st.metric(
            "Silent %",
            f"{(silent_count / len(classification_df)) * 100:.1f}%"
        )

    # -----------------------------------------------------
    # INSTABILITY VS RISK
    # -----------------------------------------------------

    st.subheader("📈 Instability vs Risk")

    st.line_chart(
        classification_df.set_index("Parameter")[["Risk Score", "Instability"]]
    )

    # -----------------------------------------------------
    # INSTABILITY BREAKDOWN (NEW)
    # -----------------------------------------------------

    st.subheader("🧠 Instability Breakdown")

    breakdown_rows = []

    for _, row in results_df.iterrows():

        behavior_score = (
            (row["mean_volatility"] / 1e6) +
            row["cv_allocation"] * 2
        )

        structure_score = (
            row["overstock_ratio"] +
            (1 - row["capital_efficiency"]) +
            row["mape"]
        )

        breakdown_rows.append({
            "Failure": row["failure"],
            "Param": row["param"],
            "Behavior Score": round(behavior_score, 2),
            "Structure Score": round(structure_score, 2)
        })

    st.dataframe(pd.DataFrame(breakdown_rows))

    # -----------------------------------------------------
    # THRESHOLD ANALYSIS
    # -----------------------------------------------------

    thresholds = analyze_thresholds(results_df)

    st.subheader("🚨 Failure Threshold Analysis")

    for t in thresholds:

        st.markdown(f"### {t['failure']}")

        st.write(f"🟡 Early Degradation At: {t['degradation_start']}")
        st.write(f"🔴 Critical Point: {t['critical_point']}")

        if t["silent_zone"]:
            st.warning(f"⚠ Silent Zone: {t['silent_zone']}")
        else:
            st.success("No silent degradation")

    # -----------------------------------------------------
    # SILENT DEGRADATION
    # -----------------------------------------------------

    st.subheader("⚠ Silent Degradation (Hidden Risk Zones)")

    silent_df = classification_df[classification_df["Silent"] == True]

    if silent_df.empty:
        st.success("No silent degradation detected")
    else:
        grouped = silent_df.groupby("Failure")["Parameter"].apply(list)

        for failure, params in grouped.items():
            st.warning(f"{failure} → {list(set(params))}")

    # 🔥 VISUALIZE SILENT REGION
    st.subheader("🎯 Silent Region Visualization")

    silent_plot = classification_df.copy()
    silent_plot["Silent Flag"] = silent_plot["Silent"].astype(int)

    st.line_chart(
        silent_plot.set_index("Parameter")[["Instability", "Silent Flag"]]
    )

    # -----------------------------------------------------
    # FINAL INSIGHT
    # -----------------------------------------------------

    st.subheader("🧠 Final Insight")

    st.markdown("""
    - Instability increases before service level drops  
    - Silent degradation appears in intermediate regions  
    - Severe failures skip silent phase and directly degrade  

    👉 This confirms that system failure is preceded by hidden instability.
    """)

    # -----------------------------------------------------
    # TOP FAILURES
    # -----------------------------------------------------

    st.markdown("## 🔥 Most Critical Failures")

    top_failures = (
        results_df.sort_values("risk_score", ascending=False)
        .groupby("failure")
        .first()
        .reset_index()
        .head(5)
    )

    for _, row in top_failures.iterrows():
        st.error(f"{row['failure']} → Risk Score: {row['risk_score']:.2f}")


# =========================================================
# TAB 4 — RECOVERY ENGINE (FINAL CORRECT VERSION)
# =========================================================

with tab4:

    st.header("🔁 Phase 4 — Adaptive Recovery Engine")

    # ---------------- FAILURE SELECTION ----------------
    failure_name = st.selectbox(
        "Select Failure for Recovery",
        list(FAILURES.keys()),
        key="recovery_failure"
    )

    failure_config = FAILURES[failure_name]

    if isinstance(failure_config, dict):
        failure_function = failure_config["function"]
        param_name = failure_config.get("parameter", None)
        ui_config = failure_config.get("ui", None)
    else:
        failure_function = failure_config
        param_name = None
        ui_config = None

    param_value = None

    if ui_config is not None:
        if ui_config["type"] == "slider":
            param_value = st.slider(
                ui_config["label"],
                ui_config["min"],
                ui_config["max"],
                ui_config["default"],
                key="recovery_slider"
            )

    # ---------------- BASELINE ----------------
    baseline_df, baseline_metrics = compute_phase1(
        filtered_view, margin, holding_cost
    )

    # ---------------- APPLY FAILURE ----------------
    temp = filtered_base.copy()

    if param_name is not None:
        temp = failure_function(temp, **{param_name: param_value})
    else:
        temp = failure_function(temp)

    temp = apply_aggregation(temp, view_mode)

    failure_df, failure_metrics = compute_phase1(
        temp, margin, holding_cost
    )

    st.subheader("📉 Failure Metrics")
    st.write(failure_metrics)

    # ---------------- ROOT CAUSE ----------------
    current_metrics = {
        "risk_score": failure_metrics["risk_score"],
        "loss_ratio": failure_metrics["loss_ratio"],
        "avg_service": failure_metrics["avg_service"],
        "mean_volatility": failure_metrics["mean_volatility"],
        "cv_allocation": failure_metrics["cv_allocation"],
        "overstock_ratio": failure_metrics["overstock_ratio"],
        "capital_efficiency": failure_metrics["capital_efficiency"],
        "mape": failure_metrics["mape"]
    }

    degradation_status = detect_degradation(baseline_metrics, current_metrics)
    behavior_flags = detect_behavioral_instability(current_metrics)
    structural_flags = detect_structural_failure(current_metrics)

    st.subheader("🧠 Root Cause")
    st.write("Behavioral:", behavior_flags)
    st.write("Structural:", structural_flags)
    st.write("Degradation:", degradation_status["degradation"])

    # ---------------- COLUMN MAPPING ----------------
    col_map = get_column_mapping(failure_df)
    demand_col = col_map["demand"]
    alloc_col = col_map["allocation"]

    # ---------------- TRIGGER ----------------
    trigger = (
        len(behavior_flags) > 0 or
        len(structural_flags) > 0 or
        degradation_status["degradation"]
    )

    if trigger:
        st.error("⚠ Recovery Triggered")
    else:
        st.success("✅ Stable System")

    # ---------------- APPLY RECOVERY ----------------
    if trigger:

        import numpy as np
        import pandas as pd

        # 🔥 IMPORTANT: SAVE BEFORE STATE
        before_df = failure_df.copy()

        allocation = failure_df[alloc_col].values
        demand = failure_df[demand_col].values

        allocation = np.nan_to_num(allocation)
        demand = np.nan_to_num(demand)

        # 🔥 ROOT-CAUSE RECOVERY
        allocation, demand = apply_root_cause_recovery(
            allocation,
            demand,
            behavior_flags,
            structural_flags,
            degradation_status["silent"] or degradation_status["degradation"]
        )

        # 🔥 HYBRID IMPROVEMENT (CRITICAL ADDITION)
        if len(behavior_flags) > 0:
            allocation = 0.8 * allocation + 0.2 * demand

        failure_df[alloc_col] = allocation
        failure_df[demand_col] = demand

        # AFTER STATE
        after_df = failure_df.copy()

        recovered_df, recovered_metrics = compute_phase1(
            after_df, margin, holding_cost
        )

    # ---------------- METRICS ----------------
    st.subheader("📊 Before vs After")
    # ---------------- CLEAN BEFORE / AFTER DISPLAY ----------------
    # ---------------- ENHANCED COMPARISON TABLE ----------------

    metrics_map = {
        "Service Level": "avg_service",
        "Loss Ratio": "loss_ratio",
        "Fill Rate": "fill_rate",
        "Overstock Ratio": "overstock_ratio",
        "Capital Efficiency": "capital_efficiency",
        "Volatility": "mean_volatility",
        "CV Allocation": "cv_allocation",
        "Forecast Risk": "forecast_risk",
        "Volatility Risk": "volatility_risk",
        "Capital Risk": "capital_risk",
        "Risk Score": "risk_score"
    }

    rows = []

    for label, key in metrics_map.items():
        before_val = failure_metrics.get(key, 0)
        after_val = recovered_metrics.get(key, 0)

        improvement = after_val - before_val

        # % improvement (safe)
        pct_change = (
            (improvement / (abs(before_val) + 1e-6)) * 100
            if before_val != 0 else 0
        )

        rows.append({
            "Metric": label,
            "Before": round(before_val, 4),
            "After": round(after_val, 4),
            "Improvement": round(improvement, 4),
            "% Change": round(pct_change, 2)
        })

    comparison = pd.DataFrame(rows)

    st.subheader("📊 Full System Comparison")
    st.dataframe(comparison, use_container_width=True)    
    
    # ---------------- DEBUG ----------------
    before = before_df[alloc_col].values
    after = after_df[alloc_col].values

    st.write("Max Change:", np.max(np.abs(after - before)))

    # ---------------- GRAPHS ----------------

    st.markdown("---")
    st.subheader("📈 Allocation Trend (Before vs After)")

    chart_df = pd.DataFrame({
        "Before": before,
        "After": after
    })

    st.line_chart(chart_df, use_container_width=True)


    # ---------------- DIFFERENCE ----------------

    st.subheader("📉 Allocation Difference (After - Before)")

    diff = after - before

    diff_df = pd.DataFrame({
        "Difference": diff
    })

    st.line_chart(diff_df, use_container_width=True)


    # ---------------- % CHANGE ----------------

    st.subheader("📈 % Change in Allocation")

    pct = (diff / (np.abs(before) + 1e-6)) * 100

    pct_df = pd.DataFrame({
        "% Change": pct
    })

    st.line_chart(pct_df, use_container_width=True)


    # ---------------- SERVICE LEVEL ----------------

    st.subheader("📊 Service Level Comparison")

    service_df = pd.DataFrame({
        "Before": [failure_metrics["avg_service"]],
        "After": [recovered_metrics["avg_service"]]
    })

    st.bar_chart(service_df, use_container_width=True)