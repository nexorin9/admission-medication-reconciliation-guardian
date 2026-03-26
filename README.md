# 入院用药重整遗漏检测器

自动比对患者门诊/既往用药与入院医嘱，检测慢病药物漏续方风险，生成用药重整建议。

## 核心功能

- **药品知识图谱**：基于 ATC 分类的药品关系网络，支持同类替代药物查询、药物相互作用检测
- **规则引擎**：慢病用药连续性规则，高血压、糖尿病、冠心病、高血脂、哮喘、慢性肾病、抗凝等七大类别
- **漏续方检测**：自动比对门诊处方与入院医嘱，识别漏续方、剂量变化、新增药品
- **LLM 续方建议**：基于分析结果，LLM 生成结构化续方建议
- **多格式导出**：支持 JSON、Markdown、CSV 三种报告格式

## 输入输出

### 输入

- 患者门诊处方数据（JSON/CSV）
- 患者入院医嘱数据（JSON/CSV）

### 输出

- 漏续方告警列表（严重/警告/提示三级）
- 用药重整完整度评分（0-100）
- LLM 续方建议（药品名、剂量、频次、优先级、说明）

## Installation

### Python 依赖

```bash
pip install -r requirements.txt
```

### Node.js CLI

```bash
npm install
```

### 配置

复制 `.env.example` 为 `.env`，填入 LLM API 密钥：

```bash
cp .env.example .env
```

## 使用说明

### 示例数据

项目提供了 8 个患者的模拟数据，用于演示不同场景，覆盖高血压、糖尿病、冠心病、高血脂、哮喘、慢性肾病、贫血、抗凝、甲状腺等多种慢病：

| 患者 | 场景描述 | 门诊用药 | 入院用药 |
|------|----------|----------|----------|
| P001 | 完全漏续方 | 氨氯地平(高血压)、二甲双胍(糖尿病)、阿托伐他汀、阿司匹林 | 漏续氨氯地平和二甲双胍 |
| P002 | 部分漏续方 | 厄贝沙坦、美托洛尔、瑞舒伐他汀、格列美脲、西格列汀 | 漏续美托洛尔和格列美脲 |
| P003 | 剂量变化 | 培哚普利4mg | 培哚普利减至2mg |
| P004 | 正常续方 | 硝苯地平、比索洛尔、沙美特罗替卡松、噻托溴铵 | 全部续方，新增甲泼尼龙(临时) |
| P005 | 漏续方+新增 | 格列齐特、阿卡波糖、辛伐他汀、华法林 | 漏续格列齐特和阿卡波糖，新增甲泼尼龙+胰岛素 |
| P006 | 哮喘漏续方 | 沙美特罗替卡松、噻托溴铵、孟鲁司特钠、左甲状腺素 | 漏续噻托溴铵和孟鲁司特钠 |
| P007 | CKD+贫血漏续 | 碳酸钙、重组人EPO、硫酸亚铁、硝苯地平 | 漏续硫酸亚铁 |
| P008 | 房颤+冠心病 | 华法林、胺碘酮、培哚普利、螺内酯、阿司匹林 | 漏续胺碘酮和螺内酯 |

示例数据文件位于 `data/` 目录：
- `data/sample_outpatient_P001.json` ~ `P008.json`：各患者门诊处方
- `data/sample_admission_P001.json` ~ `P008.json`：各患者入院医嘱

### CLI 分析命令

```bash
# 单个患者分析
npm run analyze -- --outpatient data/sample_outpatient_P001.json --admission data/sample_admission_P001.json --output ./output

# 批量分析（支持多患者）
npm run batch -- --input data/batch/

# 生成报告
npm run report -- --input output/analysis_report.json --format md
```

### Python 直接调用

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

## 输入数据格式

### 门诊处方 JSON 格式

```json
{
  "patient_id": "P001",
  "patient_name": "张三",
  "outpatient_date": "2024-03-01",
  "department": "心内科",
  "medications": [
    {
      "drug_name": "苯磺酸氨氯地平片",
      "generic_name": "氨氯地平",
      "atc_code": "C08CA01",
      "dosage": "5mg",
      "frequency": "每日1次",
      "route": "口服",
      "start_date": "2024-01-01",
      "end_date": "2024-03-01",
      "chronic_category": "高血压"
    },
    {
      "drug_name": "盐酸二甲双胍片",
      "generic_name": "二甲双胍",
      "atc_code": "A10BA02",
      "dosage": "500mg",
      "frequency": "每日2次",
      "route": "口服",
      "start_date": "2024-01-01",
      "end_date": "2024-03-01",
      "chronic_category": "糖尿病"
    }
  ]
}
```

