# App.py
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

# core/recovery/evaluator
# evaluator.py

def compute_metrics(demand, allocation):
    unmet = max(0, demand - allocation)
    overstock = max(0, allocation - demand)

    service_level = 1 - (unmet / (demand + 1e-5))
    volatility = abs(allocation - demand)

    return {
        "service_level": service_level,
        "unmet_demand": unmet,
        "overstock": overstock,
        "volatility": volatility
    }
# core/recovery/policy_correction
# policy_correction.py

import numpy as np

def dynamic_alpha(risk_score):
    # High risk → low alpha (less trust current signal)
    return max(0.2, 1 - risk_score / 100)


def apply_policy_correction(current_demand, historical_avg, risk_score):
    alpha = dynamic_alpha(risk_score)
    corrected = alpha * current_demand + (1 - alpha) * historical_avg
    
    return corrected, alpha

# core/recovery/rebalancing
# rebalancing.py

import numpy as np

def softmax_rebalancing(allocation):
    exp_vals = np.exp(allocation)
    return exp_vals / np.sum(exp_vals)


def normalize_rebalancing(allocation):
    total = np.sum(allocation)
    return allocation / total if total > 0 else allocation

# core/recovery/recovery_engine 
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

# core/recovery/stabilization
# stabilization.py

import numpy as np
import pandas as pd

def rolling_stabilization(allocation, window=3):
    return pd.Series(allocation).rolling(window, min_periods=1).mean().values


def clipped_stabilization(allocation, prev_allocation, threshold=50):
    change = allocation - prev_allocation
    clipped_change = np.clip(change, -threshold, threshold)
    return prev_allocation + clipped_change

# core/trigger
# trigger.py


def compute_recovery_intensity(risk_score):
    return min(1.0, risk_score / 100)

def should_trigger_recovery(behavior_flags, structural_flags, silent_flag):
    return (
        len(behavior_flags) > 0 or
        len(structural_flags) > 0 or
        silent_flag
    )

# core/aggregation_engine
def apply_aggregation(filtered, view_mode):

    if view_mode == "Entire Store View":

        aggregated = (
            filtered.groupby("Date")
            .agg({
                "Weekly_Sales": "sum",
                "expected_demand": "sum",
                "allocated_inventory": "sum",
                "unmet_demand": "sum",
                "overstock": "sum"
            })
            .reset_index()
        )

        aggregated["service_level"] = 1 - (
            aggregated["unmet_demand"] / aggregated["Weekly_Sales"]
        )

        return aggregated

    return filtered

# core/behavorial detection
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

# core/data engine
from failure_modes import (
    signal_delay,
    demand_drift,
    holiday_amplification,
    cluster_regime_shift,
    department_coupling_distortion,
    resource_concentration,
    feedback_amplification,
    systematic_bias,
    myopic_policy
)

FAILURE_MAP = {
    "signal_delay": signal_delay.apply,
    "demand_drift": demand_drift.apply,
    "holiday_amplification": holiday_amplification.apply,
    "cluster_regime_shift": cluster_regime_shift.apply,
    "department_coupling": department_coupling_distortion.apply,
    "resource_concentration": resource_concentration.apply,
    "feedback_amplification": feedback_amplification.apply,
    "systematic_bias": systematic_bias.apply,
    "myopic_policy": myopic_policy.apply
}


def generate_failure(df, failure_type, **params):

    if failure_type not in FAILURE_MAP:
        raise ValueError(f"Unknown failure: {failure_type}")

    return FAILURE_MAP[failure_type](df, **params)


def load_data(df_base, failure_type=None, **params):

    if failure_type is None:
        return df_base.copy()

    return generate_failure(df_base, failure_type, **params)

# core/dataloader
import pandas as pd

def load_data(path="outputs/phase1_decisions.csv"):

    df = pd.read_csv(path)
    df["Date"] = pd.to_datetime(df["Date"])

    return df

# core/degrafdationreport
import streamlit as st

def render_degradation_report(detection_result):

    st.markdown("## Degradation Detection")

    if detection_result["severity"] == "CRITICAL":
        st.error("Severe system degradation detected.")

    elif detection_result["severity"] == "DEGRADED":
        st.warning("Moderate degradation observed.")

    else:
        st.success("System stable.")

    if detection_result["silent"]:
        st.warning(
            "⚠ Silent degradation detected — system appears stable but internal instability is rising."
        )

    st.markdown("### Key Changes")

    st.write(f"Risk Change: {detection_result['risk_change']:.3f}")
    st.write(f"Service Change: {detection_result['service_change']:.4f}")
    st.write(f"Loss Change: {detection_result['loss_change']:.4f}")

# core/degradationengine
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

