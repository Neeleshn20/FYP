# Silent Decision Degradation in AI-Assisted Inventory Decision Systems

> **A Decision Integrity Framework for studying how inventory decision
> systems can become unstable before conventional performance metrics
> show an obvious failure.**

This repository contains the implementation and experimental artefacts
for the project **Detection and Analysis of Silent Decision Degradation
in AI-Assisted Inventory Decision Systems**.

The project investigates a specific reliability problem: a decision
system may continue producing plausible allocations and maintain
apparently acceptable service levels while its internal behaviour
becomes increasingly unstable, inefficient, or misaligned with the
operating environment.

Rather than developing an optimal inventory policy, this work focuses on
**decision integrity**: how to characterize, stress-test, monitor,
diagnose, and attempt to stabilize a decision system under controlled
disturbances.

------------------------------------------------------------------------

## Table of contents

-   [The problem](#the-problem)
-   [What this project builds](#what-this-project-builds)
-   [Framework at a glance](#framework-at-a-glance)
-   [The four phases](#the-four-phases)
-   [Failure scenarios](#failure-scenarios)
-   [Evaluation and detection](#evaluation-and-detection)
-   [Recovery and stabilization](#recovery-and-stabilization)
-   [Dataset](#dataset)
-   [Repository structure](#repository-structure)
-   [Running the application](#running-the-application)
-   [Notebooks and research
    artefacts](#notebooks-and-research-artefacts)
-   [Assumptions and limitations](#assumptions-and-limitations)
-   [Research positioning](#research-positioning)

------------------------------------------------------------------------

## The problem

Inventory decision systems operate in environments shaped by changing
demand, seasonality, holidays, store heterogeneity, and external
economic or environmental signals. A system that performs adequately
under one set of conditions may become less reliable as these conditions
change.

Conventional monitoring often emphasizes visible outcomes such as
service level, prediction error, or economic loss. These indicators are
necessary, but they may not fully describe the behaviour of the decision
process itself.

This project studies **silent decision degradation**: situations in
which behavioural or structural instability begins to increase while
headline operational metrics remain relatively stable.

The central question is:

> **Can changes in decision behaviour and system structure provide
> useful warning signals before conventional performance measures show a
> clear decline?**

The project approaches this as a system-analysis and monitoring problem,
using controlled experiments in an inventory allocation setting.

## What this project builds

The repository implements a modular **Decision Integrity Framework**
with four connected capabilities:

1.  **Characterize the environment** in which repeated inventory
    decisions are made.
2.  **Establish a baseline** decision process and evaluate its
    behaviour.
3.  **Inject controlled failures** and examine their effects on service,
    loss, allocation behaviour, and risk.
4.  **Detect degradation patterns** and apply rule-based recovery and
    stabilization mechanisms.

The framework combines a Streamlit application, Python analysis modules,
Jupyter notebooks, and generated experiment outputs.

## Framework at a glance

``` text
Retail Data
    |
    v
Environment Characterization (Phase 0)
    |
    v
Baseline Inventory Decision System (Phase 1)
    |
    v
Controlled Failure Injection (Phase 2)
    |
    v
Metric Evaluation + Risk Analysis
    |
    v
Degradation Detection and Diagnosis (Phase 3)
    |
    v
Recovery Trigger + Corrective Actions (Phase 4)
    |
    v
Post-Recovery Evaluation
```

The system is designed as a controlled experimental framework. Failure
scenarios are introduced synthetically so that system responses can be
compared against a baseline.

## The four phases

### Phase 0 --- Environment characterization

**Question: What properties of the retail environment matter to decision
reliability?**

The first phase examines the structure and dynamics of the Walmart
retail dataset before introducing a decision policy. The analysis
covers:

-   Store and department heterogeneity.
-   Weekly demand distributions and temporal patterns.
-   Seasonality and holiday-related demand behaviour.
-   External features such as temperature, fuel price, CPI,
    unemployment, and markdowns.
-   Store--department relationships and network-based structural
    analysis.
-   Demand concentration and variation across stores and departments.

Network analyses are used to examine store--department reach, store
similarity, department volatility similarity, and differences in holiday
response.

The purpose of this phase is not to claim that correlation proves causal
dependency. It is to identify patterns and structural characteristics
that motivate later stress tests and monitoring signals.

**Key artefacts:** `notebooks/0_walmart_data_overview.ipynb`,
`0_walmart_data_overview.html`, `phase0.md`, and the network outputs in
`outputs/`.

### Phase 1 --- Baseline decision system

**Question: How does the decision system behave under its reference
operating conditions?**

The application uses a deterministic, rule-based inventory decision
baseline. Historical demand information is used to estimate expected
demand, after which inventory is allocated proportionally within the
selected analysis scope.

The baseline provides the reference against which injected disturbances
are evaluated. It is intentionally kept simple: the objective is to
study the integrity of the decision process under stress, not to claim
an optimal inventory policy.

The evaluation includes measures such as:

-   Service level and fill rate.
-   Unmet demand and overstock.
-   Economic loss, combining lost-sales and holding-cost components.
-   Allocation volatility.
-   Forecast error (including MAPE where defined).
-   Overstock ratio and capital efficiency.
-   Composite risk score.

Economic parameters such as gross margin and holding cost can be
adjusted in the Streamlit interface.

**Key implementation:** `core/phase1_metrics.py`,
`core/aggregation_engine.py`, `core/data_engine.py`, and the baseline
outputs in `outputs/`.

### Phase 2 --- Failure injection laboratory

**Question: How does a fixed decision process respond when its operating
assumptions are disturbed?**

Phase 2 applies controlled perturbations through a modular failure
registry. The failure functions alter the input or decision environment
while allowing the system's response to be evaluated using the same
general metric framework.

The nine registered scenarios are:

  -----------------------------------------------------------------------
  Failure scenario                    Intended disturbance
  ----------------------------------- -----------------------------------
  Signal Delay                        Delayed availability of relevant
                                      signals

  Demand Drift                        Gradual change in demand behaviour

  Holiday Amplification               Distorted holiday-related demand
                                      response

  Cluster Regime Shift                Change in the behaviour of a store
                                      or demand cluster

  Department Coupling Distortion      Distortion of relationships across
                                      departments

  Resource Concentration              Concentration of available
                                      allocation resources

  Feedback Amplification              Amplification of feedback effects

  Systematic Bias                     Persistent directional distortion

  Myopic Decision Policy              Restricted decision lookback /
                                      short-horizon behaviour
  -----------------------------------------------------------------------

The application supports parameterized failure sweeps through
`core/param_config.py` and `core/failure_sweep_engine.py`. The purpose
is to compare how different failure types and severities affect the
decision system.

The registered scenarios describe the available failure modules. The
notebooks and saved outputs document particular experiments; not every
registered scenario should be assumed to have an identical depth of
empirical analysis in every notebook.

**Key implementation:** `failure_modes/`,
`core/failure_sweep_engine.py`, `core/degradation_engine.py`, and
`core/phase2_report_engine.py`.

### Phase 3 --- Degradation detection and diagnosis

**Question: Can the system identify warning signals that are not obvious
from service level alone?**

Phase 3 evaluates registered failure scenarios against baseline metrics
and produces a comparative failure-risk view. The detection logic
combines several perspectives:

-   **Metric-level changes:** changes in risk, service, and loss
    relative to the baseline.
-   **Behavioural indicators:** allocation volatility and coefficient of
    variation.
-   **Structural indicators:** overstock ratio, capital efficiency, and
    forecast error.
-   **Threshold analysis:** identification of parameter regions
    associated with degradation.
-   **Silent-degradation classification:** identification of cases where
    instability and risk increase while service-level change remains
    small.

The current implementation uses explicit heuristic thresholds and a
composite instability calculation. These are transparent,
experiment-specific rules, not a universally calibrated statistical
detector. The resulting labels should therefore be interpreted within
the assumptions and scales of this simulation.

The Streamlit diagnosis view summarizes failure risk, severity, and
silent cases.

**Key implementation:** `core/phase3_engine.py`,
`core/degradation_engine.py`, `core/behavioral_detection.py`,
`core/structural_detection.py`, `core/threshold_engine.py`, and
`core/phase3_renderer.py`.

### Phase 4 --- Recovery and stabilization

**Question: Once a degradation pattern is flagged, can corrective
actions make the resulting decisions more stable?**

Phase 4 implements a rule-based recovery pipeline. Recovery is triggered
when behavioural flags, structural flags, or a silent-degradation flag
are present. The recovery engine then applies a correction path based on
the available diagnosis:

-   **Behavioural correction:** clips large allocation changes and
    applies rolling smoothing.
-   **Structural correction:** applies a softmax-based transformation to
    allocation values.
-   **Silent-degradation correction:** smooths demand using a rolling
    historical average.
-   **Final stabilization:** combines the resulting allocation and
    demand signals.

The repository also contains a risk-dependent policy-correction function
that blends current demand with a historical average. Recovery
evaluation computes service level, unmet demand, overstock, and a
volatility measure for a demand--allocation pair.

These mechanisms are heuristic corrective rules. Their presence
demonstrates an integrated detection-to-recovery workflow; it does not,
by itself, establish that recovery is optimal or that it will improve
every scenario. Any claim of improvement should be tied to the
before/after metrics for the specific experiment.

**Key implementation:** `core/recovery/trigger.py`,
`policy_correction.py`, `rebalancing.py`, `stabilization.py`,
`evaluator.py`, and `recovery_engine.py`.

------------------------------------------------------------------------

## Failure scenarios

The failure registry is defined in `failure_modes/failure_registry.py`.
Each module exposes an `apply` function and is registered under a
descriptive scenario name.

The parameter grid is maintained separately in `core/param_config.py`,
making it possible to run sweeps over selected severity or timing
parameters rather than relying on a single disturbance setting.

This separation is intentional:

-   `failure_modes/` defines how a disturbance is applied.
-   `core/failure_sweep_engine.py` orchestrates parameterized runs.
-   `core/phase2_report_engine.py` presents comparative experiment
    outputs.
-   `core/phase3_engine.py` evaluates failure cases against the
    baseline.

## Evaluation and detection

The project treats decision-system health as multi-dimensional. No
single metric is assumed to capture every failure mode.

  -----------------------------------------------------------------------
  Dimension               Example measures        What it helps reveal
  ----------------------- ----------------------- -----------------------
  Service performance     Service level, fill     Whether demand is being
                          rate, unmet demand      met

  Economic outcome        Lost-sales cost,        Cost associated with
                          holding cost, loss      under- and
                          ratio                   over-allocation

  Decision behaviour      Allocation volatility,  Instability or
                          allocation CV           oscillation in
                                                  decisions

  Allocation structure    Overstock ratio,        Imbalance in resource
                          capital efficiency      allocation

  Predictive alignment    Forecast error / MAPE   Mismatch between
                                                  expected and observed
                                                  demand

  Composite risk          Risk score and          Combined view of
                          instability change      multiple degradation
                                                  signals
  -----------------------------------------------------------------------

The Phase 1 metric calculation in `core/phase1_metrics.py` constructs a
normalized composite risk score from forecast, volatility,
capital-efficiency, and economic-loss components. The degradation
detector in `core/degradation_engine.py` separately compares current
metrics with baseline metrics and applies heuristic conditions for
degradation, severity, and silent cases.

These calculations are implementation-defined. Their thresholds and
weights should be understood as part of this experimental framework, not
as industry-standard constants.

## Recovery and stabilization

The recovery subsystem is deliberately modular so that triggering,
policy correction, rebalancing, stabilization, and evaluation are
separated into individual components.

At a high level:

``` text
Detection Flags
      |
      v
Recovery Trigger
      |
      v
Root-Cause Recovery
  |       |        |
  v       v        v
Behaviour Structural Silent
Correction Correction Correction
  |       |        |
  +-------+--------+
          |
          v
     Stabilization
          |
          v
   Recovery Evaluation
```

The implementation is rule-based and deterministic for a given input. It
is intended as a prototype recovery layer that can be tested and
refined, rather than a learned controller.

------------------------------------------------------------------------

## Dataset

The project uses the Walmart Store Sales dataset, combining historical
weekly sales with store metadata and external features.

  -----------------------------------------------------------------------
  File                                Role
  ----------------------------------- -----------------------------------
  `data/train.csv`                    Historical weekly sales at
                                      Store--Department--Date level

  `data/test.csv`                     Test records supplied with the
                                      dataset

  `data/features.csv`                 Store--Date external features,
                                      including holiday and
                                      economic/environmental variables

  `data/stores.csv`                   Store metadata such as store type
                                      and size
  -----------------------------------------------------------------------

The integrated decision record is at **Store × Department × Week**
granularity. The project documentation reports approximately **421,570**
decision records.

### Important data interpretation

Historical weekly sales are used as an approximation of demand. They are
not a direct observation of unconstrained customer demand: sales can be
affected by stock availability and other operational factors.

The source dataset does not provide a complete inventory-management
record. In particular, it does not provide explicit inventory positions,
replenishment lead times, or a full record of stockout events. The
project therefore constructs a simplified inventory decision simulation
around the available sales data.

The dataset is used for environment characterization, baseline
construction, controlled failure experiments, and degradation analysis.
It is not a live or streaming data source.

------------------------------------------------------------------------

## Repository structure

The main project files are organized as follows:

``` text
FYP/
├── app.py
├── core/
│   ├── data_loader.py
│   ├── data_engine.py
│   ├── aggregation_engine.py
│   ├── phase1_metrics.py
│   ├── graph_engine.py
│   ├── render_engine.py
│   ├── param_config.py
│   ├── failure_sweep_engine.py
│   ├── phase2_report_engine.py
│   ├── phase3_engine.py
│   ├── degradation_engine.py
│   ├── behavioral_detection.py
│   ├── structural_detection.py
│   ├── threshold_engine.py
│   └── recovery/
│       ├── trigger.py
│       ├── policy_correction.py
│       ├── rebalancing.py
│       ├── stabilization.py
│       ├── evaluator.py
│       └── recovery_engine.py
├── failure_modes/
│   ├── failure_registry.py
│   ├── signal_delay.py
│   ├── demand_drift.py
│   ├── holiday_amplification.py
│   ├── cluster_regime_shift.py
│   ├── department_coupling_distortion.py
│   ├── resource_concentration.py
│   ├── feedback_amplification.py
│   ├── systematic_bias.py
│   └── myopic_policy.py
├── data/
│   ├── train.csv
│   ├── test.csv
│   ├── features.csv
│   └── stores.csv
├── notebooks/
│   ├── 0_walmart_data_overview.ipynb
│   ├── phase1.ipynb
│   └── phase2_failure_injection.ipynb
├── outputs/
├── plots/
└── phase0.md
```

The repository also contains supporting reports, exported notebook
views, diagrams, review material, and experiment artefacts. The tree
above highlights the primary application and research components rather
than every file.

------------------------------------------------------------------------

## Running the application

### 1. Clone the repository

``` bash
git clone https://github.com/Neeleshn20/FYP.git
cd FYP
```

### 2. Create and activate a virtual environment

``` bash
python -m venv .venv
```

Windows PowerShell:

``` powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

``` bash
source .venv/bin/activate
```

### 3. Install dependencies

The current repository does not include a pinned `requirements.txt`. The
application imports the following primary third-party packages:

``` bash
pip install streamlit pandas numpy plotly matplotlib
```

For reproducible use, install and test dependencies in a clean
environment and pin the working versions in a dependency file.

### 4. Check the input path

The data loader currently reads:

``` text
outputs/phase1_decisions.csv
```

This path is defined as the default in `core/data_loader.py`. Ensure
that this file exists relative to the repository root before launching
the application. The repository includes generated output artefacts, but
if you regenerate or move them, update the path or the data-loader
configuration accordingly.

### 5. Launch Streamlit

``` bash
streamlit run app.py
```

The application presents four main views:

-   Phase 1 --- Baseline
-   Phase 2 --- Failure Lab
-   Phase 3 --- System Diagnosis
-   Phase 4 --- Recovery Engine

Use the sidebar to select stores and departments, choose the analysis
scope, and adjust the economic parameters and graph layers.

------------------------------------------------------------------------

## Notebooks and research artefacts

The notebooks provide the analytical trail behind the application:

-   `notebooks/0_walmart_data_overview.ipynb` --- environment and
    dataset characterization.
-   `notebooks/phase1.ipynb` --- baseline decision-system analysis.
-   `notebooks/phase2_failure_injection.ipynb` --- controlled failure
    experiments.

Additional artefacts include:

-   `outputs/` --- processed decisions, metrics, and network analysis
    outputs.
-   `plots/` --- generated risk and service-level plots.
-   `phase0.md`, `phas1.md`, and `phase2.md` --- phase-level working
    documentation.
-   Thesis and review documents --- fuller academic motivation,
    methodology, and discussion.

------------------------------------------------------------------------

## Assumptions and limitations

The results should be interpreted within the boundaries of the
simulation.

1.  **Sales as a demand proxy:** Historical sales are treated as an
    approximation of demand, although sales may be constrained by stock
    availability.
2.  **Synthetic disturbances:** Failure scenarios are injected
    programmatically. They are controlled experiments, not observed
    production incidents.
3.  **Simplified inventory dynamics:** The available dataset does not
    contain the complete inventory state, replenishment process, or
    lead-time information needed for a full operational inventory
    simulator.
4.  **Weekly decision granularity:** The framework studies
    Store--Department--Week decisions and does not model continuous or
    real-time operations.
5.  **Heuristic detection:** Risk aggregation, behavioural/structural
    flags, and silent-degradation conditions use explicit formulas and
    thresholds. They are not presented as universally calibrated
    detectors.
6.  **Rule-based recovery:** Corrective actions are hand-designed
    heuristics, not learned policies or formally optimized control
    strategies.
7.  **No deployment claim:** The project is an offline analytical and
    simulation framework. It is not a production inventory-management
    service.

These limitations define the scope of the conclusions and point to
opportunities for future validation with richer operational data,
calibrated detection thresholds, and more realistic inventory dynamics.

## Research positioning

The contribution of this project is the integration of several
perspectives into a single experimental workflow:

-   Environment characterization before decision-system evaluation.
-   Controlled failure injection to study system response.
-   Evaluation beyond a single aggregate performance metric.
-   Behavioural and structural indicators alongside service and economic
    measures.
-   A detection-to-recovery workflow that makes corrective action
    testable.

The framework is intended to help investigate a gap between **what a
system appears to be doing** and **how reliably its decisions are
behaving underneath**.

It does not claim to solve inventory optimization. It provides a
structured way to study the integrity of repeated inventory decisions
under changing conditions.

------------------------------------------------------------------------

## Acknowledgement

This project was developed as a B.Tech Final Year Project in Production
Engineering at the **National Institute of Technology Tiruchirappalli**.

**Project authors:** N. Naga Neelesh and Shreshtha Rai.
