"""
用药重整分析器 - 主分析流程
整合知识图谱、数据解析、对比引擎、LLM建议为完整分析流程
"""

import json
import logging
from pathlib import Path
from typing import Optional, Tuple

from src.drug_kg import DrugKnowledgeGraph
from src.parsers.outpatient_parser import parse_outpatient_prescription
from src.parsers.inpatient_parser import parse_admission_orders
from src.engine import MedicationComparator, build_report as build_reconciliation_report
from src.models import MedicationReconciliationReport
from src.llm import create_llm_provider, ReconciliationAdvisor
from src.config import ConfigManager
from src.logger import setup_logger

# 加载配置
_config: Optional[ConfigManager] = None

# 设置主 logger
_logger = setup_logger("src.analyzer")
logger = _logger


def _get_config() -> ConfigManager:
    """获取全局配置单例"""
    global _config
    if _config is None:
        _config = ConfigManager()
    return _config


def _get_logger() -> "logging.Logger":
    """获取主分析器 logger"""
    return _logger

# 设置主 logger
_logger = setup_logger("src.analyzer")
logger = _logger


def load_knowledge_graph(data_dir: Optional[str] = None) -> DrugKnowledgeGraph:
    """
    加载药品知识图谱

    Args:
        data_dir: 药品数据目录路径（包含 drug_atc_dict.json, drug_interactions.json, drug_alternatives.json）
                  如果为 None，则使用配置文件中的路径

    Returns:
        加载好的药品知识图谱
    """
    # 注意: data_dir 参数当前通过配置文件路径体系使用，暂不使用此参数直接加载
    # 保留此参数以保持 API 兼容性

    kg = DrugKnowledgeGraph()

    # 加载药品字典
    config = _get_config()
    drug_dict_path = config.get_drug_kg_path("drug_dict")
    if drug_dict_path and Path(drug_dict_path).exists():
        logger.info(f"加载药品字典: {drug_dict_path}")
        kg.load_drug_dict(drug_dict_path)
    else:
        logger.warning(f"药品字典文件不存在: {drug_dict_path}")

    # 加载药物相互作用
    interactions_path = config.get_drug_kg_path("interactions")
    if interactions_path and Path(interactions_path).exists():
        logger.info(f"加载药物相互作用: {interactions_path}")
        kg.load_interactions(interactions_path)

    # 加载替代药物
    alternatives_path = config.get_drug_kg_path("alternatives")
    if alternatives_path and Path(alternatives_path).exists():
        logger.info(f"加载替代药物: {alternatives_path}")
        kg.load_alternatives(alternatives_path)

    logger.info(f"知识图谱加载完成: {kg.get_drug_count()} 药品, {kg.get_relation_count()} 关系")
    return kg