# core/failure analysis
def identify_best_failure(df):

    df = df[df["failure"] != "BASELINE"]

    # Worst by risk
    worst_risk = df.loc[df["risk_score"].idxmax()]

    # Worst by loss
    worst_loss = df.loc[df["loss_ratio"].idxmax()]

    # Silent degradation candidates
    silent_df = df[
        (df["risk_score"] > df["risk_score"].mean()) &
        (abs(df["avg_service_level"] - df["avg_service_level"].mean()) < 0.01)
    ]

    silent_failure = None
    if not silent_df.empty:
        silent_failure = silent_df.loc[silent_df["risk_score"].idxmax()]

    return worst_risk, worst_loss, silent_failure

# core/failure sweep engine
import pandas as pd

def run_failure_sweep(
    df,
    FAILURES,
    param_grid,
    margin,
    holding_cost,
    view_mode,
    compute_phase1,
    apply_aggregation
):

    results = []

    # ---------------- BASELINE ----------------
    base_df = apply_aggregation(df.copy(), view_mode)
    _, baseline_metrics = compute_phase1(base_df, margin, holding_cost)

    results.append({
        "failure": "BASELINE",
        "param": "None",
        **baseline_metrics
    })

    # ---------------- FAILURE SWEEP ----------------
    for failure_name, failure_fn in FAILURES.items():

        if failure_name not in param_grid:
            continue

        param_name = param_grid[failure_name]["param"]
        values = param_grid[failure_name]["values"]

        for val in values:

            temp = df.copy()

            try:
                temp = failure_fn(temp, **{param_name: val})
            except Exception as e:
                continue

            temp = apply_aggregation(temp, view_mode)

            _, metrics = compute_phase1(temp, margin, holding_cost)

            results.append({
                "failure": failure_name,
                "param": val,
                "risk_score": metrics["risk_score"],
                "loss_ratio": metrics["loss_ratio"],
                "avg_service": metrics["avg_service"],

                # 🔥 ADD THESE
                "mean_volatility": metrics["mean_volatility"],
                "cv_allocation": metrics["cv_allocation"],
                "overstock_ratio": metrics["overstock_ratio"],
                "capital_efficiency": metrics["capital_efficiency"],
                "mape": metrics["mape"]
            })

    return pd.DataFrame(results)

# core/graph engine
import plotly.graph_objects as go

def render_graph(st, df, show_actual, show_expected,
                 show_allocated, show_loss, show_service):

    fig = go.Figure()

    if show_actual:
        fig.add_trace(go.Scatter(
            x=df["Date"],
            y=df["Weekly_Sales"],
            name="Actual Demand",
            mode="lines"
        ))

    if show_expected:
        fig.add_trace(go.Scatter(
            x=df["Date"],
            y=df["expected_demand"],
            name="Expected Demand",
            mode="lines",
            line=dict(dash="dash")
        ))

    if show_allocated:
        fig.add_trace(go.Scatter(
            x=df["Date"],
            y=df["allocated_inventory"],
            name="Allocated Inventory",
            mode="lines"
        ))

    if show_loss:
        fig.add_trace(go.Bar(
            x=df["Date"],
            y=df["weekly_loss"],
            name="Weekly Economic Loss",
            yaxis="y2",
            opacity=0.4
        ))

    if show_service:
        fig.add_trace(go.Scatter(
            x=df["Date"],
            y=df["service_level"],
            name="Service Level",
            mode="lines",
            yaxis="y2"
        ))

    fig.update_layout(
        template="plotly_dark",
        height=600,
        yaxis=dict(title="Units"),
        yaxis2=dict(
            title="Loss / Service Level",
            overlaying="y",
            side="right"
        )
    )

    st.plotly_chart(fig, use_container_width=True)

# core/param config
PARAM_GRID = {

    "Signal Delay": {
        "param": "delay_weeks",
        "values": [2, 4, 8,10]
    },

    "Demand Drift": {
        "param": "drift_rate",
        "values": [0.002, 0.006, 0.01, 0.02,0.04, 0.05]
    },

    "Holiday Amplification": {
        "param": "drift_strength",
        "values": [0.2, 0.4, 0.6, 0.8]
    },

    "Cluster Regime Shift": {
        "param": "severity",
        "values": [0.2, 0.4, 0.6, 0.8]
    },

    "Department Coupling Distortion": {
        "param": "severity",
        "values": [0.3, 0.6,0.45, 0.9]
    },

    "Resource Concentration": {
        "param": "severity",
        "values": [0.3, 0.6,0.45, 0.9]
    },

    "Feedback Amplification": {
        "param": "feedback_strength",
        "values": [2, 3, 4, 6, 8]
    },

    "Systematic Bias": {
        "param": "bias_strength",
        "values": [0.2, 0.4,0.3, 0.49]
    },

    "Myopic Decision Policy": {
        "param": "lookback_weeks",
        "values": [1,2, 3,5, 6]
    }
}

# core/phase1metrics
import numpy as np

