# Admission Medication Reconciliation Guardian

Automatically compares outpatient/prior medications with admission orders, detects chronic medication omission risks, and generates medication reconciliation recommendations.

## Core Features

- **Drug Knowledge Graph**: ATC-based drug relationship network, supporting same-class alternative drug lookup and drug interaction detection
- **Rule Engine**: Chronic medication continuity rules covering seven categories: hypertension, diabetes, coronary heart disease, hyperlipidemia, asthma, chronic kidney disease, and anticoagulation
- **Omission Detection**: Automatically compares outpatient prescriptions with admission orders, identifying omitted medications, dosage changes, and new drugs
- **LLM Recommendation**: Generates structured medication recommendations based on analysis results
- **Multi-format Export**: Supports JSON, Markdown, and CSV report formats

## Input and Output

### Input

- Patient outpatient prescription data (JSON/CSV)
- Patient admission order data (JSON/CSV)

### Output

- Omission alert list (Critical/Warning/Info three-level)
- Medication reconciliation completeness score (0-100)
- LLM medication recommendations (drug name, dosage, frequency, priority, description)

## Installation

### Python Dependencies

```bash
pip install -r requirements.txt
```

### Node.js CLI

```bash
npm install
```

### Configuration

Copy `.env.example` to `.env` and fill in the LLM API key:

```bash
cp .env.example .env
```

## Usage

### Sample Data

The project provides simulated data for 8 patients, covering various scenarios including hypertension, diabetes, coronary heart disease, hyperlipidemia, asthma, chronic kidney disease, anemia, anticoagulation, and thyroid disorders:

| Patient | Scenario | Outpatient Medications | Admission Medications |
|---------|----------|------------------------|----------------------|
| P001 | Complete omission | Amlodipine (HTN), Metformin (DM), Atorvastatin, Aspirin | Ometted amlodipine and metformin |
| P002 | Partial omission | Irbesartan, Metoprolol, Rosuvastatin, Glimepiride, Sitagliptin | Ometted metoprolol and glimepiride |
| P003 | Dosage change | Perindopril 4mg | Perindopril reduced to 2mg |
| P004 | Normal continuation | Nifedipine, Bisoprolol, Salmeterol/Fluticasone, Tiotropium | All continued, new methylprednisolone (temporary) |
| P005 | Omission + new drugs | Gliclazide, Acarbose, Simvastatin, Warfarin | Ometted gliclazide and acarbose, new methylprednisolone + insulin |
| P006 | Asthma omission | Salmeterol/Fluticasone, Tiotropium, Montelukast, Levothyroxine | Ometted tiotropium and montelukast |
| P007 | CKD + Anemia omission | Calcium carbonate, Recombinant human EPO, Ferrous sulfate, Nifedipine | Ometted ferrous sulfate |
| P008 | AF + CHD | Warfarin, Amiodarone, Perindopril, Spironolactone, Aspirin | Ometted amiodarone and spironolactone |

Sample data files are located in the `data/` directory:
- `data/sample_outpatient_P001.json` ~ `P008.json`: Outpatient prescriptions for each patient
- `data/sample_admission_P001.json` ~ `P008.json`: Admission orders for each patient

### CLI Analysis Commands

```bash
# Single patient analysis
npm run analyze -- --outpatient data/sample_outpatient_P001.json --admission data/sample_admission_P001.json --output ./output

# Batch analysis (supports multiple patients)
npm run batch -- --input data/batch/

# Generate report
npm run report -- --input output/analysis_report.json --format md
```

### Python Direct Usage

```python
from src.analyzer import run_reconciliation_analysis
from src.llm import create_llm_provider

llm = create_llm_provider("dashscope", api_key="your-key")
report, advice = run_reconciliation_analysis(
    outpatient_file="data/sample_outpatient_P001.json",
    admission_file="data/sample_admission_P001.json",
    drug_dict_file="src/drug_kg/data/drug_atc_dict.json",
    llm_provider_name="dashscope",
    api_key="your-key"
)
```

## Input Data Format

### Outpatient Prescription JSON Format

```json
{
  "patient_id": "P001",
  "patient_name": "Zhang San",
  "outpatient_date": "2024-03-01",
  "department": "Cardiology",
  "medications": [
    {
      "drug_name": "Amlodipine Besylate Tablets",
      "generic_name": "Amlodipine",
      "atc_code": "C08CA01",
      "dosage": "5mg",
      "frequency": "Once daily",
      "route": "Oral",
      "start_date": "2024-01-01",
      "end_date": "2024-03-01",
      "chronic_category": "Hypertension"
    },
    {
      "drug_name": "Metformin Hydrochloride Tablets",
      "generic_name": "Metformin",
      "atc_code": "A10BA02",
      "dosage": "500mg",
      "frequency": "Twice daily",
      "route": "Oral",
      "start_date": "2024-01-01",
      "end_date": "2024-03-01",
      "chronic_category": "Diabetes"
    }
  ]
}
```

