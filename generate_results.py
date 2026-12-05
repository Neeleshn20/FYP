import pandas as pd
import matplotlib.pyplot as plt
import os

# ---------------- IMPORTS ----------------
from core.data_loader import load_data
from core.failure_sweep_engine import run_failure_sweep
from core.phase1_metrics import compute_phase1
from core.aggregation_engine import apply_aggregation
from core.param_config import PARAM_GRID
from failure_modes.failure_registry import FAILURES

# ---------------- SETUP ----------------
os.makedirs("outputs", exist_ok=True)
os.makedirs("plots", exist_ok=True)

# ---------------- LOAD DATA ----------------
df = load_data()

margin = 20
holding_cost = 3
view_mode = "Custom Selection"

# ---------------- RUN FAILURE SWEEP ----------------
print("Running failure sweep...")

results_df = run_failure_sweep(
    df,
    FAILURES,
    PARAM_GRID,
    margin,
    holding_cost,
    view_mode,
    compute_phase1,
    apply_aggregation
)

# ---------------- SAVE RESULTS ----------------
results_df.to_csv("outputs/results.csv", index=False)

print("✅ results.csv generated")
print(results_df.head())

# ---------------- CLEAN DATA ----------------
results_df["param"] = pd.to_numeric(results_df["param"], errors="coerce")
results_df = results_df.dropna(subset=["param", "risk_score"])

# ---------------- GRAPH FUNCTION ----------------
def plot_failure_curves(df, failure_name):
    df_f = df[df["failure"] == failure_name].copy()
    df_f = df_f.sort_values("param")

    if df_f.empty:
        return

    # -------- Risk Plot --------
    plt.figure()
    plt.plot(df_f["param"], df_f["risk_score"], marker='o')
    plt.title(f"Risk vs Parameter ({failure_name})")
    plt.xlabel("Parameter")
    plt.ylabel("Risk Score")
    plt.grid()

    filename = f"plots/risk_{failure_name.replace(' ', '_')}.png"
    plt.savefig(filename, bbox_inches="tight")
    plt.close()

    # -------- Service Plot --------
    plt.figure()
    plt.plot(df_f["param"], df_f["avg_service"], marker='o')
    plt.title(f"Service vs Parameter ({failure_name})")
    plt.xlabel("Parameter")
    plt.ylabel("Service Level")
    plt.grid()

    filename = f"plots/service_{failure_name.replace(' ', '_')}.png"
    plt.savefig(filename, bbox_inches="tight")
    plt.close()


# ---------------- GENERATE ALL GRAPHS ----------------
print("Generating graphs...")

for failure in results_df["failure"].unique():
    plot_failure_curves(results_df, failure)

print("✅ All failure graphs generated")

# ---------------- COMBINED RISK GRAPH ----------------
plt.figure(figsize=(10,6))

for failure in results_df["failure"].unique():
    df_f = results_df[results_df["failure"] == failure].copy()
    df_f = df_f.sort_values("param").reset_index(drop=True)

    plt.plot(
        range(len(df_f)),  # normalized x-axis
        df_f["risk_score"],
        marker='o',
        label=failure
    )

plt.title("Risk Progression Across Failure Modes")
plt.xlabel("Parameter Progression (Normalized)")
plt.ylabel("Risk Score")
plt.legend(fontsize=8)
plt.grid()

plt.savefig("plots/risk_all_failures_clean.png", bbox_inches="tight")
plt.show()

plt.title("Risk vs Parameter Across Failures")
plt.xlabel("Parameter")
plt.ylabel("Risk Score")
plt.legend()
plt.grid()

plt.savefig("plots/risk_all_failures.png", bbox_inches="tight")
plt.close()

print("✅ Combined graph saved")