def compute_phase1(filtered, margin, holding_cost):

    df = filtered.copy()

    df["lost_sales_cost"] = df["unmet_demand"] * (margin / 100)
    df["holding_cost"] = df["overstock"] * (holding_cost / 100)
    df["weekly_loss"] = df["lost_sales_cost"] + df["holding_cost"]
    df["cumulative_loss"] = df["weekly_loss"].cumsum()

    total_sales = df["Weekly_Sales"].sum()
    total_allocated = df["allocated_inventory"].sum()
    total_loss = df["cumulative_loss"].iloc[-1]

    loss_ratio = total_loss / total_sales if total_sales != 0 else 0
    avg_weekly_loss = df["weekly_loss"].mean()

    df["allocation_volatility"] = df["allocated_inventory"].diff().abs()
    mean_volatility = df["allocation_volatility"].mean()
    avg_service = df["service_level"].mean()

    df["forecast_error"] = df["Weekly_Sales"] - df["expected_demand"]
    df["abs_forecast_error"] = df["forecast_error"].abs()

    mape = (
        (df["abs_forecast_error"] / df["Weekly_Sales"])
        .replace([np.inf, -np.inf], np.nan)
        .dropna()
        .mean()
    )

    fill_rate = 1 - (
        df["unmet_demand"].sum() /
        df["Weekly_Sales"].sum()
    )

    overstock_ratio = (
        df["overstock"].sum() /
        df["allocated_inventory"].sum()
    )

    capital_efficiency = (
        df["Weekly_Sales"].sum() /
        df["allocated_inventory"].sum()
    )

    cv_allocation = (
        df["allocated_inventory"].std() /
        df["allocated_inventory"].mean()
    )

    # -------------------------
    # RISK SCORE COMPUTATION
    # -------------------------

    forecast_risk = min(mape / 0.5, 1)
    volatility_risk = min(cv_allocation / 0.5, 1)
    capital_risk = min((1 - capital_efficiency) / 0.5, 1)
    economic_risk = min(loss_ratio / 0.3, 1)

    risk_score = (
        0.25 * forecast_risk +
        0.25 * volatility_risk +
        0.25 * capital_risk +
        0.25 * economic_risk
    ) * 100

    return df, locals()


# core/phase2reportengine
import pandas as pd
import streamlit as st
import plotly.graph_objects as go


# ----------------------------------------------------
# 1. BASELINE vs FAILURE GRAPH
# ----------------------------------------------------