def parse_patient_data(
    outpatient_file: str,
    admission_file: str
) -> Tuple[str, list, list, Optional[str], Optional[str]]:
    """
    解析患者门诊和入院数据

    Args:
        outpatient_file: 门诊处方文件路径
        admission_file: 入院医嘱文件路径

    Returns:
        (patient_id, outpatient_records, admission_records, department, admission_date)
    """
    logger.info(f"解析门诊处方: {outpatient_file}")
    outpatient_records = parse_outpatient_prescription(outpatient_file)

    # 从第一条记录获取患者ID
    patient_id = outpatient_records[0].patient_id if outpatient_records else "UNKNOWN"

    logger.info(f"解析入院医嘱: {admission_file}")
    admission_records = parse_admission_orders(admission_file)

    # 尝试从入院记录获取科室和入院日期
    department = None
    admission_date_str = None
    if admission_records and hasattr(admission_records[0], 'department'):
        department = admission_records[0].department
    # 尝试从文件读取入院日期（需要读取文件）
    try:
        with open(admission_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            patient_info = data.get("patient", {})
            admission_date_str = patient_info.get("admission_date")
    except Exception:
        pass

    logger.info(f"患者 {patient_id}: 门诊药品 {len(outpatient_records)} 个, 入院药品 {len(admission_records)} 个")
    return patient_id, outpatient_records, admission_records, department, admission_date_str


def compare_medications(
    kg: DrugKnowledgeGraph,
    patient_id: str,
    outpatient_records: list,
    admission_records: list
):
    """
    执行用药对比

    Args:
        kg: 药品知识图谱
        patient_id: 患者ID
        outpatient_records: 门诊用药记录
        admission_records: 入院用药记录

    Returns:
        用药对比结果
    """
    logger.info(f"执行用药对比，患者: {patient_id}")
    comparator = MedicationComparator(knowledge_graph=kg)
    comparison_result = comparator.compare_medications(
        patient_id=patient_id,
        outpatient_records=outpatient_records,
        admission_records=admission_records
    )

    # 记录统计信息
    logger.info(f"  漏续方: {len(comparison_result.omissions)} 个")
    logger.info(f"  剂量变化: {len(comparison_result.dosage_changes)} 个")
    logger.info(f"  新增药品: {len(comparison_result.additions)} 个")

    return comparison_result


def generate_llm_advice(
    report: MedicationReconciliationReport,
    llm_provider_name: str,
    api_key: Optional[str] = None
) -> Tuple[Optional[str], Optional[dict]]:
    """
    生成 LLM 续方建议

    Args:
        report: 用药重整报告
        llm_provider_name: LLM 提供商名称
        api_key: API 密钥（如果为 None，则使用环境变量）

    Returns:
        (原始响应, 结构化建议) 或 (None, None) 如果 LLM 调用失败
    """
    if llm_provider_name is None or llm_provider_name.lower() == "none":
        logger.info("LLM 提供商未指定，跳过 LLM 建议生成")
        return None, None

    try:
        logger.info(f"创建 LLM 提供商: {llm_provider_name}")
        if api_key:
            llm_provider = create_llm_provider(llm_provider_name, api_key)
        else:
            llm_provider = create_llm_provider(llm_provider_name)

        advisor = ReconciliationAdvisor(llm_provider)

        # 序列化报告为字典
        report_dict = report.to_dict()

        logger.info("调用 LLM 生成续方建议...")
        raw_response = advisor.generate_advice(report_dict)
        structured_advice = advisor.parse_llm_advice(raw_response)

        logger.info(f"LLM 建议生成完成，响应长度: {len(raw_response)} 字符")
        return raw_response, structured_advice

    except Exception as e:
        logger.warning(f"LLM 调用失败: {e}")
        return None, None


def run_reconciliation_analysis(
    outpatient_file: str,
    admission_file: str,
    drug_dict_file: Optional[str] = None,
    llm_provider_name: Optional[str] = None,
    api_key: Optional[str] = None,
    output_path: Optional[str] = None,
    skip_llm: bool = False
) -> Tuple[MedicationReconciliationReport, Optional[str], Optional[dict]]:
    """
    运行完整的用药重整分析流程

    5 步流程：
    1. 加载知识图谱
    2. 解析门诊处方
    3. 解析入院医嘱
    4. 执行用药对比
    5. 生成 LLM 建议

    Args:
        outpatient_file: 门诊处方 JSON 文件路径
        admission_file: 入院医嘱 JSON 文件路径
        drug_dict_file: 药品字典目录路径（包含 drug_atc_dict.json 等）
                        如果为 None，使用默认路径
        llm_provider_name: LLM 提供商名称（openai/anthropic/dashscope）
                           如果为 None 或 "none"，跳过 LLM 建议
        api_key: LLM API 密钥
        output_path: 输出报告路径（JSON 格式），如果为 None 不保存
        skip_llm: 是否跳过 LLM 调用（当 API key 不可用时使用）

    Returns:
        (report, llm_raw_response, llm_structured_advice)

    Example:
        report, raw, advice = run_reconciliation_analysis(
            outpatient_file="data/sample_outpatient_P001.json",
            admission_file="data/sample_admission_P001.json",
            llm_provider_name="dashscope",
            api_key="sk-xxx"
        )
    """
    print("=" * 60)
    print("入院用药重整遗漏检测器")
    print("=" * 60)

    # Step 1: 加载知识图谱
    print("\n[1/5] 加载药品知识图谱...")
    kg = load_knowledge_graph(drug_dict_file)

    # Step 2 & 3: 解析患者数据
    print("\n[2/5] 解析门诊处方...")
    print("\n[3/5] 解析入院医嘱...")
    patient_id, outpatient_records, admission_records, department, admission_date = \
        parse_patient_data(outpatient_file, admission_file)

    # Step 4: 执行用药对比
    print("\n[4/5] 执行用药对比分析...")
    comparison_result = compare_medications(
        kg=kg,
        patient_id=patient_id,
        outpatient_records=outpatient_records,
        admission_records=admission_records
    )

    # 构建报告
    report = build_reconciliation_report(
        patient_id=patient_id,
        comparison_result=comparison_result,
        department=department,
        admission_date=admission_date
    )

    print("\n  分析结果:")
    print(f"    告警级别: {report.alert_level.value}")
    print(f"    重整评分: {report.reconciliation_score}/100")
    print(f"    漏续方: {report.omitted_drugs} 个")
    print(f"    剂量变化: {report.dosage_changed_drugs} 个")
    print(f"    新增药品: {report.added_drugs} 个")

    # Step 5: 生成 LLM 建议
    print("\n[5/5] 生成续方建议...")
    llm_raw = None
    llm_advice = None

    if not skip_llm and llm_provider_name and llm_provider_name.lower() != "none":
        llm_raw, llm_advice = generate_llm_advice(report, llm_provider_name, api_key)
        if llm_advice:
            print("  LLM 建议已生成")
        else:
            print("  LLM 建议生成失败或跳过")
    else:
        print("  LLM 建议已跳过")

    # 保存报告
    if output_path:
        print(f"\n保存报告到: {output_path}")
        save_report(report, output_path)

    print("\n" + "=" * 60)
    print("分析完成")
    print("=" * 60)

    return report, llm_raw, llm_advice


def save_report(report: MedicationReconciliationReport, output_path: str) -> None:
    """
    保存用药重整报告为 JSON 文件

    Args:
        report: 用药重整报告
        output_path: 输出文件路径
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    report_dict = report.to_dict()

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(report_dict, f, ensure_ascii=False, indent=2, default=str)

    logger.info(f"报告已保存: {output_path}")


def print_console_report(
    report: MedicationReconciliationReport,
    llm_advice: Optional[dict] = None
) -> None:
    """
    打印彩色控制台报告

    Args:
        report: 用药重整报告
        llm_advice: LLM 结构化建议（可选）
    """
    # 告警级别颜色
    alert_colors = {
        "严重": "\033[91m",    # 红色
        "警告": "\033[93m",    # 黄色
        "提示": "\033[94m",    # 蓝色
        "信息": "\033[92m",    # 绿色
    }
    reset_color = "\033[0m"

    alert_color = alert_colors.get(report.alert_level.value, "")

    print("\n" + "=" * 70)
    print(f"{'用药重整分析报告':^70}")
    print("=" * 70)

    # 患者基本信息
    print(f"\n患者ID: {report.patient_id}")
    if report.department:
        print(f"科室: {report.department}")
    if report.admission_date:
        print(f"入院日期: {report.admission_date}")
    print(f"分析时间: {report.analysis_time}")

    # 告警和评分
    print(f"\n{'-' * 70}")
    print(f"告警级别: {alert_color}{report.alert_level.value}{reset_color}")
    print(f"重整评分: {report.reconciliation_score}/100")

    # 统计摘要
    print(f"\n{'-' * 70}")
    print("【统计摘要】")
    print(f"  慢病药品总数: {report.total_chronic_drugs}")
    print(f"  已续方: {report.continued_drugs}")
    print(f"  漏续方: {report.omitted_drugs} (高风险: {report.high_risk_omissions})")
    print(f"  剂量变化: {report.dosage_changed_drugs} (显著: {report.critical_dosage_changes})")
    print(f"  新增药品: {report.added_drugs}")

    # 漏续方详情
    if report.omissions:
        print(f"\n{'-' * 70}")
        print(f"【漏续方清单】({len(report.omissions)} 项)")
        for i, item in enumerate(report.omissions, 1):
            importance_tag = f"[{item.importance_level}]"
            print(f"\n  {i}. {item.drug_name} {importance_tag}")
            print(f"     ATC: {item.atc_code}")
            print(f"     慢病分类: {item.chronic_category}")
            print(f"     门诊剂量: {item.outpatient_dosage} ({item.outpatient_frequency})")
            print(f"     风险描述: {item.risk_description}")

    # 剂量变化详情
    if report.dosage_changes:
        print(f"\n{'-' * 70}")
        print(f"【剂量变化清单】({len(report.dosage_changes)} 项)")
        for i, dc_item in enumerate(report.dosage_changes, 1):
            print(f"\n  {i}. {dc_item.drug_name}")
            print(f"     ATC: {dc_item.atc_code}")
            print(f"     变化: {dc_item.outpatient_dosage} → {dc_item.admission_dosage}")
            print(f"     变化幅度: {dc_item.change_direction} {abs(dc_item.change_ratio) * 100:.0f}%")
            print(f"     临床注意: {dc_item.clinical_note}")

    # 新增药品详情
    if report.additions:
        print(f"\n{'-' * 70}")
        print(f"【新增药品清单】({len(report.additions)} 项)")
        for i, add_item in enumerate(report.additions, 1):
            print(f"\n  {i}. {add_item.drug_name} [{add_item.importance_level}]")
            print(f"     ATC: {add_item.atc_code}")
            print(f"     分类: {add_item.chronic_category}")
            print(f"     入院剂量: {add_item.admission_dosage} ({add_item.admission_frequency})")

    # LLM 建议
    if llm_advice:
        print(f"\n{'=' * 70}")
        print(f"{'LLM 续方建议':^70}")
        print(f"{'=' * 70}")

        if llm_advice.get("summary"):
            print(f"\n【总体建议】\n{llm_advice['summary']}")

        advice_items = llm_advice.get("advice", [])
        if advice_items:
            print("\n【续方建议详情】")
            for i, item in enumerate(advice_items, 1):
                priority_tag = f"[{item.get('priority', '中')}]"
                print(f"\n  {i}. {item.get('drug_name', '')} {priority_tag}")
                print(f"     操作: {item.get('action', '评估')}")
                if item.get("dosage"):
                    print(f"     剂量: {item['dosage']}")
                if item.get("frequency"):
                    print(f"     频次: {item['frequency']}")
                if item.get("rationale"):
                    print(f"     理由: {item['rationale']}")

        cautions = llm_advice.get("cautions", [])
        if cautions:
            print("\n【注意事项】")
            for caution in cautions:
                print(f"  - {caution}")

    print("\n" + "=" * 70)


# 供 CLI 入口调用的简化函数
def analyze_patient(
    outpatient_file: str,
    admission_file: str,
    output_dir: Optional[str] = None,
    llm_provider: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict:
    """
    简化的患者分析接口

    Args:
        outpatient_file: 门诊处方文件
        admission_file: 入院医嘱文件
        output_dir: 输出目录（可选）
        llm_provider: LLM 提供商
        api_key: API 密钥

    Returns:
        包含报告和 LLM 建议的字典
    """
    # 确定输出路径
    output_path: str | None = None
    if output_dir:
        # 从输入文件提取患者ID
        patient_id = "UNKNOWN"
        try:
            with open(outpatient_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                patient_id = data.get("patient", {}).get("id", "UNKNOWN")
        except Exception:
            pass
        output_path = str(Path(output_dir) / f"report_{patient_id}.json")

    report, raw_response, llm_advice = run_reconciliation_analysis(
        outpatient_file=outpatient_file,
        admission_file=admission_file,
        llm_provider_name=llm_provider,
        api_key=api_key,
        output_path=output_path,
        skip_llm=(llm_provider is None or llm_provider.lower() == "none")
    )

    # 打印控制台报告
    print_console_report(report, llm_advice)

    return {
        "report": report,
        "llm_raw": raw_response,
        "llm_advice": llm_advice
    }


if __name__ == "__main__":
    # 测试导入
    print("导入测试: src.analyzer")
    from src.analyzer import run_reconciliation_analysis
    print("OK")