"""
用药对比引擎
比对患者既往用药与入院医嘱，检测漏续方、剂量变化、新增药品等
"""

import re
from dataclasses import dataclass, field
from typing import Optional

from src.drug_kg import DrugKnowledgeGraph
from src.models.patient import PatientMedicationHistory
from src.models.admission_order import AdmissionMedication
from src.engine.continuity_rules import (
    get_importance_level,
    is_chronic_drug,
    ImportanceLevel,
)


@dataclass
class DrugMatch:
    """药品匹配结果"""
    outpatient_record: Optional[PatientMedicationHistory] = None  # 门诊记录
    admission_record: Optional[AdmissionMedication] = None        # 入院记录
    is_continued: bool = False          # 是否续方
    is_dosage_changed: bool = False      # 剂量是否变化
    outpatient_dosage: Optional[str] = None   # 门诊剂量
    admission_dosage: Optional[str] = None    # 入院剂量
    dosage_change_ratio: float = 0.0   # 剂量变化比例（正数为增加，负数为减少）
    drug_name: str = ""                 # 药品名称
    atc_code: str = ""                  # ATC编码
    chronic_category: str = ""           # 慢病分类
    importance_level: ImportanceLevel = ImportanceLevel.LOW  # 重要性等级


@dataclass
class ComparisonResult:
    """用药对比结果"""
    patient_id: str
    matches: list[DrugMatch] = field(default_factory=list)  # 所有药品匹配结果
    omissions: list[DrugMatch] = field(default_factory=list)  # 漏续方列表
    dosage_changes: list[DrugMatch] = field(default_factory=list)  # 剂量变化列表
    additions: list[DrugMatch] = field(default_factory=list)  # 新增药品列表


def _normalize_dosage(dosage: str) -> float:
    """
    标准化剂量字符串为数值（单位：mg）

    Args:
        dosage: 剂量字符串，如 "50mg", "0.5g", "500μg"

    Returns:
        标准化的剂量数值（mg）
    """
    if not dosage:
        return 0.0

    dosage = dosage.strip()

    # 匹配数值和单位
    match = re.match(r'^([0-9.]+)\s*(mg|g|μg|mcg|iu|iU)?', dosage, re.IGNORECASE)
    if not match:
        return 0.0

    value = float(match.group(1))
    unit = (match.group(2) or "mg").lower()

    # 转换为mg
    if unit == "g":
        value *= 1000
    elif unit in ("μg", "mcg"):
        value /= 1000
    elif unit == "iu" or unit == "iU":
        # 假设1 IU ≈ 1 μg（不同药品不同，这里用近似值）
        value /= 1000

    return value


def _calculate_dosage_change(outpatient_dosage: str, admission_dosage: str) -> tuple[bool, float]:
    """
    计算剂量变化

    Args:
        outpatient_dosage: 门诊剂量字符串
        admission_dosage: 入院剂量字符串

    Returns:
        (是否有变化, 变化比例)
    """
    out_val = _normalize_dosage(outpatient_dosage)
    adm_val = _normalize_dosage(admission_dosage)

    if out_val == 0:
        return False, 0.0

    change_ratio = (adm_val - out_val) / out_val

    # 如果变化超过10%，认为有变化
    if abs(change_ratio) >= 0.1:
        return True, change_ratio

    return False, 0.0


def _normalize_drug_name(name: str) -> str:
    """
    标准化药品名称（去除商品名、剂型等）

    Args:
        name: 药品名称

    Returns:
        标准化后的通用名
    """
    if not name:
        return ""

    name = name.strip()

    # 去除常见的商品名后缀
    suffixes_to_remove = [
        r'\s*肠溶片$', r'\s*片剂$', r'\s*胶囊$', r'\s*缓释片$',
        r'\s*控释片$', r'\s*注射液$', r'\s*注射剂$', r'\s*软胶囊$',
        r'\s*口服液$', r'\s*颗粒$', r'\s*干混悬剂$', r'\s*粉针$',
    ]

    for suffix in suffixes_to_remove:
        name = re.sub(suffix, '', name)

    return name.strip()


def _is_same_drug(name1: str, name2: str) -> bool:
    """
    判断两个药品名称是否指代同一药品

    Args:
        name1: 药品名称1
        name2: 药品名称2

    Returns:
        是否为同一药品
    """
    norm1 = _normalize_drug_name(name1)
    norm2 = _normalize_drug_name(name2)

    if norm1 == norm2:
        return True

    # 部分匹配（如"氨氯地平"和"苯磺酸氨氯地平"）
    if len(norm1) >= 3 and len(norm2) >= 3:
        if norm1 in norm2 or norm2 in norm1:
            return True

    return False


def _get_chronic_category(record) -> str:
    """
    从记录中获取慢病分类

    Args:
        record: PatientMedicationHistory 或 AdmissionMedication

    Returns:
        慢病分类字符串
    """
    if hasattr(record, 'chronic_category') and record.chronic_category:
        return record.chronic_category
    return ""


def _get_atc_code(record) -> str:
    """
    从记录中获取ATC编码

    Args:
        record: PatientMedicationHistory 或 AdmissionMedication

    Returns:
        ATC编码
    """
    if hasattr(record, 'atc_code') and record.atc_code:
        return record.atc_code
    return ""