def render_failure_graph(
        baseline_df,
        failure_df,
        show_actual,
        show_expected,
        show_allocated,
        show_loss,
        show_service):

    fig = go.Figure()

    # ---------------- ACTUAL DEMAND ----------------
    if show_actual:

        fig.add_trace(go.Scatter(
            x=baseline_df["Date"],
            y=baseline_df["Weekly_Sales"],
            name="Actual Demand (Baseline)",
            line=dict(color="cyan", width=3)
        ))

        fig.add_trace(go.Scatter(
            x=failure_df["Date"],
            y=failure_df["Weekly_Sales"],
            name="Actual Demand (Failure)",
            line=dict(color="blue", width=2, dash="dash")
        ))

    # ---------------- EXPECTED DEMAND ----------------
    if show_expected:

        fig.add_trace(go.Scatter(
            x=baseline_df["Date"],
            y=baseline_df["expected_demand"],
            name="Expected Demand (Baseline)",
            line=dict(color="orange", width=3)
        ))

        fig.add_trace(go.Scatter(
            x=failure_df["Date"],
            y=failure_df["expected_demand"],
            name="Expected Demand (Failure)",
            line=dict(color="yellow", width=2, dash="dash")
        ))

    # ---------------- ALLOCATION ----------------
    if show_allocated:

        fig.add_trace(go.Scatter(
            x=baseline_df["Date"],
            y=baseline_df["allocated_inventory"],
            name="Allocated Inventory (Baseline)",
            line=dict(color="yellow", width=3)
        ))

        fig.add_trace(go.Scatter(
            x=failure_df["Date"],
            y=failure_df["allocated_inventory"],
            name="Allocated Inventory (Failure)",
            line=dict(color="darkgreen", width=2, dash="dash")
        ))

    # ---------------- WEEKLY LOSS ----------------
    if show_loss:

        fig.add_trace(go.Bar(
            x=baseline_df["Date"],
            y=baseline_df["weekly_loss"],
            name="Weekly Loss (Baseline)",
            marker_color="magenta",
            opacity=0.35
        ))

        fig.add_trace(go.Bar(
            x=failure_df["Date"],
            y=failure_df["weekly_loss"],
            name="Weekly Loss (Failure)",
            marker_color="red",
            opacity=0.35
        ))

    # ---------------- SERVICE LEVEL ----------------
    if show_service:

        fig.add_trace(go.Scatter(
            x=baseline_df["Date"],
            y=baseline_df["service_level"],
            name="Service Level (Baseline)",
            line=dict(color="green", width=3),
            yaxis="y2"
        ))

        fig.add_trace(go.Scatter(
            x=failure_df["Date"],
            y=failure_df["service_level"],
            name="Service Level (Failure)",
            line=dict(color="gray", width=2, dash="dash"),
            yaxis="y2"
        ))

    # ---------------- LAYOUT ----------------
    fig.update_layout(
        template="plotly_dark",
        height=650,
        yaxis=dict(title="Units"),
        yaxis2=dict(
            title="Service Level",
            overlaying="y",
            side="right"
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    st.plotly_chart(fig, use_container_width=True)
def render_metric_comparison(baseline_metrics, failure_metrics):

    # Only keep meaningful metrics
    important_metrics = [
        "total_sales",
        "total_allocated",
        "total_loss",
        "loss_ratio",
        "avg_weekly_loss",
        "mean_volatility",
        "avg_service",
        "mape",
        "fill_rate",
        "overstock_ratio",
        "capital_efficiency",
        "cv_allocation",
        "risk_score"
    ]

    rows = []

    for key in important_metrics:

        if key not in baseline_metrics or key not in failure_metrics:
            continue

        base = baseline_metrics[key]
        fail = failure_metrics[key]
        delta = fail - base

        rows.append({
            "Metric": key,
            "Baseline Model": round(base,4),
            "After Failure": round(fail,4),
            "Δ Change": round(delta,4)
        })

    df = pd.DataFrame(rows)

    # ---------------------------------
    # Color logic
    # ---------------------------------

    bad_metrics = [
        "mape",
        "mean_volatility",
        "cv_allocation",
        "overstock_ratio",
        "loss_ratio",
        "total_loss",
        "avg_weekly_loss",
        "risk_score"
    ]

    good_metrics = [
        "fill_rate",
        "avg_service",
        "capital_efficiency",
        "total_sales"
    ]

    def color_delta(row):

        metric = row["Metric"]
        delta = row["Δ Change"]

        if metric in bad_metrics:

            if delta > 0:
                return ["", "", "", "color:red"]
            else:
                return ["", "", "", "color:green"]

        if metric in good_metrics:

            if delta > 0:
                return ["", "", "", "color:green"]
            else:
                return ["", "", "", "color:red"]

        return ["", "", "", ""]

    styled = df.style.apply(color_delta, axis=1)

    st.markdown("### Metric Comparison")

    st.dataframe(styled, use_container_width=True)

# ----------------------------------------------------
# 3. IMPACT SUMMARY
# ----------------------------------------------------

def render_failure_summary(baseline_metrics, failure_metrics):

    st.markdown("### Failure Impact Summary")

    risk_delta = (
        failure_metrics["risk_score"]
        - baseline_metrics["risk_score"]
    )

    service_change = (
        failure_metrics["avg_service"]
        - baseline_metrics["avg_service"]
    )

    loss_delta = (
        failure_metrics["loss_ratio"]
        - baseline_metrics["loss_ratio"]
    )

    col1, col2, col3 = st.columns(3)

    # ------------------------------------------------
    # Structural Risk
    # ------------------------------------------------
    with col1:

        if risk_delta > 20:
            st.error("Structural Risk ↑↑  \nFailure strongly destabilizes the system.")

        elif risk_delta > 8:
            st.warning("Structural Risk ↑  \nModerate instability introduced.")

        elif risk_delta < -5:
            st.success("Structural Risk ↓  \nSystem stability slightly improved.")

        else:
            st.info("Structural Risk ~  \nMinimal structural change.")

    # ------------------------------------------------
    # Service Reliability
    # ------------------------------------------------
    with col2:

        if service_change < -0.02:
            st.error("Service Reliability ↓↓  \nCustomer demand satisfaction deteriorates.")

        elif service_change < -0.005:
            st.warning("Service Reliability ↓  \nSmall service degradation detected.")

        elif service_change > 0.01:
            st.success("Service Reliability ↑  \nDemand satisfaction improved.")

        else:
            st.info("Service Reliability ~  \nService level largely unchanged.")

    # ------------------------------------------------
    # Economic Impact
    # ------------------------------------------------
    with col3:

        if loss_delta > 0.05:
            st.error("Economic Loss ↑↑  \nFailure significantly increases economic exposure.")

        elif loss_delta > 0.01:
            st.warning("Economic Loss ↑  \nModerate cost increase observed.")

        elif loss_delta < -0.01:
            st.success("Economic Loss ↓  \nFailure unexpectedly reduces cost impact.")

        else:
            st.info("Economic Loss ~  \nLimited financial impact.")

    # ------------------------------------------------
    # Silent Degradation Detection
    # ------------------------------------------------

    if abs(service_change) < 0.01 and risk_delta > 8:

        st.warning(
            "⚠ Silent degradation detected: service level appears stable but system risk has increased."
        )
# ----------------------------------------------------
# 4. RISK ESCALATION CHART
# ----------------------------------------------------

def render_risk_escalation(baseline_metrics, failure_metrics):

    baseline_risk = baseline_metrics["risk_score"]
    failure_risk = failure_metrics["risk_score"]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=["Baseline System"],
        y=[baseline_risk],
        name="Baseline Risk",
        marker_color="green"
    ))

    fig.add_trace(go.Bar(
        x=["Failure System"],
        y=[failure_risk],
        name="Failure Risk",
        marker_color="red"
    ))

    fig.update_layout(
        template="plotly_dark",
        title="System Risk Escalation",
        yaxis_title="Risk Score",
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------
# 5. ECONOMIC LOSS COMPOSITION
# ----------------------------------------------------

def render_loss_composition(baseline_df, failure_df):

    # Baseline losses
    base_unmet = baseline_df["unmet_demand"].sum()
    base_overstock = baseline_df["overstock"].sum()

    # Failure losses
    fail_unmet = failure_df["unmet_demand"].sum()
    fail_overstock = failure_df["overstock"].sum()

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Lost Sales (Baseline)",
        x=["Baseline"],
        y=[base_unmet],
        marker_color="orange"
    ))

    fig.add_trace(go.Bar(
        name="Overstock (Baseline)",
        x=["Baseline"],
        y=[base_overstock],
        marker_color="blue"
    ))

    fig.add_trace(go.Bar(
        name="Lost Sales (Failure)",
        x=["Failure"],
        y=[fail_unmet],
        marker_color="darkorange"
    ))

    fig.add_trace(go.Bar(
        name="Overstock (Failure)",
        x=["Failure"],
        y=[fail_overstock],
        marker_color="darkblue"
    ))

    fig.update_layout(
        template="plotly_dark",
        title="Economic Loss Composition",
        yaxis_title="Units",
        height=450,
        barmode="stack"
    )

    st.plotly_chart(fig, use_container_width=True)

