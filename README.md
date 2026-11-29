# InsiderShield

InsiderShield is a cybersecurity prototype for explainable insider-threat risk analysis from employee audit logs. The project focuses on generating synthetic activity data

## My module responsibilities

This project phase focuses on the modules assigned to the author:

- Synthetic employee profile and audit-log generation
- Data loading and validation
- Behavioral baseline creation
- Explainable anomaly detection
- Unit tests and evaluation support
- Interface compatibility for the downstream risk engine

This work intentionally does not implement the final risk score. It produces anomaly records and evidence that are passed to another developer's risk engine.

## Project structure

```text
InsiderShield/
├── data/
│   ├── generate_logs.py
│   ├── synthetic_audit_logs.csv
│   ├── employee_profiles.csv
│   └── data_dictionary.md
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── baseline.py
│   └── anomaly_detector.py
├── tests/
│   ├── test_data_loader.py
│   ├── test_baseline.py
│   └── test_anomaly_detector.py
├── reports/
│   └── detection_summary.md
├── requirements.txt
├── README.md
└── data/detected_anomalies.csv
```

## Dataset schema

The synthetic audit log includes:

- `event_id`: unique event identifier
- `timestamp`: event timestamp
- `employee_id`: employee identifier
- `department`: employee department
- `role`: employee role
- `event_type`: login, file access, download, upload, logout, etc.
- `resource`: accessed resource or system object
- `source_ip`: source network address
- `device_id`: used device
- `status`: success or failure
- `bytes_transferred`: transferred data in bytes
- `sensitivity`: public/internal/confidential/restricted
- `scenario_label`: synthetic scenario label used only for evaluation

## Synthetic scenario generation

The data generator creates approximately 60 employees and approximately 12,500 synthetic events across multiple days. It includes routine activity and pre-defined suspicious cases:

- unusual login time
- new device
- unusual IP
- large transfer
- sensitive file access
- repeated failed logins
- correlated activity
- legitimate overtime and approved unusual activity

For dashboard demonstrations, the generated 60-employee dataset has three
behavioral cohorts: EMP001-EMP010 have low-risk activity, EMP011-EMP020 have
medium-risk activity, and EMP021-EMP060 have high-risk activity. The risk engine
classifies the final cohort as High or Critical based on detected signals. These
are synthetic activity patterns, not labels consumed by the detector.

The `scenario_label` field exists only for evaluation and is not used by the detection logic.

## Behavioral baseline methodology

Employee baselines now use a chronological train/evaluation split:

- sort audit logs by timestamp
- build baselines on an earlier historical window only
- freeze those baselines before evaluation
- evaluate later events without allowing future data to influence the baseline
- exclude `scenario_label` from all baseline and detection logic

This avoids information leakage and keeps the model aligned with realistic deployment conditions.

## Anomaly detection methodology

The anomaly engine is a rule-based explainable detector. It checks:

1. unusual login time
2. new device
3. unusual source IP
4. large data transfer
5. sensitive resource access
6. repeated failed logins
7. sudden activity increase
8. correlated unusual behaviour

Each anomaly record includes a description and dynamic evidence derived from the event and historical baseline values. Severity is a signal of anomaly strength, not malicious intent.

## Detection output format

The detector returns a list of dictionaries, each with:

- `employee_id`
- `event_id`
- `timestamp`
- `anomaly_type`
- `severity`
- `description`
- `evidence`

Example:

```python
from src.anomaly_detector import detect_anomalies

anomalies = detect_anomalies(logs, baselines)
```

## Risk engine integration

Ritwik's risk engine should consume the detector's output directly. The expected integration pattern is:

```python
from src.data_loader import load_audit_logs, load_employee_profiles
from src.baseline import build_employee_baselines, chronological_train_test_split
from src.anomaly_detector import detect_anomalies

logs = load_audit_logs("data/synthetic_audit_logs.csv")
profiles = load_employee_profiles("data/employee_profiles.csv")
historical_logs, evaluation_logs = chronological_train_test_split(logs, history_days=14)
baselines = build_employee_baselines(historical_logs, profiles)
anomalies = detect_anomalies(evaluation_logs, baselines)
```

This module intentionally stops at explainable anomaly detection and does not create the final scoring logic.

## Installation

```bash
cd InsiderShield
python3 -m pip install -r requirements.txt
```

## Execution commands

Generate synthetic data:

```bash
cd InsiderShield
python3 -m data.generate_logs
```

Run the anomaly pipeline:

```bash
cd InsiderShield
python3 -m src.anomaly_detector
```

Run tests:

```bash
cd InsiderShield
python3 -m pytest -v
```

## Testing

The unit tests cover:

- successful CSV loading
- invalid schemas
- invalid timestamp handling
- duplicate event detection
- missing values
- baseline calculation and sparse history
- detection of each required anomaly class
- legitimate unusual activity
- missing baseline handling

## Observed evaluation results

Using the chronological split for a historical window of 14 days, the latest observed pipeline run produced:

- 229 anomalies detected across 60 employees
- precision: 0.1101
- recall: 0.5
- F1-score: 0.1805
- false-positive rate: 0.0493

These metrics are based on event-level synthetic labels only and should not be interpreted as real-world detection accuracy.

## Known limitations

- Synthetic data is intentionally generated and does not mirror a real organization.
- Scenario labels are synthetic and should be used only for evaluation.
- The rule-based detector prioritizes explainability and controlled false alarms over perfect detection.
- The final risk score is intentionally delegated to the downstream risk engine.
- Temporal baselines are conservative; employees with sparse history may produce fewer or weaker detections.

## Notes

This project is built around reproducibility, explainability, and compatibility with the larger InsiderShield prototype.
