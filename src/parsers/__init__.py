"""解析器模块"""
from src.parsers.outpatient_parser import parse_outpatient_prescription
from src.parsers.inpatient_parser import parse_admission_orders

__all__ = [
    "parse_outpatient_prescription",
    "parse_admission_orders",
]