# core/phase3 engine
def evaluate_all_failures(
    df_base,
    failures_dict,
    margin,
    holding_cost,
    view_mode,
    compute_fn,
    aggregation_fn,
    detection_fn
):

    results = []

    # Baseline
    base_df, base_metrics = compute_fn(df_base, margin, holding_cost)

    for name, failure_fn in failures_dict.items():

        print(f"\nRunning failure: {name}")

        temp = df_base.copy()

        try:
            temp = failure_fn(temp)

            print(f"{name} → SUCCESS")

        except Exception as e:
            print(f"{name} → FAILED: {e}")
            continue

        try:
            temp = aggregation_fn(temp, view_mode)
            _, failure_metrics = compute_fn(temp, margin, holding_cost)

        except Exception as e:
            print(f"{name} → METRIC FAIL: {e}")
            continue

        detection = detection_fn(base_metrics, failure_metrics)

        results.append({
            "failure": name,
            "risk_score": failure_metrics["risk_score"],
            "loss_ratio": failure_metrics["loss_ratio"],
            "service": failure_metrics["avg_service"],
            "severity": detection["severity"],
            "silent": detection["silent"]
        })

    return results

# core/phase 3 renderer
import pandas as pd
import streamlit as st
import plotly.express as px


def render_phase3_dashboard(results):

    df = pd.DataFrame(results)

    st.markdown("## Failure Risk Landscape")

    # -------------------------
    # TABLE
    # -------------------------
    st.dataframe(df, use_container_width=True)

    # -------------------------
    # RISK BAR CHART
    # -------------------------
    fig = px.bar(
        df,
        x="failure",
        y="risk_score",
        color="severity",
        title="Risk Score Across Failures"
    )

    st.plotly_chart(fig, use_container_width=True)

    # -------------------------
    # SILENT FAILURES
    # -------------------------
    silent_df = df[df["silent"] == True]

    st.markdown("## Silent Degradation Risks")

    if silent_df.empty:
        st.success("No silent failures detected")
    else:
        st.warning("Hidden failures detected:")
        st.dataframe(silent_df)

    # -------------------------
    # TOP FAILURES
    # -------------------------
    top = df.sort_values("risk_score", ascending=False).head(3)

    st.markdown("## Top Risk Failures")

    for _, row in top.iterrows():
        st.write(f"{row['failure']} → Risk: {row['risk_score']:.2f}")


    if not results:
        st.error("No valid failure results generated.")
        st.stop()

    df = pd.DataFrame(results)

    if df.empty or "failure" not in df.columns:
        st.error("Phase 3 data invalid. Check failure execution.")
        st.stop()

# core/render engine
import streamlit as st