### Admission Order JSON Format

```json
{
  "patient_id": "P001",
  "patient_name": "Zhang San",
  "admission_date": "2024-03-01",
  "department": "Cardiology",
  "diagnoses": ["Coronary heart disease", "Diabetes"],
  "medications": [
    {
      "drug_name": "Aspirin Enteric-coated Tablets",
      "atc_code": "N02BA01",
      "dosage": "100mg",
      "frequency": "Once daily",
      "route": "Oral",
      "start_date": "2024-03-01",
      "order_type": "Standing"
    },
    {
      "drug_name": "Atorvastatin Calcium Tablets",
      "atc_code": "C10AA01",
      "dosage": "20mg",
      "frequency": "Once daily",
      "route": "Oral",
      "start_date": "2024-03-01",
      "order_type": "Standing"
    }
  ]
}
```

### Field Description

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| patient_id | string | Yes | Patient unique identifier |
| patient_name | string | No | Patient name |
| outpatient_date / admission_date | string | Yes | Outpatient/Admission date |
| department | string | No | Department |
| medications | array | Yes | Medication list |
| drug_name | string | Yes | Drug name (use standard name when possible) |
| atc_code | string | No | ATC code (can be auto-matched by drug name) |
| dosage | string | Yes | Single dose |
| frequency | string | Yes | Administration frequency |
| route | string | No | Administration route |
| chronic_category | string | No | Chronic disease category (outpatient only) |
| order_type | string | No | Order type: Standing/Temporary (admission only) |

## Output Report Interpretation

### Alert Level Description

| Alert Level | Trigger Condition | Meaning | Recommended Action |
|-------------|-------------------|---------|--------------------|
| Red Critical | Omission of 2 or more high-importance chronic medications, or omission of high-risk drugs such as anticoagulants or insulin | May lead to condition deterioration or serious complications | Immediately verify and prescribe |
| Yellow Warning | Omission of 1 high-importance medication, or significant dosage reduction (e.g., 50% or more) | Some risk exists | Verify and handle within the same day |
| Green Info | Only low/medium-importance medications omitted, or only new non-chronic medications added | Lower risk | Monitor but not urgent |

### Reconciliation Score Description

The reconciliation score (0-100) reflects the continuity of chronic medications after admission:

| Score Range | Level | Description |
|-------------|-------|-------------|
| 0-20 | Very Low | Most core chronic medications omitted, requires immediate action |
| 21-40 | Low | Multiple important medications omitted, high risk |
| 41-60 | Medium | Some omissions, needs attention |
| 61-80 | Good | Core medications well continued, few omissions |
| 81-100 | Excellent | Almost no omissions, good medication continuity |

**Calculation Formula**:

```
score = (continued core medications / total outpatient core medications) × 60
      + (continued important medications / total outpatient important medications) × 30
      + (continued normal medications / total outpatient normal medications) × 10
```

### LLM Recommendation Description

Based on omissions and dosage changes, LLM generates structured medication recommendations:

| Field | Description |
|-------|-------------|
| drug_name | Recommended medication name |
| dosage | Recommended dosage |
| frequency | Recommended frequency |
| priority | Priority: High/Medium/Low |
| reason | Reason (e.g., "Core hypertension medication, high risk if omitted") |

> **Note**: LLM recommendations are for reference only. Actual medication decisions must be made by physicians based on the patient's specific condition.

## Configuration

The `config.yaml` in the project root provides global configuration:

```yaml
# Drug knowledge graph configuration
drug_kg:
  atc_dict_path: "src/drug_kg/data/drug_atc_dict.json"
  interactions_path: "src/drug_kg/data/drug_interactions.json"
  alternatives_path: "src/drug_kg/data/drug_alternatives.json"

# LLM configuration
llm:
  default_provider: "dashscope"  # Options: openai, anthropic, dashscope
  default_model: "qwen-max"
  temperature: 0.7
  max_tokens: 2048

# Alert thresholds
alert:
  high_importance_omission_score_penalty: 30  # High-importance omission penalty
  dosage_change_threshold: 0.5                 # Dosage change threshold (50%)

# Output configuration
output:
  default_format: "json"  # Options: json, markdown, csv
  output_dir: "./output"
```

### Configuration Options

