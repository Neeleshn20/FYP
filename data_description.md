# 📊 Data Description: Inventory Decision System Dataset

---

## 1. Dataset Overview (FACT)

The project utilizes a **retail supply chain dataset (Walmart)** consisting of historical sales, store metadata, and external economic/environmental features.

The dataset is structured to support:

* time-series demand analysis
* store–department level decision modeling
* feature-driven system state estimation

---

## 2. Data Files Used (FACT + TRACEABILITY)

### 2.1 `train.csv`

**Purpose:**
Primary dataset used for modeling, simulation, and decision generation.

**Description:**
Contains historical weekly sales data for each Store–Department pair.

**Key Fields:**

* `Store` → store identifier
* `Dept` → department identifier
* `Date` → weekly timestamp
* `Weekly_Sales` → actual observed demand
* `IsHoliday` → holiday indicator

**Usage in System:**

* demand estimation (rolling averages)
* baseline decision computation
* degradation analysis

---

### 2.2 `test.csv`

**Purpose:**
Reserved dataset for validation and consistency checks.

**Description:**
Contains similar structure to training data but without complete labels.

**Usage in System:**

* optional validation of decision behavior
* sanity checking of pipeline

---

### 2.3 `features.csv`

**Purpose:**
Provides exogenous variables influencing demand behavior.

**Description:**
Contains time-dependent external features at Store–Date level.

**Key Fields:**

* `Temperature`
* `Fuel_Price`
* `CPI`
* `Unemployment`
* `MarkDown1–5`
* `IsHoliday`

**Usage in System:**

* feature aggregation for decision state
* capturing environmental and economic influence
* improving realism of simulation

---

### 2.4 `stores.csv`

**Purpose:**
Provides static metadata about stores.

**Description:**
Contains store-level attributes.

**Key Fields:**

* `Store` → identifier
* `Type` → store category
* `Size` → store capacity proxy

**Usage in System:**

* contextual decision inputs
* heterogeneity modeling across stores

---

## 3. Data Integration Process (FACT)

The datasets are merged to create a unified decision-level dataset.

### Steps:

1. Aggregate `features.csv` to **Store–Date resolution**
2. Merge with `train.csv` on:

   * Store
   * Date
3. Join `stores.csv` on:

   * Store
4. Ensure **unique Store–Department–Date records**

---

## 4. Final Data Representation (FACT)

Each record in the processed dataset corresponds to:

> **One decision instance: (Store, Department, Week)**

---

### Structure:

* Store ID
* Department ID
* Date (weekly)
* Weekly Sales (demand)
* Holiday Indicator
* External Features
* Store Metadata

---

## 5. Data Characteristics (DERIVED)

From Phase 0 analysis:

* **High structural coupling** across stores and departments
* **Heterogeneous demand patterns** across stores
* **Concentration of demand** in a small subset of departments
* **Store-specific behavioral responses** (e.g., holidays)

---

## 6. Data Resolution and Scale (FACT)

* Temporal granularity: **Weekly**
* Spatial granularity: **Store × Department**
* Total decision records: **~421,570**

---

## 7. Data Assumptions (CRITICAL)

* historical sales approximate true demand
* no missing weeks in time series
* external features are correctly aligned with dates
* store metadata remains static
* demand is observed without measurement noise

---

## 8. Known Limitations (IMPORTANT)

* no explicit inventory levels or stock data
* no lead-time information
* no pricing or promotion control variables
* exogenous features may contain noise or missing values
* dataset represents historical behavior, not real-time streaming

---

## 9. Role of Data in the System (FINAL)

The dataset serves as:

1. **Environment representation** (Phase 0)
2. **Input state for decision system** (Phase 1)
3. **Baseline for failure injection** (Phase 2)
4. **Reference for degradation analysis and detection** (Phase 3)

---

## 10. Evidence (TRACEABILITY)

* data/train.csv
* data/test.csv
* data/features.csv
* data/stores.csv
* notebooks/0_walmart_data_overview.ipynb

---

## 11. Summary

The dataset provides a **structured, multi-dimensional representation of a real-world retail system**, enabling:

* realistic simulation of decision-making
* controlled experimentation with failure scenarios
* analysis of decision degradation under dynamic conditions