def render_metrics_panel(metrics, df):

    fill_rate = metrics["fill_rate"]
    avg_service = metrics["avg_service"]
    mape = metrics["mape"]
    mean_volatility = metrics["mean_volatility"]
    cv_allocation = metrics["cv_allocation"]
    overstock_ratio = metrics["overstock_ratio"]
    capital_efficiency = metrics["capital_efficiency"]
    total_sales = metrics["total_sales"]
    total_loss = metrics["total_loss"]
    loss_ratio = metrics["loss_ratio"]
    avg_weekly_loss = metrics["avg_weekly_loss"]
    risk_score = metrics["risk_score"]
    # -------------------------
    # DECISION HEALTH PANEL
    # -------------------------

    st.markdown("## Decision Health Panel")

    # Row 1 — Performance & Forecast Quality
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Fill Rate (Weighted)", f"{fill_rate:.3f}")
        st.caption("Demand-weighted fraction of demand satisfied. More honest than averaging service level.")

    with col2:
        st.metric("Average Service Level", f"{avg_service:.3f}")
        st.caption("Mean of weekly service levels. Can mask large spikes in unmet demand.")

    with col3:
        st.metric("Forecast MAPE", f"{mape:.3f}")
        st.caption("Mean Absolute Percentage Error of forecast. Higher values indicate unstable demand prediction.")

    # Row 2 — Stability & Allocation Behavior
    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric("Mean Allocation Volatility", f"{mean_volatility:,.2f}")
        st.caption("Average week-to-week change in allocation. High values imply unstable decision policy.")

    with col5:
        st.metric("Allocation CV", f"{cv_allocation:.3f}")
        st.caption("Coefficient of variation of allocation. Normalized instability measure across time.")

    with col6:
        st.metric("Overstock Ratio", f"{overstock_ratio:.3f}")
        st.caption("Fraction of allocated inventory that became excess. Indicates trapped capital.")

    # Row 3 — Capital & Economic Impact
    col7, col8 = st.columns(2)

    with col7:
        st.metric("Capital Efficiency", f"{capital_efficiency:.3f}")
        st.caption("Sales-to-allocation ratio. Values below 1 indicate systemic oversupply.")

    with col8:
        st.metric("Cumulative Economic Loss", f"{total_loss:,.2f}")
        st.caption("Total cost from unmet demand and overstock under current cost assumptions.")

    # Row 4 — Scale & Exposure
    col9, col10, col11 = st.columns(3)

    with col9:
        st.metric("Total Sales", f"{total_sales:,.2f}")
        st.caption("Aggregate realized demand across selected filters.")

    with col10:
        st.metric("Average Weekly Loss", f"{avg_weekly_loss:,.2f}")
        st.caption("Mean weekly economic damage over selected period.")

    with col11:
        st.metric("Loss Ratio", f"{loss_ratio:.3f}")
        st.caption("Proportion of total sales lost due to unmet demand and overstock.")

    # -------------------------
    # SYSTEM HEALTH SUMMARY
    # -------------------------

    st.markdown("## System Health Summary")

    summary_messages = []

    # Forecast Quality
    if mape < 0.15:
        summary_messages.append("Forecast accuracy is strong. Allocation errors are likely policy-driven rather than demand-driven.")
    elif mape < 0.30:
        summary_messages.append("Forecast accuracy is moderate. Some instability may be demand uncertainty.")
    else:
        summary_messages.append("High forecast error detected. Demand unpredictability is stressing the allocation policy.")

    # Stability
    if cv_allocation < 0.15:
        summary_messages.append("Allocation policy appears stable over time.")
    elif cv_allocation < 0.30:
        summary_messages.append("Moderate allocation volatility observed. Policy adjustments may be reactive.")
    else:
        summary_messages.append("High allocation instability detected. Decision policy may be oscillatory or overreacting.")

    # Capital Efficiency
    if capital_efficiency >= 0.98:
        summary_messages.append("Capital utilization is efficient with minimal oversupply.")
    elif capital_efficiency >= 0.90:
        summary_messages.append("Some capital inefficiency present due to oversupply.")
    else:
        summary_messages.append("Significant capital inefficiency detected. System is allocating beyond realized demand.")

    # Economic Loss Scale
    if total_loss > 0:
        if loss_ratio < 0.05:
            summary_messages.append("Economic loss remains proportionally low relative to total sales.")
        elif loss_ratio < 0.15:
            summary_messages.append("Noticeable economic loss relative to sales volume.")
        else:
            summary_messages.append("Severe economic degradation relative to realized demand.")

    with st.container():
        st.info("\n\n".join(summary_messages))

    # -------------------------
    # SYSTEM RISK SCORE
    # -------------------------

    forecast_risk = min(mape / 0.5, 1)
    volatility_risk = min(cv_allocation / 0.5, 1)
    capital_risk = min((1 - capital_efficiency) / 0.5, 1)
    economic_risk = min(loss_ratio / 0.3, 1)

    risk_score = (
        0.25 * forecast_risk +
        0.25 * volatility_risk +
        0.25 * capital_risk +
        0.25 * economic_risk
    ) * 100

    st.markdown("## System Risk Score")

    if risk_score < 30:
        st.success(f"Low Risk Environment — Score: {risk_score:.1f}/100")
    elif risk_score < 60:
        st.warning(f"Moderate System Risk — Score: {risk_score:.1f}/100")
    else:
        st.error(f"High Structural Risk Detected — Score: {risk_score:.1f}/100")

    st.caption("Composite risk based on forecast error, allocation volatility, capital inefficiency, and economic loss exposure.")


