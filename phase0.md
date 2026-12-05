# 📊 Phase 0: Environment Understanding & Data Analysis

---

## 1. Objective (FACT)

The objective of Phase 0 is to:

> **Understand the structure, behavior, and dependencies of the retail system before designing any decision logic.**

This phase establishes the **environmental reality** in which the decision system operates.

---

## 2. Dataset Overview (FACT)

The analysis is performed on the Walmart retail dataset consisting of:

* weekly sales data (Store–Department level)
* store metadata
* external economic and environmental features

Each data point represents:

> **A weekly observation of demand for a specific Store–Department pair**

---

## 3. Data Preprocessing (FACT)

The following preprocessing steps were performed:

1. Date column converted to datetime format
2. Sorting by:

   * Store
   * Department
   * Date
3. Merging datasets:

   * `train.csv`
   * `features.csv`
   * `stores.csv`
4. Handling missing values in markdown features
5. Ensuring temporal consistency

---

## 4. Structural Analysis of the System (DERIVED)

### 4.1 Store–Department Network

The system is modeled as a **network structure**:

* Nodes → Store–Department pairs
* Edges → implicit relationships via shared demand patterns

---

### 4.2 Degree Distribution

Analysis of node connectivity shows:

* uneven distribution of influence
* presence of highly connected nodes

👉 Indicates **non-uniform system importance**

---

### 4.3 Department Reach

Some departments:

* influence multiple stores
* exhibit broader systemic impact

👉 Suggests **dependency propagation risk**

---

## 5. Demand Behavior Analysis (DERIVED)

### 5.1 Demand Distribution

* demand is **highly skewed**
* few departments contribute disproportionately

---

### 5.2 Temporal Patterns

* strong **seasonality effects**
* visible **holiday spikes**
* irregular fluctuations across stores

---

### 5.3 Variability

* high variance across:

  * stores
  * departments

👉 Indicates need for **robust decision systems**

---

## 6. External Feature Influence (DERIVED)

From features such as:

* Temperature
* Fuel Price
* CPI
* Unemployment
* Markdowns

Observations:

* external factors introduce **non-stationarity**
* demand is influenced by both:

  * internal dynamics
  * external environment

---

## 7. Key System Insights (CRITICAL)

### 7.1 System is Not Independent

Store–Department pairs are:

* interconnected
* influenced by shared external conditions

---

### 7.2 Demand is Non-Stationary

* patterns change over time
* static models will degrade

---

### 7.3 Concentration of Influence

* small subset of nodes dominate system behavior

👉 failure in these nodes can propagate widely

---

### 7.4 High Structural Complexity

* system exhibits:

  * heterogeneity
  * temporal dynamics
  * cross-dependencies

---

## 8. Implications for Decision System Design (DERIVED)

From the above insights:

1. decisions must handle **uncertainty and variability**
2. system must be evaluated under **dynamic conditions**
3. degradation cannot be detected using **simple metrics alone**
4. need for:

   * structural analysis
   * behavioral monitoring

---

## 9. Outputs Generated (TRACEABILITY)

The following outputs were generated:

* `network1_department_reach.csv`
* `network1_node_degrees.csv`
* `network1_store_dependency.csv`

These files quantify:

* network structure
* dependency relationships
* system connectivity

---

## 10. Role of Phase 0 in Overall System (FINAL)

Phase 0 serves as:

> **The foundation for all subsequent phases**

It ensures that:

* the decision system is grounded in real data behavior
* failure scenarios are realistic
* evaluation metrics are meaningful

---

## 11. Evidence (TRACEABILITY)

* notebooks/0_walmart_data_overview.ipynb
* outputs/network1_department_reach.csv
* outputs/network1_node_degrees.csv
* outputs/network1_store_dependency.csv

---

## 12. Summary

Phase 0 transforms raw retail data into:

* a structured environment model
* a networked system representation
* a set of behavioral insights

This enables the design of a system that can:

> **detect and analyze decision degradation in a realistic and complex environment**

---
