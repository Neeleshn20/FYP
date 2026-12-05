# 📁 FYP Project Structure

```
FYP/
│
├── core/
│   ├── recovery/
│   │   ├── evaluator.py
│   │   ├── mapping.py
│   │   ├── policy_correction.py
│   │   ├── rebalancing.py
│   │   ├── recovery_engine.py
│   │   ├── stabilization.py
│   │   ├── trigger.py
│   │
│   ├── aggregation_engine.py
│   ├── behavioral_detection.py
│   ├── data_engine.py
│   ├── data_loader.py
│   ├── degradation_engine.py
│   ├── degradation_report.py
│   ├── failure_analysis.py
│   ├── failure_sweep_engine.py
│   ├── graph_engine.py
│   ├── param_config.py
│   ├── phase1_metrics.py
│   ├── phase2_report_engine.py
│   ├── phase3_engine.py
│   ├── phase3_renderer.py
│   ├── render_engine.py
│   ├── risk_engine.py
│   ├── scope_engine.py
│   ├── structural_detection.py
│   ├── summary_engine.py
│   ├── threshold_engine.py
│
├── data/
│   ├── features.csv
│   ├── stores.csv
│   ├── test.csv
│   ├── train.csv
│
├── failure_modes/
│   ├── __init__.py
│   ├── cluster_regime_shift.py
│   ├── demand_drift.py
│   ├── department_coupling_distortion.py
│   ├── failure_registry.py
│   ├── feedback_amplification.py
│   ├── holiday_amplification.py
│   ├── myopic_policy.py
│   ├── resource_concentration.py
│   ├── signal_delay.py
│   ├── systematic_bias.py
│   ├── utils.py
│
├── notebooks/
│   ├── 0_walmart_data_overview.ipynb
│   ├── phase1.ipynb
│   ├── phase2_failure_injection.ipynb
│
├── outputs/
│   ├── network1_department_reach.csv
│   ├── network1_node_degrees.csv
│   ├── network1_store_dependency.csv
│   ├── phase1_decisions.csv
│   ├── phase1_metrics.csv
│
├── app.py
```