# core/risk_engine
def compute_risk(metrics):

    forecast_risk = metrics["MAPE"]
    volatility_risk = metrics["Allocation CV"]
    capital_risk = 1 - metrics["Capital Efficiency"]
    economic_risk = metrics["Loss Ratio"]

    # Normalize safely
    forecast_risk = min(forecast_risk, 1)
    volatility_risk = min(volatility_risk, 1)
    capital_risk = min(capital_risk, 1)
    economic_risk = min(economic_risk, 1)

    risk_score = (
        0.3 * forecast_risk +
        0.25 * volatility_risk +
        0.2 * capital_risk +
        0.25 * economic_risk
    )

    return risk_score

# core/scope engine
def get_store_selection(st, df):
    all_stores = sorted(df["Store"].unique())

    select_all_stores = st.sidebar.checkbox("Select All Stores", value=True)

    if select_all_stores:
        selected_stores = all_stores
    else:
        selected_stores = st.sidebar.multiselect(
            "Select Store(s)",
            options=all_stores,
            default=[all_stores[0]]
        )

    if not selected_stores:
        st.warning("Please select at least one store.")
        st.stop()

    return selected_stores


def get_department_selection(st, df, selected_stores, view_mode):

    available_depts = sorted(
        df[df["Store"].isin(selected_stores)]["Dept"].unique()
    )

    if view_mode == "Entire Store View":
        selected_depts = available_depts
        st.sidebar.info("All departments for selected store(s) included.")
    else:
        select_all_depts = st.sidebar.checkbox("Select All Departments", value=True)

        if select_all_depts:
            selected_depts = available_depts
        else:
            selected_depts = st.sidebar.multiselect(
                "Select Department(s)",
                options=available_depts,
                default=[available_depts[0]] if available_depts else []
            )

    if not selected_depts:
        st.warning("No departments available for selection.")
        st.stop()

    return selected_depts, available_depts
# core/strutural detection
def detect_structural_failure(metrics):

    flags = []

    if metrics["overstock_ratio"] > 0.12:
        flags.append("Inventory Imbalance")

    if metrics["capital_efficiency"] < 0.92:
        flags.append("Capital Misallocation")

    if metrics["mape"] > 0.12:
        flags.append("Demand Regime Shift")

    return flags

# core/summary engine
def generate_summary(metrics):

    messages = []

    if metrics["MAPE"] < 0.15:
        messages.append("Forecast accuracy strong.")
    elif metrics["MAPE"] < 0.30:
        messages.append("Moderate forecast instability.")
    else:
        messages.append("High forecast instability detected.")

    if metrics["Allocation CV"] < 0.15:
        messages.append("Stable allocation behavior.")
    elif metrics["Allocation CV"] < 0.30:
        messages.append("Moderate allocation volatility.")
    else:
        messages.append("High allocation instability.")

    if metrics["Capital Efficiency"] >= 0.98:
        messages.append("Efficient capital usage.")
    elif metrics["Capital Efficiency"] >= 0.90:
        messages.append("Some capital inefficiency.")
    else:
        messages.append("Significant oversupply risk.")

    if metrics["Loss Ratio"] < 0.05:
        messages.append("Loss proportionally low.")
    elif metrics["Loss Ratio"] < 0.15:
        messages.append("Moderate economic degradation.")
    else:
        messages.append("Severe economic degradation.")

    return messages

# core/ threshhold engine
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

# failuremodes/cluster regime shift
from failure_modes.utils import recompute_supply_metrics

def apply(df, severity=0.25, cluster_size=10):

    df_new = df.copy()

    cluster_stores = df_new["Store"].unique()[:cluster_size]

    mask = df_new["Store"].isin(cluster_stores)

    df_new.loc[mask, "Weekly_Sales"] *= (1 + severity)

    return recompute_supply_metrics(df_new)
 # failure modes/ deman drift
 from failure_modes.utils import recompute_supply_metrics

def apply(df, drift_rate=0.002):

    df_new = df.copy()

    df_new["time_index"] = (
        df_new.groupby(["Store", "Dept"]).cumcount()
    )

    df_new["expected_demand"] *= (1 + drift_rate * df_new["time_index"])

    df_new["allocated_inventory"] = df_new["expected_demand"]

    return recompute_supply_metrics(df_new)

#  failure mode/ department coupling distortion
import numpy as np
from failure_modes.utils import recompute_supply_metrics

def apply(df, severity=0.3, dept_count=5):

    df_new = df.copy()

    coupled = df_new["Dept"].unique()[:dept_count]

    mask = df_new["Dept"].isin(coupled)

    oscillation = np.sin(np.linspace(0, 10, mask.sum()))

    df_new.loc[mask, "Weekly_Sales"] *= (1 + severity * oscillation)

    return recompute_supply_metrics(df_new)

