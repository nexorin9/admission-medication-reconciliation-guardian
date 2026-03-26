"""
Markdown 格式导出器
将用药重整报告导出为中文 Markdown 格式
"""

from pathlib import Path
from typing import Optional, Dict, Any


def export_markdown(
    report: Any,
    advice: Optional[Dict[str, Any]],
    output_path: str
) -> None:
    """
    将用药重整报告导出为 Markdown 格式

    Args:
        report: 用药重整报告 (MedicationReconciliationReport 对象或字典)
        advice: LLM 续方建议字典 (可选)
        output_path: 输出文件路径
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # 将报告转为字典
    if hasattr(report, 'to_dict'):
        report_dict = report.to_dict()
    else:
        report_dict = report

    # 生成 Markdown 内容
    md_content = _generate_markdown(report_dict, advice)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"Markdown 报告已导出: {output_path}")


def _generate_markdown(report: Dict[str, Any], advice: Optional[Dict[str, Any]]) -> str:
    """生成 Markdown 格式的报告内容"""

    lines = []

    # 标题
    lines.append("# 用药重整分析报告\n")

    # 患者信息
    lines.append("## 患者信息\n")
    lines.append(f"- **患者ID**: {report.get('patient_id', '未知')}")
    lines.append(f"- **分析时间**: {report.get('analysis_time', '未知')}")
    if report.get('department'):
        lines.append(f"- **科室**: {report.get('department')}")
    if report.get('admission_date'):
        lines.append(f"- **入院日期**: {report.get('admission_date')}")
    lines.append("")

    # 告警和评分
    alert_level = report.get('alert_level', '未知')
    alert_emoji = "🔴" if alert_level == "严重" else "🟡" if alert_level == "警告" else "🟢"
    lines.append("## 分析结果\n")
    lines.append(f"- **告警级别**: {alert_emoji} {alert_level}")
    lines.append(f"- **重整评分**: {report.get('reconciliation_score', 0)}/100")
    lines.append("")

    # 统计摘要
    stats = report.get('statistics', {})
    high_risk = report.get('high_risk_indicators', {})
    lines.append("## 统计摘要\n")
    lines.append(f"- 慢病药品总数: {stats.get('total_chronic_drugs', 0)}")
    lines.append(f"- 已续方: {stats.get('continued_drugs', 0)}")
    lines.append(f"- 漏续方: {stats.get('omitted_drugs', 0)} (高风险: {high_risk.get('high_risk_omissions', 0)})")
    lines.append(f"- 剂量变化: {stats.get('dosage_changed_drugs', 0)} (显著: {high_risk.get('critical_dosage_changes', 0)})")
    lines.append(f"- 新增药品: {stats.get('added_drugs', 0)}")
    lines.append("")

    # 漏续方清单
    omissions = report.get('omissions', [])
    if omissions:
        lines.append("## 漏续方清单\n")
        lines.append("| 药品名称 | ATC分类 | 重要性 | 慢病分类 | 门诊剂量 | 风险描述 |")
        lines.append("|---------|---------|--------|---------|---------|---------|")
        for item in omissions:
            lines.append(
                f"| {item.get('drug_name', '')} | "
                f"{item.get('atc_code', '')} | "
                f"{item.get('importance_level', '')} | "
                f"{item.get('chronic_category', '')} | "
                f"{item.get('outpatient_dosage', '')} | "
                f"{item.get('risk_description', '')} |"
            )
        lines.append("")

    # 剂量变化清单
    dosage_changes = report.get('dosage_changes', [])
    if dosage_changes:
        lines.append("## 剂量变化清单\n")
        lines.append("| 药品名称 | ATC分类 | 重要性 | 原剂量 | 新剂量 | 变化幅度 | 临床注意 |")
        lines.append("|---------|---------|--------|--------|--------|---------|---------|")
        for item in dosage_changes:
            change_ratio = item.get('change_ratio', 0)
            change_str = f"{item.get('change_direction', '未知')} {abs(change_ratio) * 100:.0f}%"
            lines.append(
                f"| {item.get('drug_name', '')} | "
                f"{item.get('atc_code', '')} | "
                f"{item.get('importance_level', '')} | "
                f"{item.get('outpatient_dosage', '')} | "
                f"{item.get('admission_dosage', '')} | "
                f"{change_str} | "
                f"{item.get('clinical_note', '')} |"
            )
        lines.append("")

    # 新增药品清单
    additions = report.get('additions', [])
    if additions:
        lines.append("## 新增药品清单\n")
        lines.append("| 药品名称 | ATC分类 | 重要性 | 慢病分类 | 入院剂量 | 入院频次 |")
        lines.append("|---------|---------|--------|---------|---------|---------|")
        for item in additions:
            lines.append(
                f"| {item.get('drug_name', '')} | "
                f"{item.get('atc_code', '')} | "
                f"{item.get('importance_level', '')} | "
                f"{item.get('chronic_category', '')} | "
                f"{item.get('admission_dosage', '')} | "
                f"{item.get('admission_frequency', '')} |"
            )
        lines.append("")

    # LLM 续方建议
    if advice:
        lines.append("## LLM 续方建议\n")

        if advice.get('summary'):
            lines.append(f"**总体建议**: {advice.get('summary')}\n")

        advice_items = advice.get('advice', [])
        if advice_items:
            lines.append("### 续方建议详情\n")
            lines.append("| 优先级 | 药品名称 | 操作 | 剂量 | 频次 | 理由 |")
            lines.append("|-------|---------|------|------|------|------|")
            for item in advice_items:
                lines.append(
                    f"| {item.get('priority', '中')} | "
                    f"{item.get('drug_name', '')} | "
                    f"{item.get('action', '评估')} | "
                    f"{item.get('dosage', '-')} | "
                    f"{item.get('frequency', '-')} | "
                    f"{item.get('rationale', '-')} |"
                )
            lines.append("")

        cautions = advice.get('cautions', [])
        if cautions:
            lines.append("### 注意事项\n")
            for caution in cautions:
                lines.append(f"- {caution}")
            lines.append("")

    # 页脚
    lines.append("---\n")
    lines.append("*本报告由入院用药重整遗漏检测器自动生成*")

    return "\n".join(lines)