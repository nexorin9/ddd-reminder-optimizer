# DDDReminderOptimizer

Antibiotic Alert Fatigue Optimization System — Analyzes HIS antibiotic prescription data, quantifies the correlation between alert density and actual DDD consumption across departments and drugs, outputs "Alert Effectiveness Scores" and "Frequency Reduction Recommendations," enabling clinical pharmacists to shift from "passively receiving massive alerts" to "proactively optimizing alert strategies."

## Core Features

- **Alert Effectiveness Analysis**: Calculates Pearson correlation coefficients between alert frequency and DDD consumption for each department/drug combination
- **Low-Efficiency Alert Detection**: Identifies "low-efficiency alert combinations" (high alert frequency + low DDD consumption) based on effectiveness scores
- **Frequency Reduction Suggestion Generation**: Generates actionable frequency reduction suggestions and estimated impact for each low-efficiency combination
- **Multi-Format Reports**: Supports CLI colored tables, JSON, CSV, Excel, and HTML visualization reports

## Tech Stack

- Python 3.10+ (Rule Engine + Data Analysis)
- Rich (CLI Colored Output)
- Pandas (Data Processing)
- NumPy (Correlation Calculation)
- PyYAML (Configuration Management)
- OpenPyXL (Excel Export)

## Directory Structure

```
ddd-reminder-optimizer/
├── data_adapter/          # Data Adapter Layer
│   ├── config.py          # Configuration Management
│   ├── models.py          # Data Models
│   ├── csv_reader.py      # CSV Reader
│   ├── validators.py      # Data Validators
│   ├── normalizer.py      # Data Normalizer
│   └── adapter.py          # Adapter Integration
├── analysis_engine/       # Analysis Engine
│   ├── frequency_aggregator.py   # Alert Frequency Aggregation
│   ├── consumption_aggregator.py # DDD Consumption Aggregation
│   ├── correlation_calculator.py # Correlation Coefficient Calculation
│   ├── effectiveness_scorer.py   # Effectiveness Scoring
│   ├── inefficiency_detector.py  # Low-Efficiency Detection
│   └── engine.py           # Engine Integration
├── report_generator/      # Report Generator
│   ├── cli_reporter.py     # CLI Colored Tables
│   ├── suggestion_generator.py # Frequency Reduction Suggestions
│   ├── exporter.py         # Multi-Format Export
│   ├── html_chart_generator.py # Chart Generation
│   └── html_reporter.py    # HTML Report
├── templates/             # Report Templates
│   └── report_template.html
├── data/                  # Data Directory
├── scripts/               # Scripts
└── tests/                 # Tests
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Analysis Command

```bash
python main.py analyze --ddd data/sample_ddd_consumption.csv --reminder data/sample_reminder_log.csv
```

### Export Command

```bash
python main.py export --input results.json --format csv
```

### View Configuration

```bash
python main.py config-show
```

## Configuration

Edit `config.yaml` to configure data paths and analysis parameters:

- `ddd_csv_path`: DDD consumption data path
- `reminder_csv_path`: Alert log path
- `dept_mapping_path`: Department mapping table path
- `ewma_alpha`: EWMA smoothing parameter
- `low_efficiency_threshold`: Low efficiency threshold (default 40)

## Output Example

The system outputs include:
- **Alert Effectiveness Score Table** (department, drug, alert count, DDD consumption, correlation coefficient, effectiveness score)
- **Low-Efficiency Alert List** (priority, department, drug, current alert frequency, suggested frequency)
- **Summary Statistics** (total alert count, total DDD consumption, average effectiveness score)

### CLI Output Example

```
╭──────────────────────────────────────────────────────────────╮
│           Antibiotic Alert Effectiveness Analysis Report      │
├──────────────────────────────────────────────────────────────┤
│  Total Alerts: 1,234  │ Total DDD Consumption: 5,678  │ Avg Effectiveness Score: 72.5 │
╰──────────────────────────────────────────────────────────────╯

Low-Efficiency Alert Combinations (Need Optimization):
  1. [High Priority] Internal Medicine - Amoxicillin Capsules
     Current: 45/day → Suggested: 15/day (Expected DDD Change: -5%)
```

## FAQ

**Q: Getting "CSV file not found"?**
A: Please check if the file paths specified by `--ddd` and `--reminder` parameters are correct, or configure default paths in `config.yaml`.

**Q: Getting "Insufficient data to calculate correlation coefficient"?**
A: This version requires at least 5 records per department/drug combination to calculate Pearson correlation coefficient. Please check if the data time range is sufficient.

**Q: How to interpret the effectiveness score?**
A: The score ranges from 0-100, comprehensively considering correlation coefficient (40%), alert density (30%), and DDD consumption (30%). Higher scores indicate more effective alerts.

**Q: What data formats are supported?**
A: Currently supports CSV format. DDD consumption data must include: date, department, drug code, DDD value, consumption amount. Alert logs must include: date, department, drug code, alert count.

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
