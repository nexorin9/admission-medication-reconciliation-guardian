"""
入院用药重整遗漏检测器 - CLI 入口
接收 TypeScript CLI 调用，运行完整分析流程，输出 JSON 结果
"""

import argparse
import json
import sys
from pathlib import Path
from io import StringIO
import contextlib

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzer import run_reconciliation_analysis
from src.exporters import export_json, export_markdown, export_csv


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="入院用药重整遗漏检测器 - CLI 入口",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--outpatient',
        required=True,
        help='门诊处方 JSON 文件路径'
    )
    parser.add_argument(
        '--admission',
        required=True,
        help='入院医嘱 JSON 文件路径'
    )
    parser.add_argument(
        '--output',
        default='./output',
        help='输出报告目录路径 (default: ./output)'
    )
    parser.add_argument(
        '--llm',
        default=None,
        help='LLM 提供商 (openai|anthropic|dashscope|none)'
    )
    parser.add_argument(
        '--api-key',
        default=None,
        help='API 密钥'
    )
    parser.add_argument(
        '--no-llm',
        action='store_true',
        help='跳过 LLM 建议生成'
    )
    parser.add_argument(
        '--format',
        default='json',
        choices=['json', 'md', 'csv', 'all'],
        help='输出格式 (default: json)'
    )

    return parser.parse_args()


def main():
    """主函数"""
    args = parse_args()

    # 确定是否跳过 LLM
    skip_llm = args.no_llm or (args.llm is None) or (args.llm.lower() == 'none' if args.llm else False)

    # 确定 LLM 提供商
    llm_provider = None if skip_llm else args.llm

    # 从输入文件提取患者ID用于输出文件名
    patient_id = "UNKNOWN"
    try:
        with open(args.outpatient, "r", encoding="utf-8") as f:
            data = json.load(f)
            patient_id = data.get("patient", {}).get("id", "UNKNOWN")
    except Exception:
        pass

    # 确定输出文件路径
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"report_{patient_id}.json"

    # 运行分析（抑制 analyzer 的 stdout 输出以保持 JSON 输出纯净）
    try:
        # 重定向 stdout 到 StringIO 以抑制 print 输出
        stdout_buffer = StringIO()
        with contextlib.redirect_stdout(stdout_buffer):
            report, llm_raw, llm_advice = run_reconciliation_analysis(
                outpatient_file=args.outpatient,
                admission_file=args.admission,
                llm_provider_name=llm_provider,
                api_key=args.api_key,
                output_path=str(output_file),
                skip_llm=skip_llm
            )

        # 将报告转为字典（处理可能的 to_dict 方法）
        report_dict = report.to_dict() if hasattr(report, 'to_dict') else report

        # 确定要导出的格式
        export_format = getattr(args, 'format', 'json')
        output_formats = ['json', 'md', 'csv'] if export_format == 'all' else [export_format]

        # 构建扁平的结果字典（适配 TypeScript formatter 的 camelCase 期望）
        result = {
            # 基础信息
            "success": True,
            "patientId": patient_id,
            "outputFile": str(output_file),
            # 报告核心字段（camelCase 以匹配 TypeScript）
            "alertLevel": report.alert_level.value if hasattr(report, 'alert_level') else "未知",
            "reconciliationScore": report.reconciliation_score if hasattr(report, 'reconciliation_score') else 0,
            # 统计摘要
            "summary": {
                "totalOmissions": len(report.omissions) if hasattr(report, 'omissions') else 0,
                "highRiskOmissions": report.high_risk_indicators.get('high_risk_omissions', 0) if hasattr(report, 'high_risk_indicators') else 0,
                "totalDosageChanges": len(report.dosage_changes) if hasattr(report, 'dosage_changes') else 0,
                "totalAdditions": len(report.additions) if hasattr(report, 'additions') else 0,
            },
            # 漏续方详情（适配 formatAnalysisOutput 的字段名）
            "omissions": [
                {
                    "drugName": item.drug_name,
                    "atcCategory": item.atc_code,
                    "importanceLevel": item.importance_level,
                    "outpatientDosage": item.outpatient_dosage,
                    "reason": item.reason,
                }
                for item in (report.omissions if hasattr(report, 'omissions') else [])
            ],
            # 剂量变化详情
            "dosageChanges": [
                {
                    "drugName": item.drug_name,
                    "originalDosage": item.outpatient_dosage,
                    "newDosage": item.admission_dosage,
                    "changeRatio": item.change_ratio if hasattr(item, 'change_ratio') else 0,
                }
                for item in (report.dosage_changes if hasattr(report, 'dosage_changes') else [])
            ],
            # 新增药品详情
            "additions": [
                {
                    "drugName": item.drug_name,
                    "atcCategory": item.atc_code,
                    "admissionDosage": item.admission_dosage,
                }
                for item in (report.additions if hasattr(report, 'additions') else [])
            ],
            # 完整报告（用于 JSON 格式输出）
            "report": report_dict,
            "llmAdvice": llm_advice,
            # 导出的文件列表
            "outputFiles": []
        }

        # 根据格式导出文件
        for fmt in output_formats:
            if fmt == 'json':
                json_path = output_dir / f"report_{patient_id}.json"
                export_json(report, llm_advice, str(json_path))
                result["outputFiles"].append(str(json_path))
            elif fmt == 'md':
                md_path = output_dir / f"report_{patient_id}.md"
                export_markdown(report, llm_advice, str(md_path))
                result["outputFiles"].append(str(md_path))
            elif fmt == 'csv':
                csv_path = output_dir / f"report_{patient_id}_omissions.csv"
                export_csv(report, str(csv_path))
                result["outputFiles"].append(str(csv_path))

    except Exception as e:
        # 错误处理
        result = {
            "success": False,
            "error": str(e),
            "patientId": patient_id,
        }

    # 输出 JSON 结果（供 TypeScript CLI 解析）
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))

    # 返回退出码
    sys.exit(0 if result.get("success", False) else 1)


if __name__ == "__main__":
    main()