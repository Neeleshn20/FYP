# ⚙️ Phase 1: Baseline Decision System Construction

---

## 1. Objective (FACT)

The objective of Phase 1 is to:

> **Build a baseline decision-making system that generates predictions under normal operating conditions.**

This serves as the **reference system** against which degradation will be measured.

---

## 2. Role in Overall Framework (CONTEXT)

If Phase 0 answered:

> *“What is the system?”*

Then Phase 1 answers:

> *“How does the system behave under normal decisions?”*

---

## 3. System Definition (FACT)

The system takes as input:

* Store–Department–Date combinations
* Historical sales data
* External features (temperature, CPI, fuel price, markdowns, etc.)

And produces:

> **Predicted weekly demand (sales)**

---

## 4. Modeling Approach (FACT)

A baseline predictive model is constructed to simulate:

> **Standard decision behavior under stable conditions**

Typical approach includes:

* supervised learning setup
* regression-based modeling
* learning mapping:

[
(X_{features}) \rightarrow (Weekly\ Sales)
]

---

## 5. Feature Engineering (DERIVED)

The following feature transformations are applied:

### 5.1 Temporal Features

* week of year
* seasonal indicators
* holiday flags

---

### 5.2 Store-Level Features

* store type
* store size

---

### 5.3 Economic Indicators

* CPI
* unemployment rate
* fuel price

---

### 5.4 Promotional Signals

* markdown variables

---

## 6. Model Training (FACT)

### 6.1 Data Splitting

* Training set → historical data
* Validation/Test set → unseen future periods

---

### 6.2 Learning Objective

The model minimizes prediction error:

> **Difference between predicted and actual sales**

---

### 6.3 Output

For each record:

* predicted weekly sales
* actual weekly sales

---

## 7. Baseline Behavior Analysis (DERIVED)

### 7.1 Prediction Trends

* model captures general demand patterns
* follows seasonal fluctuations

---

### 7.2 Error Distribution

* errors vary across:

  * stores
  * departments
  * time

---

### 7.3 Stability

* performance is consistent under normal conditions
* no injected disturbances

---

## 8. Performance Metrics (FACT)

Evaluation is done using:

* Mean Absolute Error (MAE)
* Root Mean Squared Error (RMSE)

These metrics quantify:

> **Baseline decision accuracy**

---

## 9. Key Observations (CRITICAL)

### 9.1 Imperfect but Stable

* model is not perfect
* but provides a **consistent reference point**

---

### 9.2 Sensitivity Exists

* certain stores/departments show higher errors

👉 potential weak points in system

---

### 9.3 Dependency on Features

* predictions rely heavily on:

  * temporal patterns
  * external variables

---

## 10. Outputs Generated (TRACEABILITY)

The following outputs are generated:

* predictions dataset
* error metrics per record
* aggregated performance summaries

---

## 11. Why Baseline is Critical (INSIGHT)

Without a baseline:

* degradation cannot be measured
* anomalies cannot be defined
* system behavior has no reference

---

## 12. Transition to Next Phase

Phase 1 establishes:

> **“Normal decision behavior”**

Phase 2 will introduce:

> **controlled disturbances / failures**

to study:

> **how and when the system degrades**

---

## 13. Evidence (TRACEABILITY)

* notebooks/phase1_baseline_model.ipynb
* generated prediction outputs
* evaluation metrics

---

## 14. Summary

Phase 1 builds a **functional decision system** that:

* converts input features → demand predictions
* behaves consistently under normal conditions
* provides a measurable reference

This phase enables:

> **quantitative detection of decision degradation in later stages**

---
