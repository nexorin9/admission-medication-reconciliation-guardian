"""
JSON 格式导出器
将用药重整报告导出为 JSON 格式
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any


def export_json(
    report: Any,
    advice: Optional[Dict[str, Any]],
    output_path: str
) -> None:
    """
    将用药重整报告导出为 JSON 格式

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

    # 构建导出数据结构
    export_data = {
        "report": report_dict,
        "llm_advice": advice,
        "metadata": {
            "export_format": "json",
            "export_version": "1.0"
        }
    }

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)

    print(f"JSON 报告已导出: {output_path}")