### 入院医嘱 JSON 格式

```json
{
  "patient_id": "P001",
  "patient_name": "张三",
  "admission_date": "2024-03-01",
  "department": "心内科",
  "diagnoses": ["冠心病", "糖尿病"],
  "medications": [
    {
      "drug_name": "阿司匹林肠溶片",
      "atc_code": "N02BA01",
      "dosage": "100mg",
      "frequency": "每日1次",
      "route": "口服",
      "start_date": "2024-03-01",
      "order_type": "长期"
    },
    {
      "drug_name": "阿托伐他汀钙片",
      "atc_code": "C10AA01",
      "dosage": "20mg",
      "frequency": "每日1次",
      "route": "口服",
      "start_date": "2024-03-01",
      "order_type": "长期"
    }
  ]
}
```

### 字段说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| patient_id | string | 是 | 患者唯一标识 |
| patient_name | string | 否 | 患者姓名 |
| outpatient_date / admission_date | string | 是 | 门诊日期/入院日期 |
| department | string | 否 | 科室 |
| medications | array | 是 | 药品列表 |
| drug_name | string | 是 | 药品名称（尽量使用标准名称） |
| atc_code | string | 否 | ATC 编码（可由系统根据药品名自动匹配） |
| dosage | string | 是 | 单次剂量 |
| frequency | string | 是 | 用药频次 |
| route | string | 否 | 给药途径 |
| chronic_category | string | 否 | 慢病分类（仅门诊处方需填） |
| order_type | string | 否 | 医嘱类型：长期/临时（仅入院医嘱需填） |

## 输出报告解读

### 告警级别说明

| 告警级别 | 触发条件 | 含义 | 建议操作 |
|----------|----------|------|----------|
| 🔴 严重 | 漏续方 ≥ 2 个高重要性慢病药品，或漏续方为抗凝/胰岛素等高风险药品 | 可能导致病情恶化或严重并发症 | 立即核查并补开医嘱 |
| 🟡 警告 | 漏续方 1 个高重要性药品，或剂量显著降低（如减少 ≥ 50%） | 存在一定风险 | 当日核查并处理 |
| 🟢 提示 | 仅低/中重要性药品漏续，或仅新增非慢病药品 | 风险较低 | 关注但不紧急 |

### 重整评分说明

重整评分（0-100）反映入院后慢病药品的连续性保持程度：

| 评分区间 | 等级 | 说明 |
|----------|------|------|
| 0-20 | 极低 | 核心慢病药品大多漏续，需立即处理 |
| 21-40 | 较低 | 多个重要药品漏续，存在较高风险 |
| 41-60 | 中等 | 部分漏续，需关注 |
| 61-80 | 良好 | 核心药品续方良好，少量遗漏 |
| 81-100 | 优秀 | 几乎无遗漏，用药连续性良好 |

**计算公式**：

```
score = (已续方核心药品数 / 门诊核心药品总数) × 60
      + (已续方重要药品数 / 门诊重要药品总数) × 30
      + (已续方普通药品数 / 门诊普通药品总数) × 10
```

### LLM 续方建议说明

LLM 根据漏续方和剂量变化情况，生成结构化续方建议：

| 字段 | 说明 |
|------|------|
| drug_name | 建议续方的药品名称 |
| dosage | 建议剂量 |
| frequency | 建议频次 |
| priority | 优先级：高/中/低 |
| reason | 说明原因（如"高血压核心用药，漏续风险高"）|

> **注意**：LLM 建议仅供参考，实际用药须由医师根据患者具体情况决定。

## 配置说明

项目根目录下的 `config.yaml` 提供全局配置：

```yaml
# 知识图谱配置
drug_kg:
  atc_dict_path: "src/drug_kg/data/drug_atc_dict.json"
  interactions_path: "src/drug_kg/data/drug_interactions.json"
  alternatives_path: "src/drug_kg/data/drug_alternatives.json"

# LLM 配置
llm:
  default_provider: "dashscope"  # 可选: openai, anthropic, dashscope
  default_model: "qwen-max"
  temperature: 0.7
  max_tokens: 2048

# 告警阈值
alert:
  high_importance_omission_score_penalty: 30  # 高重要性漏续扣分
  dosage_change_threshold: 0.5                 # 剂量变化阈值（50%）

# 输出配置
output:
  default_format: "json"  # 可选: json, markdown, csv
  output_dir: "./output"
```

