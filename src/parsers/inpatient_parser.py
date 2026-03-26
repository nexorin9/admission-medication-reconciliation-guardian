"""入院医嘱解析器"""
import json
from datetime import date
from pathlib import Path
from typing import List, Union

from src.models.admission_order import AdmissionMedication


def parse_date(val: Union[str, None]) -> Union[date, None]:
    """解析日期字符串为 date 对象"""
    if val is None:
        return None
    if isinstance(val, date):
        return val
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d"):
        try:
            return date.fromisoformat(val.replace("/", "-"))
        except ValueError:
            continue
    return None


def parse_admission_orders(file_path: str) -> List[AdmissionMedication]:
    """
    解析入院医嘱文件（JSON/CSV），返回入院药品列表。

    支持的 JSON 格式：
    {
      "patient": { "id": "...", "name": "...", "admission_date": "..." },
      "admission_order": {
        "department": "心内科",
        "diagnosis": "冠心病",
        "attending_physician": "李医生"
      },
      "medications": [
        {
          "drug_name": "阿司匹林肠溶片",
          "brand_name": "拜耳",
          "dosage": "100mg",
          "frequency": "每日1次",
          "route": "口服",
          "start_date": "2024-02-01",
          "end_date": null,
          "atc_code": "B01AC06",
          "chronic_category": "冠心病",
          "order_type": "长期",
          "department": "心内科",
          "ordered_by": "李医生"
        }
      ]
    }
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"入院医嘱文件不存在: {file_path}")

    medications: List[AdmissionMedication] = []

    if path.suffix.lower() == ".json":
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        medications = _parse_json(data)
    else:
        raise ValueError(f"不支持的文件格式: {path.suffix}，仅支持 JSON")

    return medications


def _parse_json(data: dict) -> List[AdmissionMedication]:
    """解析 JSON 格式的入院医嘱数据"""
    patient_info = data.get("patient", {})
    patient_id = str(patient_info.get("id", ""))
    admission_order_info = data.get("admission_order", {})
    medications = data.get("medications", [])

    records = []
    for med in medications:
        record = AdmissionMedication(
            patient_id=patient_id,
            drug_name=str(med.get("drug_name", "")),
            brand_name=med.get("brand_name"),
            dosage=str(med.get("dosage", "")),
            frequency=str(med.get("frequency", "")),
            route=str(med.get("route", "口服")),
            start_date=parse_date(med.get("start_date")) or date.today(),
            end_date=parse_date(med.get("end_date")),
            atc_code=med.get("atc_code"),
            chronic_category=med.get("chronic_category"),
            order_type=str(med.get("order_type", "长期")),
            department=med.get("department") or admission_order_info.get("department"),
            ordered_by=med.get("ordered_by") or admission_order_info.get("attending_physician"),
        )
        records.append(record)

    return records
