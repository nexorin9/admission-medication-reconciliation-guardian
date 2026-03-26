"""
用药重整报告构建器
根据对比结果构建结构化报告，计算告警级别和重整评分
"""

from datetime import datetime
from typing import Optional

from src.engine.comparison import ComparisonResult, DrugMatch
from src.engine.continuity_rules import ImportanceLevel
from src.models.analysis_result import (
    OmissionItem,
    DosageChangeItem,
    AdditionItem,
    MedicationReconciliationReport,
    AlertLevel,
)


def _get_drug_name(match: DrugMatch) -> str:
    """从匹配结果获取药品名称"""
    if match.outpatient_record:
        return match.outpatient_record.drug_name
    if match.admission_record:
        return match.admission_record.drug_name
    return match.drug_name


def _get_outpatient_frequency(match: DrugMatch) -> str:
    """从匹配结果获取门诊频次"""
    if match.outpatient_record and hasattr(match.outpatient_record, 'frequency'):
        return match.outpatient_record.frequency or "未知"
    return "未知"


def _get_admission_frequency(match: DrugMatch) -> str:
    """从匹配结果获取入院频次"""
    if match.admission_record and hasattr(match.admission_record, 'frequency'):
        return match.admission_record.frequency or "未知"
    return "未知"


def _build_omission_item(match: DrugMatch) -> OmissionItem:
    """
    从漏续方匹配结果构建漏续方项

    Args:
        match: 漏续方药品匹配结果

    Returns:
        漏续方项
    """
    importance = match.importance_level.value if isinstance(match.importance_level, ImportanceLevel) else str(match.importance_level)
    chronic_cat = match.chronic_category or "未知"

    # 生成漏续原因
    if match.outpatient_record and match.admission_record is None:
        reason = "入院医嘱中未开立该药品"
    else:
        reason = "入院后未续方"

    # 生成风险描述
    if importance == "高":
        risk_desc = f"【高风险】{chronic_cat}核心用药，漏续可能导致病情恶化或严重并发症"
    elif importance == "中":
        risk_desc = f"【中等风险】{chronic_cat}常用药物，漏续可能影响治疗效果"
    else:
        risk_desc = f"【低风险】{chronic_cat}辅助用药，漏续影响相对较小"

    return OmissionItem(
        drug_name=_get_drug_name(match),
        atc_code=match.atc_code or "未知",
        chronic_category=chronic_cat,
        importance_level=importance,
        outpatient_dosage=match.outpatient_dosage or "未知",
        outpatient_frequency=_get_outpatient_frequency(match),
        reason=reason,
        risk_description=risk_desc,
    )


def _build_dosage_change_item(match: DrugMatch) -> DosageChangeItem:
    """
    从剂量变化匹配结果构建剂量变化项

    Args:
        match: 剂量变化药品匹配结果

    Returns:
        剂量变化项
    """
    importance = match.importance_level.value if isinstance(match.importance_level, ImportanceLevel) else str(match.importance_level)
    chronic_cat = match.chronic_category or "未知"
    change_ratio = match.dosage_change_ratio

    # 判断变化方向
    if change_ratio > 0:
        direction = "增加"
    elif change_ratio < 0:
        direction = "减少"
    else:
        direction = "不变"

    # 生成变化原因说明
    abs_ratio = abs(change_ratio) * 100
    if change_ratio > 0:
        reason = f"剂量增加{abs_ratio:.0f}%，需确认是否为有意调整"
    else:
        reason = f"剂量减少{abs_ratio:.0f}%，需确认是否为漏续或有意减量"

    # 生成临床注意事项
    if abs(change_ratio) >= 0.5:
        clinical_note = "【重要】剂量变化幅度超过50%，需密切监测疗效和不良反应"
    elif abs(change_ratio) >= 0.3:
        clinical_note = "【注意】剂量变化幅度较大，建议加强疗效监测"
    else:
        clinical_note = "剂量变化幅度较小，持续观察即可"

    return DosageChangeItem(
        drug_name=_get_drug_name(match),
        atc_code=match.atc_code or "未知",
        chronic_category=chronic_cat,
        importance_level=importance,
        outpatient_dosage=match.outpatient_dosage or "未知",
        admission_dosage=match.admission_dosage or "未知",
        change_ratio=change_ratio,
        change_direction=direction,
        reason=reason,
        clinical_note=clinical_note,
    )


def _build_addition_item(match: DrugMatch) -> AdditionItem:
    """
    从新增药品匹配结果构建新增药品项

    Args:
        match: 新增药品匹配结果

    Returns:
        新增药品项
    """
    importance = match.importance_level.value if isinstance(match.importance_level, ImportanceLevel) else str(match.importance_level)
    chronic_cat = match.chronic_category or "未知"

    reason = "入院后新增慢病用药，需确认是否为病情需要"

    return AdditionItem(
        drug_name=_get_drug_name(match),
        atc_code=match.atc_code or "未知",
        chronic_category=chronic_cat,
        importance_level=importance,
        admission_dosage=match.admission_dosage or "未知",
        admission_frequency=_get_admission_frequency(match),
        reason=reason,
    )


