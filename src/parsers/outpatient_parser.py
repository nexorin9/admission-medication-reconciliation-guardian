"""门诊处方解析器"""
import json
from datetime import date
from pathlib import Path
from typing import List, Union

from src.models.patient import PatientMedicationHistory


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


def parse_outpatient_prescription(file_path: str) -> List[PatientMedicationHistory]:
    """
    解析门诊处方文件（JSON/CSV），返回患者用药记录列表。

    支持的 JSON 格式：
    {
      "patient": { "id": "...", "name": "...", "admission_date": "..." },
      "medications": [
        {
          "drug_name": "氨氯地平片",
          "brand_name": "络活喜",
          "dosage": "5mg",
          "frequency": "每日1次",
          "route": "口服",
          "start_date": "2024-01-01",
          "end_date": "2024-03-01",
          "atc_code": "C08CA01",
          "chronic_category": "高血压",
          "prescrible_department": "心内科",
          "prescriber": "张医生"
        }
      ]
    }
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"门诊处方文件不存在: {file_path}")

    records: List[PatientMedicationHistory] = []

    if path.suffix.lower() == ".json":
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        records = _parse_json(data)
    else:
        raise ValueError(f"不支持的文件格式: {path.suffix}，仅支持 JSON")

    return records


def _parse_json(data: dict) -> List[PatientMedicationHistory]:
    """解析 JSON 格式的门诊处方数据"""
    patient_info = data.get("patient", {})
    patient_id = str(patient_info.get("id", ""))
    medications = data.get("medications", [])

    records = []
    for med in medications:
        record = PatientMedicationHistory(
            patient_id=patient_id,
            drug_name=str(med.get("drug_name", "")),
            brand_name=med.get("brand_name"),
            dosage=str(med.get("dosage", "")),
            frequency=str(med.get("frequency", "")),
            route=str(med.get("route", "口服")),
            start_date=parse_date(med.get("start_date")),
            end_date=parse_date(med.get("end_date")),
            atc_code=med.get("atc_code"),
            chronic_category=med.get("chronic_category"),
            prescrible_department=med.get("prescrible_department"),
            prescriber=med.get("prescriber"),
        )
        records.append(record)

    return records
