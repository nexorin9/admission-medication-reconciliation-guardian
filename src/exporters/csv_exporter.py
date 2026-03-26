"""
CSV 格式导出器
将漏续方清单导出为 CSV 格式
"""

import csv
from pathlib import Path
from typing import Any, Dict


def export_csv(
    report: Any,
    output_path: str
) -> None:
    """
    将漏续方清单导出为 CSV 格式

    Args:
        report: 用药重整报告 (MedicationReconciliationReport 对象或字典)
        output_path: 输出文件路径
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # 将报告转为字典
    if hasattr(report, 'to_dict'):
        report_dict = report.to_dict()
    else:
        report_dict = report

    # 生成 CSV 内容
    _write_csv(report_dict, output_file)

    print(f"CSV 报告已导出: {output_path}")


def _write_csv(report: Dict[str, Any], output_file: Path) -> None:
    """写入 CSV 文件"""

    omissions = report.get('omissions', [])

    if not omissions:
        # 如果没有漏续方，写入一个只有表头的文件
        with open(output_file, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "患者ID", "药品名称", "ATC编码", "慢病分类", "重要性等级",
                "门诊剂量", "门诊频次", "漏续原因", "风险描述"
            ])
        return

    with open(output_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)

        # 写入表头
        writer.writerow([
            "患者ID", "药品名称", "ATC编码", "慢病分类", "重要性等级",
            "门诊剂量", "门诊频次", "漏续原因", "风险描述"
        ])

        # 写入数据行
        patient_id = report.get('patient_id', '未知')
        for item in omissions:
            writer.writerow([
                patient_id,
                item.get('drug_name', ''),
                item.get('atc_code', ''),
                item.get('chronic_category', ''),
                item.get('importance_level', ''),
                item.get('outpatient_dosage', ''),
                item.get('outpatient_frequency', ''),
                item.get('reason', ''),
                item.get('risk_description', '')
            ])