### 配置项说明

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| drug_kg.atc_dict_path | drug_atc_dict.json | ATC 药品字典路径 |
| drug_kg.interactions_path | drug_interactions.json | 药物相互作用规则路径 |
| drug_kg.alternatives_path | drug_alternatives.json | 同类替代药物映射路径 |
| llm.default_provider | dashscope | 默认 LLM 提供商 |
| llm.default_model | qwen-max | 默认模型 |
| llm.temperature | 0.7 | 生成温度（0-1） |
| alert.high_importance_omission_score_penalty | 30 | 高重要性漏续扣分值 |
| alert.dosage_change_threshold | 0.5 | 剂量变化判定阈值（比例） |
| output.default_format | json | 默认输出格式 |
| output.output_dir | ./output | 输出目录 |

### 环境变量

使用 LLM API 时，可通过 `.env` 文件配置密钥：

```bash
LLM_PROVIDER=dashscope
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxx
# 或 OpenAI
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
# 或 Anthropic
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
```

## 示例输出

### JSON 报告样例

```json
{
  "patient_id": "P001",
  "analysis_time": "2026-03-27T06:46:47.262291",
  "alert_level": "严重",
  "reconciliation_score": 10,
  "omissions": [
    {
      "drug_name": "氨氯地平片",
      "atc_code": "C08CA01",
      "chronic_category": "高血压",
      "importance_level": "高",
      "outpatient_dosage": "5mg",
      "risk_description": "【高风险】高血压核心用药，漏续可能导致病情恶化或严重并发症"
    },
    {
      "drug_name": "二甲双胍片",
      "atc_code": "A10BA02",
      "chronic_category": "糖尿病",
      "importance_level": "高",
      "outpatient_dosage": "500mg",
      "risk_description": "【高风险】糖尿病核心用药，漏续可能导致病情恶化或严重并发症"
    }
  ],
  "dosage_changes": [],
  "additions": [
    {
      "drug_name": "氯吡格雷片",
      "atc_code": "B01AC04",
      "chronic_category": "冠心病",
      "importance_level": "高",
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

### Markdown 报告样例

```markdown
# 用药重整分析报告

## 患者信息

- **患者ID**: P001
- **分析时间**: 2026-03-27T06:46:47
- **科室**: 心内科
- **入院日期**: 2024-03-01

## 分析结果

- **告警级别**: 🔴 严重
- **重整评分**: 10/100

## 统计摘要

- 慢病药品总数: 4
- 已续方: 2
- 漏续方: 2 (高风险: 2)
- 剂量变化: 0 (显著: 0)
- 新增药品: 2

## 漏续方清单

| 药品名称 | ATC分类 | 重要性 | 慢病分类 | 门诊剂量 | 风险描述 |
|---------|---------|--------|---------|---------|---------|
| 氨氯地平片 | C08CA01 | 高 | 高血压 | 5mg | 【高风险】高血压核心用药... |
| 二甲双胍片 | A10BA02 | 高 | 糖尿病 | 500mg | 【高风险】糖尿病核心用药... |
```

### CSV 报告样例

```csv
患者ID,药品名称,ATC编码,慢病分类,重要性等级,门诊剂量,门诊频次,漏续原因,风险描述
P001,氨氯地平片,C08CA01,高血压,高,5mg,每日1次,入院医嘱中未开立该药品,【高风险】高血压核心用药...
P001,二甲双胍片,A10BA02,糖尿病,高,500mg,每日2次,入院医嘱中未开立该药品,【高风险】糖尿病核心用药...
```

### 示例数据说明

| 患者 | 场景描述 | 涉及慢病 | 漏续方数 | 剂量变化 | 新增药品 |
|------|----------|----------|----------|----------|----------|
| P001 | 完全漏续方 | 高血压、糖尿病 | 2 | 0 | 2 |
| P002 | 部分漏续方 | 高血压、糖尿病 | 2 | 0 | 0 |
| P003 | 剂量变化 | 高血压 | 0 | 1 | 0 |
| P004 | 正常续方 | 高血压、哮喘 | 0 | 0 | 1 |
| P005 | 漏续方+新增 | 糖尿病 | 2 | 0 | 2 |
| P006 | 哮喘漏续方 | 哮喘、甲状腺 | 1 | 0 | 1 |
| P007 | CKD+贫血漏续 | 慢性肾病、贫血、高血压 | 1 | 0 | 0 |
| P008 | 房颤+冠心病 | 抗凝、冠心病、高血压 | 1 | 0 | 1 |

## License

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