class MedicationComparator:
    """
    用药对比器

    对比患者既往用药（门诊处方）和入院医嘱，
    检测漏续方、剂量变化、新增药品等
    """

    def __init__(self, knowledge_graph: Optional[DrugKnowledgeGraph] = None):
        """
        初始化用药对比器

        Args:
            knowledge_graph: 药品知识图谱（可选，用于查询同类替代药品）
        """
        self.kg = knowledge_graph

    def compare_medications(
        self,
        patient_id: str,
        outpatient_records: list[PatientMedicationHistory],
        admission_records: list[AdmissionMedication]
    ) -> ComparisonResult:
        """
        对比入院前后用药

        Args:
            patient_id: 患者ID
            outpatient_records: 门诊用药记录列表
            admission_records: 入院药品医嘱列表

        Returns:
            用药对比结果
        """
        result = ComparisonResult(patient_id=patient_id)
        matched_admission = set()  # 记录已匹配的入院药品

        # 遍历门诊记录，查找对应的入院记录
        for out_rec in outpatient_records:
            match = DrugMatch(
                outpatient_record=out_rec,
                drug_name=out_rec.drug_name,
                atc_code=_get_atc_code(out_rec),
                chronic_category=_get_chronic_category(out_rec),
                outpatient_dosage=out_rec.dosage,
                importance_level=get_importance_level(
                    out_rec.drug_name,
                    _get_atc_code(out_rec),
                    _get_chronic_category(out_rec)
                )
            )

            # 在入院记录中查找对应药品
            for i, adm_rec in enumerate(admission_records):
                if i in matched_admission:
                    continue

                if _is_same_drug(out_rec.drug_name, adm_rec.drug_name):
                    match.admission_record = adm_rec
                    match.admission_dosage = adm_rec.dosage
                    match.is_continued = True
                    matched_admission.add(i)

                    # 检查剂量变化
                    if out_rec.dosage and adm_rec.dosage:
                        is_changed, change_ratio = _calculate_dosage_change(
                            out_rec.dosage, adm_rec.dosage
                        )
                        match.is_dosage_changed = is_changed
                        match.dosage_change_ratio = change_ratio

                    break

            result.matches.append(match)

        # 检查漏续方（门诊有但入院没有的）
        for match in result.matches:
            if not match.is_continued:
                result.omissions.append(match)

        # 检查剂量变化
        for match in result.matches:
            if match.is_continued and match.is_dosage_changed:
                result.dosage_changes.append(match)

        # 检查新增药品（入院有但门诊没有的）
        for i, adm_rec in enumerate(admission_records):
            if i in matched_admission:
                continue

            # 判断是否为慢病用药
            is_chronic = is_chronic_drug(
                adm_rec.drug_name,
                _get_atc_code(adm_rec),
                _get_chronic_category(adm_rec)
            )

            # 只将慢病用药标记为新增（临时用药不算）
            if is_chronic:
                match = DrugMatch(
                    admission_record=adm_rec,
                    drug_name=adm_rec.drug_name,
                    atc_code=_get_atc_code(adm_rec),
                    chronic_category=_get_chronic_category(adm_rec),
                    admission_dosage=adm_rec.dosage,
                    importance_level=get_importance_level(
                        adm_rec.drug_name,
                        _get_atc_code(adm_rec),
                        _get_chronic_category(adm_rec)
                    )
                )
                result.additions.append(match)

        return result

    def detect_omissions(self, comparison_result: ComparisonResult) -> list[DrugMatch]:
        """
        从对比结果中提取漏续方列表

        Args:
            comparison_result: 用药对比结果

        Returns:
            漏续方药品列表
        """
        return comparison_result.omissions

    def detect_dosage_changes(self, comparison_result: ComparisonResult) -> list[DrugMatch]:
        """
        从对比结果中提取剂量变化列表

        Args:
            comparison_result: 用药对比结果

        Returns:
            剂量变化药品列表
        """
        return comparison_result.dosage_changes

    def detect_additions(self, comparison_result: ComparisonResult) -> list[DrugMatch]:
        """
        从对比结果中提取新增药品列表

        Args:
            comparison_result: 用药对比结果

        Returns:
            新增药品列表
        """
        return comparison_result.additions

    def get_high_risk_omissions(self, comparison_result: ComparisonResult) -> list[DrugMatch]:
        """
        获取高风险的漏续方（重要性等级为高的漏续方）

        Args:
            comparison_result: 用药对比结果

        Returns:
            高风险漏续方列表
        """
        return [
            m for m in comparison_result.omissions
            if m.importance_level == ImportanceLevel.HIGH
        ]

    def get_critical_dosage_changes(self, comparison_result: ComparisonResult) -> list[DrugMatch]:
        """
        获取显著的剂量变化（变化超过30%的）

        Args:
            comparison_result: 用药对比结果

        Returns:
            显著剂量变化列表
        """
        return [
            m for m in comparison_result.dosage_changes
            if abs(m.dosage_change_ratio) >= 0.3
        ]