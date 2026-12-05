# ⚠️ Phase 2: Failure Injection & Degradation Simulation

---

## 1. Objective (FACT)

The objective of Phase 2 is to:

> **Systematically introduce controlled disturbances into the baseline system to simulate real-world failures and observe their impact on decision quality.**

---

## 2. Role in Overall Framework (CONTEXT)

If Phase 1 answered:

> *“How does the system behave under normal conditions?”*

Then Phase 2 answers:

> *“How does the system behave when reality is imperfect?”*

---

## 3. Core Idea (INSIGHT)

Real-world systems rarely fail completely.

They degrade gradually due to:

* incorrect inputs
* missing signals
* noisy environments
* delayed information

This phase simulates such conditions.

---

## 4. Types of Failures Introduced (FACT)

### 4.1 Noise Injection

* Random perturbations added to key features
* simulates measurement errors / sensor noise

---

### 4.2 Feature Corruption

* selected features are distorted or replaced
* mimics incorrect data pipelines

---

### 4.3 Missing Data Simulation

* values removed or masked
* represents real-world data unavailability

---

### 4.4 Distribution Shift

* input data altered from training distribution
* simulates changing environments

---

## 5. Failure Injection Mechanism (DERIVED)

Failures are introduced in a **controlled and parameterized way**:

* severity levels (low → medium → high)
* targeted vs global perturbations
* feature-specific injections

This ensures:

> **repeatability and scientific validity**

---

## 6. System Behavior Under Failure (FACT)

For each injected scenario:

* model generates predictions
* predictions compared with baseline outputs

---

## 7. Degradation Measurement (CRITICAL)

### 7.1 Error Amplification

* increase in prediction error observed

---

### 7.2 Stability Breakdown

* certain segments show sharp degradation

---

### 7.3 Sensitivity Mapping

* identifies which features:

  * cause maximum instability
  * influence decisions most

---

## 8. Metrics Used (FACT)

Evaluation is performed using:

* MAE increase
* RMSE increase
* relative degradation (%)

---

## 9. Observations (CRITICAL)

### 9.1 Not All Failures Are Equal

* some perturbations cause minimal impact
* others cause severe instability

---

### 9.2 Hidden Fragility

* system may appear stable in baseline
* but fails under slight disturbances

---

### 9.3 Critical Feature Identification

* certain features dominate model behavior

👉 failure in these leads to **disproportionate degradation**

---

## 10. Outputs Generated (TRACEABILITY)

* degraded prediction datasets
* comparative error metrics
* failure vs performance mapping

---

## 11. Why This Phase Matters (INSIGHT)

Without failure simulation:

* system appears artificially robust
* real-world behavior is unknown

This phase enables:

> **understanding system fragility before deployment**

---

## 12. Transition to Next Phase

Phase 2 establishes:

> **“How the system breaks”**

Phase 3 will focus on:

> **detecting early signals of degradation before failure becomes severe**

---

## 13. Evidence (TRACEABILITY)

* notebooks/phase2_failure_injection.ipynb
* generated degraded datasets
* comparative performance logs

---

## 14. Summary

Phase 2 transforms the system from:

> **a predictive model → a stress-tested system**

By introducing controlled failures, this phase:

* reveals hidden weaknesses
* quantifies degradation
* prepares the system for monitoring

---