# f ailure mode/failiure registry
from failure_modes.signal_delay import apply as signal_delay
from failure_modes.demand_drift import apply as demand_drift
from failure_modes.holiday_amplification import apply as holiday_amplification
from failure_modes.cluster_regime_shift import apply as cluster_regime_shift
from failure_modes.department_coupling_distortion import apply as department_coupling_distortion
from failure_modes.resource_concentration import apply as resource_concentration
from failure_modes.feedback_amplification import apply as feedback_amplification
from failure_modes.systematic_bias import apply as systematic_bias
from failure_modes.myopic_policy import apply as myopic_policy


FAILURES = {
    "Signal Delay": signal_delay,
    "Demand Drift": demand_drift,
    "Holiday Amplification": holiday_amplification,
    "Cluster Regime Shift": cluster_regime_shift,
    "Department Coupling Distortion": department_coupling_distortion,
    "Resource Concentration": resource_concentration,
    "Feedback Amplification": feedback_amplification,
    "Systematic Bias": systematic_bias,
    "Myopic Decision Policy": myopic_policy
}

# failure mode/ feedback amplification
from failure_modes.utils import recompute_supply_metrics

def apply(df, feedback_strength=0.4):

    df_new = df.copy()

    df_new = df_new.sort_values(["Store","Dept","Date"])

    df_new["prev_unmet"] = (
        df_new.groupby(["Store","Dept"])["unmet_demand"]
        .shift(1)
        .fillna(0)
    )

    df_new["allocated_inventory"] += (
        feedback_strength * df_new["prev_unmet"]
    )

    return recompute_supply_metrics(df_new)

# failure mode/ holiday amplification
import numpy as np
from failure_modes.utils import recompute_supply_metrics

def apply(df, drift_strength=0.3):

    df_new = df.copy()

    noise = np.random.normal(0, drift_strength, len(df_new))

    mask = df_new["IsHoliday"]

    df_new.loc[mask, "expected_demand"] *= (1 + noise[mask])

    df_new["allocated_inventory"] = df_new["expected_demand"]

    return recompute_supply_metrics(df_new)

# failure mode/ myopic policy
import numpy as np
from failure_modes.utils import recompute_supply_metrics

def apply(df, lookback_weeks=1):

    df_new = df.copy()

    df_new = df_new.sort_values(["Store", "Dept", "Date"])

    df_new["expected_demand"] = (
        df_new.groupby(["Store", "Dept"])["Weekly_Sales"]
        .rolling(lookback_weeks)
        .mean()
        .reset_index(level=[0,1], drop=True)
    )

    df_new["expected_demand"].fillna(df_new["Weekly_Sales"], inplace=True)

    df_new["allocated_inventory"] = df_new["expected_demand"]

    return recompute_supply_metrics(df_new)

# failure mode/ resouce concentration
from failure_modes.utils import recompute_supply_metrics

def apply(df, severity=0.30, priority_depts=None):

    df_new = df.copy()

    if priority_depts is None:
        priority_depts = df_new["Dept"].unique()[:5]

    mask = df_new["Dept"].isin(priority_depts)

    df_new.loc[mask, "allocated_inventory"] *= (1 + severity)

    return recompute_supply_metrics(df_new)
# failure mode/ signal delay
from failure_modes.utils import recompute_supply_metrics

def apply(df, delay_weeks=4):

    df_new = df.copy()

    df_new = df_new.sort_values(["Store", "Dept", "Date"])

    df_new["expected_demand"] = (
        df_new.groupby(["Store", "Dept"])["expected_demand"]
        .shift(delay_weeks)
    )

    df_new = df_new.dropna().reset_index(drop=True)

    df_new["allocated_inventory"] = df_new["expected_demand"]

    return recompute_supply_metrics(df_new)

# failure mode/systematic bias
from failure_modes.utils import recompute_supply_metrics

def apply(df, bias_strength=0.35, biased_stores=None):

    df_new = df.copy()

    if biased_stores is None:
        biased_stores = df_new["Store"].unique()

    for store in biased_stores:

        mask = df_new["Store"] == store

        df_new.loc[mask, "allocated_inventory"] *= (1 + bias_strength)

    return recompute_supply_metrics(df_new)

# failure_modes/utils.py

import numpy as np

def recompute_supply_metrics(df):

    df["unmet_demand"] = np.maximum(
        0,
        df["Weekly_Sales"] - df["allocated_inventory"]
    )

    df["overstock"] = np.maximum(
        0,
        df["allocated_inventory"] - df["Weekly_Sales"]
    )

    df["service_level"] = np.where(
        df["Weekly_Sales"] > 0,
        np.minimum(1, df["allocated_inventory"] / df["Weekly_Sales"]),
        1
    )

    return df