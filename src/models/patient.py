"""患者数据模型"""
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Patient:
    """患者基本信息"""
    patient_id: str
    name: str
    admission_date: date
    department: Optional[str] = None
    diagnosis: Optional[str] = None


@dataclass
class PatientMedicationHistory:
    """患者既往用药记录（门诊处方/既往住院）"""
    patient_id: str
    drug_name: str          # 药品名称（通用名）
    dosage: str             # 剂量，如 "50mg"、"0.5g"
    frequency: str          # 频次，如 "每日1次"、"早晚各1次"
    brand_name: Optional[str] = None  # 商品名（可选）
    route: str = "口服"      # 用药途径
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    atc_code: Optional[str] = None  # ATC 编码
    chronic_category: Optional[str] = None  # 慢病分类：高血压、糖尿病等
    prescrible_department: Optional[str] = None  # 开方科室
    prescriber: Optional[str] = None  # 开方医生

    def __post_init__(self):
        # 确保剂量字符串标准化
        self.dosage = self.dosage.strip()
        self.frequency = self.frequency.strip()