def calculate_alert_level(
    high_risk_omissions: int,
    critical_dosage_changes: int,
    total_omissions: int,
    total_dosage_changes: int
) -> AlertLevel:
    """
    计算告警级别

    Args:
        high_risk_omissions: 高重要性漏续方数量
        critical_dosage_changes: 显著剂量变化数量（>30%）
        total_omissions: 总漏续方数量
        total_dosage_changes: 总剂量变化数量

    Returns:
        告警级别：严重/警告/提示
    """
    # 高风险漏续方直接触发严重级别
    if high_risk_omissions >= 2:
        return AlertLevel.CRITICAL

    # 显著剂量变化 >= 2 或 高风险漏续方 >= 1 触发严重
    if high_risk_omissions >= 1:
        return AlertLevel.CRITICAL

    if critical_dosage_changes >= 2:
        return AlertLevel.CRITICAL

    # 中等风险：显著剂量变化 >= 1 或 总漏续方 >= 2
    if critical_dosage_changes >= 1:
        return AlertLevel.WARNING

    if total_omissions >= 2:
        return AlertLevel.WARNING

    if total_dosage_changes >= 1:
        return AlertLevel.WARNING

    # 低风险：仅有少量漏续方或剂量变化
    if total_omissions >= 1 or total_dosage_changes >= 1:
        return AlertLevel.INFO

    # 无异常
    return AlertLevel.INFO


def calculate_reconciliation_score(
    total_chronic_drugs: int,
    continued_drugs: int,
    omitted_drugs: int,
    dosage_changed_drugs: int,
    added_drugs: int,
    high_risk_omissions: int,
    critical_dosage_changes: int
) -> int:
    """
    计算用药重整完整度评分（0-100）

    评分逻辑：
    - 基础分 = 已续方比例 × 60
    - 漏续方扣分：高重要性每条扣15分，其他扣5分
    - 剂量变化扣分：显著变化每条扣10分，其他扣3分
    - 新增药品加分：每条加5分（鼓励新治疗方案）

    Args:
        total_chronic_drugs: 慢病药品总数
        continued_drugs: 已续方药品数
        omitted_drugs: 漏续方药品数
        dosage_changed_drugs: 剂量变化药品数
        added_drugs: 新增药品数
        high_risk_omissions: 高重要性漏续方数
        critical_dosage_changes: 显著剂量变化数

    Returns:
        重整评分（0-100）
    """
    if total_chronic_drugs == 0:
        return 100

    # 基础分：已续方比例
    continuation_ratio = continued_drugs / total_chronic_drugs
    base_score = continuation_ratio * 60

    # 漏续方扣分
    omission_penalty = 0
    if omitted_drugs > 0:
        # 遍历所有omission查找高重要性
        omission_penalty = omitted_drugs * 5  # 默认每条扣5分

    # 剂量变化扣分
    dosage_penalty = 0
    if dosage_changed_drugs > 0:
        dosage_penalty = dosage_changed_drugs * 3  # 默认每条扣3分

    # 新增药品加分（鼓励完整治疗方案）
    addition_bonus = added_drugs * 5

    # 计算总分
    total_score = base_score + addition_bonus - omission_penalty - dosage_penalty

    # 额外惩罚：高风险漏续方
    if high_risk_omissions > 0:
        total_score -= high_risk_omissions * 10

    # 额外惩罚：显著剂量变化
    if critical_dosage_changes > 0:
        total_score -= critical_dosage_changes * 5

    # 确保分数在0-100范围内
    return max(0, min(100, int(total_score)))


def build_report(
    patient_id: str,
    comparison_result: ComparisonResult,
    department: Optional[str] = None,
    admission_date: Optional[str] = None,
) -> MedicationReconciliationReport:
    """
    构建用药重整报告

    Args:
        patient_id: 患者ID
        comparison_result: 用药对比结果
        department: 科室（可选）
        admission_date: 入院日期（可选）

    Returns:
        结构化用药重整报告
    """
    # 转换漏续方
    omissions = [_build_omission_item(m) for m in comparison_result.omissions]

    # 转换剂量变化
    dosage_changes = [_build_dosage_change_item(m) for m in comparison_result.dosage_changes]

    # 转换新增药品
    additions = [_build_addition_item(m) for m in comparison_result.additions]

    # 统计计算
    total_chronic_drugs = len(comparison_result.matches)
    continued_drugs = sum(1 for m in comparison_result.matches if m.is_continued and not m.is_dosage_changed)
    omitted_drugs = len(omissions)
    dosage_changed_drugs = len(dosage_changes)
    added_drugs = len(additions)

    # 高风险指标
    high_risk_omissions = sum(
        1 for m in comparison_result.omissions
        if m.importance_level == ImportanceLevel.HIGH
    )
    critical_dosage_changes = sum(
        1 for m in comparison_result.dosage_changes
        if abs(m.dosage_change_ratio) >= 0.3
    )

    # 计算告警级别
    alert_level = calculate_alert_level(
        high_risk_omissions=high_risk_omissions,
        critical_dosage_changes=critical_dosage_changes,
        total_omissions=omitted_drugs,
        total_dosage_changes=dosage_changed_drugs,
    )

    # 计算重整评分
    reconciliation_score = calculate_reconciliation_score(
        total_chronic_drugs=total_chronic_drugs,
        continued_drugs=continued_drugs,
        omitted_drugs=omitted_drugs,
        dosage_changed_drugs=dosage_changed_drugs,
        added_drugs=added_drugs,
        high_risk_omissions=high_risk_omissions,
        critical_dosage_changes=critical_dosage_changes,
    )

    return MedicationReconciliationReport(
        patient_id=patient_id,
        analysis_time=datetime.now(),
        alert_level=alert_level,
        reconciliation_score=reconciliation_score,
        omissions=omissions,
        dosage_changes=dosage_changes,
        additions=additions,
        total_chronic_drugs=total_chronic_drugs,
        continued_drugs=continued_drugs,
        omitted_drugs=omitted_drugs,
        dosage_changed_drugs=dosage_changed_drugs,
        added_drugs=added_drugs,
        high_risk_omissions=high_risk_omissions,
        critical_dosage_changes=critical_dosage_changes,
        department=department,
        admission_date=admission_date,
    )
