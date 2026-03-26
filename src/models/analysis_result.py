"""
用药重整分析结果数据模型
定义漏续方项、剂量变化项、新增药品项和完整报告的数据结构
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class AlertLevel(str, Enum):
    """告警级别"""
    CRITICAL = "严重"   # 高风险漏续方，威胁患者安全
    WARNING = "警告"   # 中等风险，需要关注
    INFO = "提示"      # 低风险，信息提示


@dataclass
class OmissionItem:
    """漏续方项：原有门诊用药但入院医嘱中未续方"""
    drug_name: str                    # 药品名称
    atc_code: str                     # ATC编码
    chronic_category: str             # 慢病分类
    importance_level: str             # 重要性等级：高/中/低
    outpatient_dosage: str             # 门诊剂量
    outpatient_frequency: str          # 门诊频次
    reason: str                        # 漏续原因说明
    risk_description: str             # 风险描述

    def to_dict(self) -> dict:
        return {
            "drug_name": self.drug_name,
            "atc_code": self.atc_code,
            "chronic_category": self.chronic_category,
            "importance_level": self.importance_level,
            "outpatient_dosage": self.outpatient_dosage,
            "outpatient_frequency": self.outpatient_frequency,
            "reason": self.reason,
            "risk_description": self.risk_description,
        }


@dataclass
class DosageChangeItem:
    """剂量变化项：同一药品在入院后剂量发生明显变化"""
    drug_name: str                     # 药品名称
    atc_code: str                      # ATC编码
    chronic_category: str               # 慢病分类
    importance_level: str               # 重要性等级
    outpatient_dosage: str              # 原剂量（门诊）
    admission_dosage: str               # 新剂量（入院）
    change_ratio: float                 # 变化幅度（正数为增加，负数为减少）
    change_direction: str               # 变化方向：增加/减少/不变
    reason: str                         # 变化原因说明
    clinical_note: str                   # 临床注意事项

    def to_dict(self) -> dict:
        return {
            "drug_name": self.drug_name,
            "atc_code": self.atc_code,
            "chronic_category": self.chronic_category,
            "importance_level": self.importance_level,
            "outpatient_dosage": self.outpatient_dosage,
            "admission_dosage": self.admission_dosage,
            "change_ratio": self.change_ratio,
            "change_direction": self.change_direction,
            "reason": self.reason,
            "clinical_note": self.clinical_note,
        }


@dataclass
class AdditionItem:
    """新增药品项：入院后新增的慢病用药（门诊处方中无）"""
    drug_name: str                     # 药品名称
    atc_code: str                      # ATC编码
    chronic_category: str               # 慢病分类
    importance_level: str               # 重要性等级
    admission_dosage: str               # 入院剂量
    admission_frequency: str            # 入院频次
    reason: str                         # 新增原因说明

    def to_dict(self) -> dict:
        return {
            "drug_name": self.drug_name,
            "atc_code": self.atc_code,
            "chronic_category": self.chronic_category,
            "importance_level": self.importance_level,
            "admission_dosage": self.admission_dosage,
            "admission_frequency": self.admission_frequency,
            "reason": self.reason,
        }


@dataclass
class MedicationReconciliationReport:
    """用药重整完整报告"""
    patient_id: str                     # 患者ID
    analysis_time: datetime             # 分析时间
    alert_level: AlertLevel             # 告警级别：严重/警告/提示
    reconciliation_score: int            # 用药重整完整度评分（0-100）

    # 各类型问题列表
    omissions: list[OmissionItem] = field(default_factory=list)      # 漏续方列表
    dosage_changes: list[DosageChangeItem] = field(default_factory=list)  # 剂量变化列表
    additions: list[AdditionItem] = field(default_factory=list)      # 新增药品列表

    # 统计摘要
    total_chronic_drugs: int = 0         # 慢病药品总数（门诊）
    continued_drugs: int = 0             # 已续方药品数
    omitted_drugs: int = 0               # 漏续方药品数
    dosage_changed_drugs: int = 0         # 剂量变化药品数
    added_drugs: int = 0                 # 新增药品数

    # 高风险指标
    high_risk_omissions: int = 0         # 高重要性漏续方数量
    critical_dosage_changes: int = 0     # 显著剂量变化数量（>30%）

    # 附加信息
    department: Optional[str] = None      # 科室
    admission_date: Optional[str] = None  # 入院日期
    notes: Optional[str] = None          # 备注

    def to_dict(self) -> dict:
        return {
            "patient_id": self.patient_id,
            "analysis_time": self.analysis_time.isoformat() if isinstance(self.analysis_time, datetime) else str(self.analysis_time),
            "alert_level": self.alert_level.value if isinstance(self.alert_level, AlertLevel) else self.alert_level,
            "reconciliation_score": self.reconciliation_score,
            "omissions": [item.to_dict() for item in self.omissions],
            "dosage_changes": [item.to_dict() for item in self.dosage_changes],
            "additions": [item.to_dict() for item in self.additions],
            "statistics": {
                "total_chronic_drugs": self.total_chronic_drugs,
                "continued_drugs": self.continued_drugs,
                "omitted_drugs": self.omitted_drugs,
                "dosage_changed_drugs": self.dosage_changed_drugs,
                "added_drugs": self.added_drugs,
            },
            "high_risk_indicators": {
                "high_risk_omissions": self.high_risk_omissions,
                "critical_dosage_changes": self.critical_dosage_changes,
            },
            "department": self.department,
            "admission_date": self.admission_date,
            "notes": self.notes,
        }
