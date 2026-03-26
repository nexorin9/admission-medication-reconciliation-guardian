"""
用药重整建议 Prompt 模板
"""

RECONCILIATION_PROMPT = """您是一位专业的临床药学顾问，擅长用药重整和药物重整建议。

## 任务
根据以下用药重整分析结果，为临床医生生成续方建议。

## 患者信息
- 患者ID：{patient_id}
- 科室：{department}
- 入院日期：{admission_date}

## 分析摘要
- 告警级别：{alert_level}
- 用药重整评分：{reconciliation_score}/100
- 慢病药品总数：{total_chronic_drugs}
- 已续方：{continued_drugs}
- 漏续方：{omitted_drugs}
- 剂量变化：{dosage_changed_drugs}
- 新增药品：{added_drugs}

## 漏续方清单（需要续方的药品）
{omissions_section}

## 剂量变化清单（需要关注的药品）
{dosage_changes_section}

## 新增药品清单（需要评估的药品）
{additions_section}

## 输出要求
请以结构化JSON格式输出续方建议，格式如下：
{{
  "advice": [
    {{
      "drug_name": "药品名称",
      "action": "续方/调整/评估",
      "dosage": "建议剂量",
      "frequency": "建议频次",
      "priority": "高/中/低",
      "rationale": "建议理由（1-2句话）"
    }}
  ],
  "summary": "总体建议摘要（50字以内）",
  "cautions": ["注意事项1", "注意事项2"]
}}

## 注意事项
1. 只对漏续方的慢病药品给出续方建议，不要对临时用药提出建议
2. 剂量变化需要结合临床情况判断是否需要调整回原剂量
3. 优先级：高 = 必须立即处理，中 = 当日处理，低 = 关注即可
4. 如果没有问题，请返回空的advice数组和简短的"用药重整良好，无需特殊干预"summary
5. 保持专业、简洁的医学语言风格
"""


def build_omissions_section(omissions: list) -> str:
    """构建漏续方清单文本"""
    if not omissions:
        return "无"

    lines = []
    for i, item in enumerate(omissions, 1):
        lines.append(
            f"{i}. {item['drug_name']}（ATC: {item['atc_code']}）\n"
            f"   - 慢病分类：{item['chronic_category']} | 重要性：{item['importance_level']}\n"
            f"   - 门诊剂量：{item['outpatient_dosage']} | 频次：{item['outpatient_frequency']}\n"
            f"   - 漏续原因：{item['reason']}\n"
            f"   - 风险描述：{item['risk_description']}"
        )
    return "\n".join(lines)


def build_dosage_changes_section(dosage_changes: list) -> str:
    """构建剂量变化清单文本"""
    if not dosage_changes:
        return "无"

    lines = []
    for i, item in enumerate(dosage_changes, 1):
        direction_emoji = "↑" if item["change_direction"] == "增加" else "↓"
        lines.append(
            f"{i}. {item['drug_name']}（ATC: {item['atc_code']}）\n"
            f"   - 慢病分类：{item['chronic_category']} | 重要性：{item['importance_level']}\n"
            f"   - 门诊剂量：{item['outpatient_dosage']} → 入院剂量：{item['admission_dosage']} {direction_emoji}\n"
            f"   - 变化原因：{item['reason']}\n"
            f"   - 临床注意：{item['clinical_note']}"
        )
    return "\n".join(lines)


def build_additions_section(additions: list) -> str:
    """构建新增药品清单文本"""
    if not additions:
        return "无"

    lines = []
    for i, item in enumerate(additions, 1):
        lines.append(
            f"{i}. {item['drug_name']}（ATC: {item['atc_code']}）\n"
            f"   - 慢病分类：{item['chronic_category']} | 重要性：{item['importance_level']}\n"
            f"   - 入院剂量：{item['admission_dosage']} | 频次：{item['admission_frequency']}\n"
            f"   - 新增原因：{item['reason']}"
        )
    return "\n".join(lines)


def format_reconciliation_prompt(report: dict) -> str:
    """
    将报告数据格式化为完整的 prompt 字符串

    Args:
        report: MedicationReconciliationReport.to_dict() 序列化的字典

    Returns:
        格式化后的 prompt 字符串
    """
    alert_level = report.get("alert_level", "未知")
    if hasattr(alert_level, "value"):
        alert_level = alert_level.value

    omissions_section = build_omissions_section(report.get("omissions", []))
    dosage_changes_section = build_dosage_changes_section(report.get("dosage_changes", []))
    additions_section = build_additions_section(report.get("additions", []))

    return RECONCILIATION_PROMPT.format(
        patient_id=report.get("patient_id", "未知"),
        department=report.get("department", "未知"),
        admission_date=report.get("admission_date", "未知"),
        alert_level=alert_level,
        reconciliation_score=report.get("reconciliation_score", 0),
        total_chronic_drugs=report.get("statistics", {}).get("total_chronic_drugs", 0),
        continued_drugs=report.get("statistics", {}).get("continued_drugs", 0),
        omitted_drugs=report.get("statistics", {}).get("omitted_drugs", 0),
        dosage_changed_drugs=report.get("statistics", {}).get("dosage_changed_drugs", 0),
        added_drugs=report.get("statistics", {}).get("added_drugs", 0),
        omissions_section=omissions_section,
        dosage_changes_section=dosage_changes_section,
        additions_section=additions_section,
    )
