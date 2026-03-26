"""入院医嘱数据模型"""
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class AdmissionOrder:
    """入院医嘱主记录"""
    patient_id: str
    admission_date: date
    department: str  # 入院科室
    diagnosis: Optional[str] = None
    attending_physician: Optional[str] = None  # 主诊医生


@dataclass
class AdmissionMedication:
    """入院期间药品医嘱"""
    patient_id: str
    drug_name: str          # 药品名称（通用名）
    dosage: str             # 单次剂量，如 "50mg"
    frequency: str          # 频次，如 "每日1次"
    start_date: date        # 医嘱开始日期
    brand_name: Optional[str] = None  # 商品名
    route: str = "口服"     # 用药途径
    end_date: Optional[date] = None  # 医嘱结束日期（出院带药可能无）
    atc_code: Optional[str] = None   # ATC 编码
    chronic_category: Optional[str] = None  # 慢病分类
    order_type: str = "长期"  # 医嘱类型：长期/临时
    department: Optional[str] = None  # 开立科室
    ordered_by: Optional[str] = None  # 开立医生

    def __post_init__(self):
        self.dosage = self.dosage.strip()
        self.frequency = self.frequency.strip()