| Config | Default | Description |
|--------|---------|-------------|
| drug_kg.atc_dict_path | drug_atc_dict.json | ATC drug dictionary path |
| drug_kg.interactions_path | drug_interactions.json | Drug interaction rules path |
| drug_kg.alternatives_path | drug_alternatives.json | Same-class alternative mapping path |
| llm.default_provider | dashscope | Default LLM provider |
| llm.default_model | qwen-max | Default model |
| llm.temperature | 0.7 | Generation temperature (0-1) |
| alert.high_importance_omission_score_penalty | 30 | High-importance omission penalty score |
| alert.dosage_change_threshold | 0.5 | Dosage change determination threshold (ratio) |
| output.default_format | json | Default output format |
| output.output_dir | ./output | Output directory |

### Environment Variables

When using LLM APIs, configure keys via `.env` file:

```bash
LLM_PROVIDER=dashscope
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxx
# Or OpenAI
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
# Or Anthropic
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
```

## Example Output

### JSON Report Sample

```json
{
  "patient_id": "P001",
  "analysis_time": "2026-03-27T06:46:47.262291",
  "alert_level": "Critical",
  "reconciliation_score": 10,
  "omissions": [
    {
      "drug_name": "Amlodipine Tablets",
      "atc_code": "C08CA01",
      "chronic_category": "Hypertension",
      "importance_level": "High",
      "outpatient_dosage": "5mg",
      "risk_description": "[High Risk] Core hypertension medication, omission may lead to condition deterioration or serious complications"
    },
    {
      "drug_name": "Metformin Tablets",
      "atc_code": "A10BA02",
      "chronic_category": "Diabetes",
      "importance_level": "High",
      "outpatient_dosage": "500mg",
      "risk_description": "[High Risk] Core diabetes medication, omission may lead to condition deterioration or serious complications"
    }
  ],
  "dosage_changes": [],
  "additions": [
    {
      "drug_name": "Clopidogrel Tablets",
      "atc_code": "B01AC04",
      "chronic_category": "Coronary heart disease",
      "importance_level": "High",
      "admission_dosage": "75mg"
    }
  ],
  "statistics": {
    "total_chronic_drugs": 4,
    "continued_drugs": 2,
    "omitted_drugs": 2,
    "dosage_changed_drugs": 0,
    "added_drugs": 2
  }
}
```

### Markdown Report Sample

```markdown
# Medication Reconciliation Analysis Report

## Patient Information

- **Patient ID**: P001
- **Analysis Time**: 2026-03-27T06:46:47
- **Department**: Cardiology
- **Admission Date**: 2024-03-01

## Analysis Results

- **Alert Level**: Red Critical
- **Reconciliation Score**: 10/100

## Statistics Summary

- Total chronic medications: 4
- Continued: 2
- Omitted: 2 (High risk: 2)
- Dosage changed: 0 (Significant: 0)
- New medications: 2

## Omission List

| Drug Name | ATC Code | Importance | Chronic Category | Outpatient Dosage | Risk Description |
|-----------|----------|------------|------------------|-------------------|------------------|
| Amlodipine Tablets | C08CA01 | High | Hypertension | 5mg | [High Risk] Core hypertension medication... |
| Metformin Tablets | A10BA02 | High | Diabetes | 500mg | [High Risk] Core diabetes medication... |
```

### CSV Report Sample

```csv
Patient ID,Drug Name,ATC Code,Chronic Category,Importance Level,Outpatient Dosage,Outpatient Frequency,Omission Reason,Risk Description
P001,Amlodipine Tablets,C08CA01,Hypertension,High,5mg,Once daily,Not prescribed in admission orders,[High Risk] Core hypertension medication...
P001,Metformin Tablets,A10BA02,Diabetes,High,500mg,Twice daily,Not prescribed in admission orders,[High Risk] Core diabetes medication...
```

### Sample Data Summary

| Patient | Scenario | Chronic Diseases | Omissions | Dosage Changes | New Drugs |
|---------|----------|-----------------|-----------|----------------|-----------|
| P001 | Complete omission | Hypertension, Diabetes | 2 | 0 | 2 |
| P002 | Partial omission | Hypertension, Diabetes | 2 | 0 | 0 |
| P003 | Dosage change | Hypertension | 0 | 1 | 0 |
| P004 | Normal continuation | Hypertension, Asthma | 0 | 0 | 1 |
| P005 | Omission + new | Diabetes | 2 | 0 | 2 |
| P006 | Asthma omission | Asthma, Thyroid | 1 | 0 | 1 |
| P007 | CKD + Anemia omission | CKD, Anemia, Hypertension | 1 | 0 | 0 |
| P008 | AF + CHD | Anticoagulation, CHD, Hypertension | 1 | 0 | 1 |

## License

MIT License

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
