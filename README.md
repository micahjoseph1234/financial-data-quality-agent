
# Financial Data Quality Agent

An AI-assisted financial data quality system built using Python, Pandas, LangChain, LangGraph and Ollama.

The project detects financial data-quality issues, investigates anomalies, recommends remediation, obtains human approval, executes evidence-backed corrections and validates the results.

## Architecture

Data Sources
    |
    v
Data Profiler Agent
    |
    v
Quality Investigator Agent
    |
    v
AI Investigator (Ollama + LangChain)
    |
    v
Remediation Advisor
    |
    v
Human Approval Engine
    |
    v
Controlled Execution Engine
    |
    v
Evidence Validation
    |
    v
Audit Logs and Reports

## Technology Stack

- Python
- Pandas
- SQL (planned integration)
- LangChain
- LangGraph (installed; further integration planned)
- Ollama
- Llama 3.2
- Pytest
- GitHub Actions

## Key Features

- Automated data profiling
- Missing-value and duplicate detection
- Referential integrity checks
- Negative transaction detection
- Invalid date detection
- AI-assisted investigation
- Human-in-the-loop approval
- Trusted-source-based remediation
- Independent correction verification
- Audit logging
- Automated testing and CI

## Project Results

Synthetic dataset:

| Dataset | Records |
|---|---:|
| Customers | 5,025 |
| Accounts | 7,500 |
| Transactions | 50,100 |
| Trusted reference transactions | 50,000 |

Successful remediation demonstration:

- 100 missing transaction amounts identified.
- 100 corrections approved.
- 100 values retrieved from trusted reference data.
- 100 corrections independently verified.
- 0 failed verifications.

Original transaction data remains unchanged.

## Project Structure

```text
financial-data-quality-agent/
├── data/
├── src/
│   ├── ai_investigator.py
│   ├── approval_engine.py
│   ├── data_generator.py
│   ├── evidence_validator.py
│   ├── execution_engine.py
│   ├── investigator.py
│   ├── orchestrator.py
│   ├── profiler.py
│   ├── remediation.py
│   ├── reporter.py
│   └── run_project.py
├── tests/
│   └── test_quality_checks.py
├── .github/
│   └── workflows/
│       └── ci.yml
├── requirements.txt
└── README.md
```

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Install and start Ollama separately, then download the model:

```bash
ollama pull llama3.2:3b
```

Generate synthetic datasets:

```bash
python src/data_generator.py
```

Run the complete pipeline:

```bash
python src/run_project.py
```

Run automated tests:

```bash
python -m pytest tests/ -v
```

## Testing

Four automated tests currently cover:

1. Successful missing-amount correction.
2. Rejected correction protection.
3. Duplicate source transaction protection.
4. Duplicate reference transaction protection.

## Important Design Principles

- Never overwrite original financial datasets.
- Never invent missing financial values.
- Require human approval before remediation.
- Use trusted reference data for corrections.
- Independently validate every correction.
- Maintain an audit trail.

## Future Improvements

- Expand remediation to customer, account and date issues.
- Complete LangGraph-based stateful orchestration.
- Add stronger reviewer authentication and authorization.
- Improve audit trail integrity.
- Add SQL-based reconciliation.
- Expand automated test coverage.
