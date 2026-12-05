# 📌 System Definition: Decision Integrity Framework for Inventory Systems

---

## 1. System Purpose (FACT)

This system is designed to **analyze, detect, and characterize silent decision degradation** in AI-assisted inventory allocation systems operating under dynamic and uncertain conditions.

The system does NOT aim to optimize decisions.

Instead, it aims to:

* simulate realistic decision environments
* expose degradation under controlled disturbances
* evaluate decision integrity beyond traditional metrics

---

## 2. Core Decision Problem (FACT)

At each decision epoch (weekly), the system determines:

> **Inventory allocation quantity for each Store–Department pair**

The objective is to:

* satisfy service-level requirements
* maintain cost efficiency
* remain stable under demand and lead-time uncertainty

---

## 3. System Inputs (FACT)

The decision system operates on a structured state representation:

### 3.1 Demand State

* historical weekly sales
* rolling demand statistics (mean, variance)
* inferred demand trends

### 3.2 Inventory State

* current allocation levels
* historical stockout signals

### 3.3 Temporal Signals

* holiday indicators
* seasonal position

### 3.4 Store Metadata

* store type
* store size

### 3.5 External Features

* temperature
* fuel price
* CPI
* unemployment
* markdowns

---

## 4. System Outputs (FACT)

### Primary Output

* Inventory allocation quantity per Store–Department–Week

### Secondary Outputs (Analysis Only)

* service level
* allocation volatility
* economic loss (lost sales + overstock)
* forecast error
* system risk score

---

## 5. Definition of a “Good Decision” (DERIVED)

A decision is considered valid if it satisfies:

1. **Service Reliability**
   Meets demand consistently over time

2. **Cost Efficiency**
   Avoids excessive overstock and lost sales

3. **Stability**
   Avoids unnecessary fluctuations

4. **Robustness Under Drift**
   Maintains performance under gradual environmental changes

---

## 6. System Architecture (FACT)

The system follows a modular pipeline:

```text
Data → Baseline Decision → Failure Injection → Evaluation → Risk Analysis → (Detection & Recovery)
```

---

## 7. Functional Components (FACT + TRACEABILITY)

### 7.1 Data Layer

* data loading and preprocessing
* feature aggregation

**Evidence:**

* core/data_loader.py
* core/data_engine.py

---

### 7.2 Baseline Decision System

* rule-based demand estimation
* proportional allocation logic

**Evidence:**

* core/phase1_metrics.py
* notebooks/phase1.ipynb

---

### 7.3 Failure Injection System

* controlled disturbance simulation
* modular failure registry

**Evidence:**

* failure_modes/*
* core/degradation_engine.py
* core/failure_sweep_engine.py

---

### 7.4 Evaluation & Metrics Engine

* service level computation
* economic loss analysis
* volatility tracking

**Evidence:**

* core/aggregation_engine.py
* core/phase2_report_engine.py

---

### 7.5 Risk Engine

* composite system risk scoring

**Evidence:**

* core/risk_engine.py

---

### 7.6 Detection System (Phase 3)

* behavioral anomaly detection
* structural instability detection

**Evidence:**

* core/behavioral_detection.py
* core/structural_detection.py

---

### 7.7 Recovery System (Phase 3)

* trigger mechanisms
* policy correction
* rebalancing
* stabilization

**Evidence:**

* core/recovery/trigger.py
* core/recovery/policy_correction.py
* core/recovery/rebalancing.py
* core/recovery/stabilization.py

---

## 8. Experiment Pipeline (FACT)

The system executes experiments using the following sequence:

```text
1. Load dataset
2. Generate features
3. Compute baseline decisions
4. Inject failure scenario
5. Recompute system behavior
6. Evaluate metrics
7. Compute risk score
8. Analyze degradation patterns
```

---

## 9. Key Assumptions (CRITICAL)

* demand is estimated using historical rolling averages
* no future demand is known
* decision logic is deterministic (baseline system)
* failures are injected synthetically
* system operates at weekly granularity
* no multi-period optimization

---

## 10. Known Limitations (IMPORTANT)

* no real-time streaming data
* simplified inventory dynamics (no lead-time modeling in baseline)
* no reinforcement learning or adaptive policies
* recovery system is rule-based (not learned)
* evaluation depends on simulated disturbances

---

## 11. Ground Truth Constraints (VALIDATION)

* dataset: Walmart retail dataset
* decisions are Store–Department–Week level
* baseline system is intentionally simple
* degradation is induced via controlled failure injection
* detection does NOT use failure labels

---

## 12. System Objective (FINAL)

The final objective of the system is to:

> **Bridge the gap between decision analysis and system design by converting degradation insights into a structured decision integrity framework.**
