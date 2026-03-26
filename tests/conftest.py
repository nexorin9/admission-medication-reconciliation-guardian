"""
pytest 配置和共享 fixtures
"""

import pytest
from datetime import date

from src.models.patient import PatientMedicationHistory
from src.models.admission_order import AdmissionMedication
from src.engine.comparison import MedicationComparator
from src.engine.continuity_rules import (
    ChronicDiseaseCategory,
    ImportanceLevel,
)


@pytest.fixture
def comparator():
    """用药对比器 fixture"""
    return MedicationComparator()


@pytest.fixture
def sample_outpatient_hypertension():
    """高血压患者门诊数据"""
    return [
        PatientMedicationHistory(
            patient_id="TEST001",
            drug_name="氨氯地平",
            dosage="5mg",
            frequency="每日1次",
            atc_code="C08CA01",
            chronic_category="高血压",
            start_date=date(2023, 1, 15),
        ),
        PatientMedicationHistory(
            patient_id="TEST001",
            drug_name="培哚普利",
            dosage="4mg",
            frequency="每日1次",
            atc_code="C09AA04",
            chronic_category="高血压",
            start_date=date(2023, 2, 20),
        ),
        PatientMedicationHistory(
            patient_id="TEST001",
            drug_name="阿托伐他汀",
            dosage="20mg",
            frequency="每晚1次",
            atc_code="C10AA01",
            chronic_category="高血脂",
            start_date=date(2023, 3, 20),
        ),
    ]


@pytest.fixture
def sample_outpatient_diabetes():
    """糖尿病患者门诊数据"""
    return [
        PatientMedicationHistory(
            patient_id="TEST002",
            drug_name="二甲双胍",
            dosage="500mg",
            frequency="每日2次",
            atc_code="A10BA02",
            chronic_category="糖尿病",
            start_date=date(2023, 1, 10),
        ),
        PatientMedicationHistory(
            patient_id="TEST002",
            drug_name="格列美脲",
            dosage="2mg",
            frequency="每日1次",
            atc_code="A10BB12",
            chronic_category="糖尿病",
            start_date=date(2023, 2, 15),
        ),
    ]


@pytest.fixture
def sample_outpatient_complex():
    """复杂合并症患者门诊数据"""
    return [
        PatientMedicationHistory(
            patient_id="TEST003",
            drug_name="氨氯地平",
            dosage="5mg",
            frequency="每日1次",
            atc_code="C08CA01",
            chronic_category="高血压",
            start_date=date(2023, 1, 15),
        ),
        PatientMedicationHistory(
            patient_id="TEST003",
            drug_name="二甲双胍",
            dosage="500mg",
            frequency="每日2次",
            atc_code="A10BA02",
            chronic_category="糖尿病",
            start_date=date(2023, 1, 15),
        ),
        PatientMedicationHistory(
            patient_id="TEST003",
            drug_name="阿司匹林",
            dosage="100mg",
            frequency="每日1次",
            atc_code="B01AC06",
            chronic_category="冠心病",
            start_date=date(2023, 1, 15),
        ),
        PatientMedicationHistory(
            patient_id="TEST003",
            drug_name="阿托伐他汀",
            dosage="20mg",
            frequency="每晚1次",
            atc_code="C10AA01",
            chronic_category="高血脂",
            start_date=date(2023, 1, 15),
        ),
        PatientMedicationHistory(
            patient_id="TEST003",
            drug_name="培哚普利",
            dosage="4mg",
            frequency="每日1次",
            atc_code="C09AA04",
            chronic_category="高血压",
            start_date=date(2023, 1, 15),
        ),
    ]


@pytest.fixture
def sample_admission_partial():
    """部分续方入院数据"""
    return [
        AdmissionMedication(
            patient_id="TEST001",
            drug_name="氨氯地平",
            dosage="5mg",
            frequency="每日1次",
            atc_code="C08CA01",
            chronic_category="高血压",
            start_date=date(2024, 3, 1),
        ),
        # 培哚普利漏续
        # 阿托伐他汀漏续
    ]


@pytest.fixture
def sample_admission_continuation():
    """正常续方入院数据"""
    return [
        AdmissionMedication(
            patient_id="TEST001",
            drug_name="氨氯地平",
            dosage="5mg",
            frequency="每日1次",
            atc_code="C08CA01",
            chronic_category="高血压",
            start_date=date(2024, 3, 1),
        ),
        AdmissionMedication(
            patient_id="TEST001",
            drug_name="培哚普利",
            dosage="4mg",
            frequency="每日1次",
            atc_code="C09AA04",
            chronic_category="高血压",
            start_date=date(2024, 3, 1),
        ),
        AdmissionMedication(
            patient_id="TEST001",
            drug_name="阿托伐他汀",
            dosage="20mg",
            frequency="每晚1次",
            atc_code="C10AA01",
            chronic_category="高血脂",
            start_date=date(2024, 3, 1),
        ),
    ]


@pytest.fixture
def sample_admission_dosage_changed():
    """剂量变化入院数据"""
    return [
        AdmissionMedication(
            patient_id="TEST001",
            drug_name="氨氯地平",
            dosage="5mg",
            frequency="每日1次",
            atc_code="C08CA01",
            chronic_category="高血压",
            start_date=date(2024, 3, 1),
        ),
        # 培哚普利剂量减半
        AdmissionMedication(
            patient_id="TEST001",
            drug_name="培哚普利",
            dosage="2mg",
            frequency="每日1次",
            atc_code="C09AA04",
            chronic_category="高血压",
            start_date=date(2024, 3, 1),
        ),
        AdmissionMedication(
            patient_id="TEST001",
            drug_name="阿托伐他汀",
            dosage="20mg",
            frequency="每晚1次",
            atc_code="C10AA01",
            chronic_category="高血脂",
            start_date=date(2024, 3, 1),
        ),
    ]


@pytest.fixture
def sample_admission_empty():
    """空入院数据（全漏续场景）"""
    return []


@pytest.fixture
def sample_report_dict():
    """示例报告字典"""
    return {
        "patient_id": "TEST001",
        "department": "心内科",
        "admission_date": "2024-03-01",
        "alert_level": "严重",
        "reconciliation_score": 35,
        "omissions": [
            {
                "drug_name": "二甲双胍",
                "atc_code": "A10BA02",
                "chronic_category": "糖尿病",
                "importance_level": "高",
                "outpatient_dosage": "500mg",
                "outpatient_frequency": "每日2次",
                "reason": "入院医嘱中未开立该药品",
                "risk_description": "【高风险】糖尿病核心用药，漏续可能导致血糖失控",
            },
            {
                "drug_name": "培哚普利",
                "atc_code": "C09AA04",
                "chronic_category": "高血压",
                "importance_level": "高",
                "outpatient_dosage": "4mg",
                "outpatient_frequency": "每日1次",
                "reason": "入院医嘱中未开立该药品",
                "risk_description": "【高风险】高血压核心用药，漏续可能导致血压失控",
            },
        ],
        "dosage_changes": [
            {
                "drug_name": "美托洛尔",
                "atc_code": "C07AB02",
                "chronic_category": "高血压",
                "importance_level": "高",
                "outpatient_dosage": "25mg",
                "admission_dosage": "12.5mg",
                "change_ratio": -0.5,
                "change_direction": "减少",
                "reason": "剂量减少50%，需确认是否为有意调整",
                "clinical_note": "【重要】剂量变化幅度超过50%，需密切监测疗效和不良反应",
            }
        ],
        "additions": [
            {
                "drug_name": "甲泼尼龙",
                "atc_code": "H02AB04",
                "chronic_category": "骨质疏松",
                "importance_level": "中",
                "admission_dosage": "4mg",
                "admission_frequency": "每日1次",
                "reason": "入院后新增慢病用药，需确认是否为病情需要",
            }
        ],
        "statistics": {
            "total_chronic_drugs": 5,
            "continued_drugs": 2,
            "omitted_drugs": 2,
            "dosage_changed_drugs": 1,
            "added_drugs": 1,
        },
        "high_risk_indicators": {
            "high_risk_omissions": 2,
            "critical_dosage_changes": 1,
        },
    }


@pytest.fixture
def sample_llm_advice():
    """示例 LLM 建议"""
    return {
        "advice": [
            {
                "drug_name": "二甲双胍",
                "action": "续方",
                "dosage": "500mg",
                "frequency": "每日2次",
                "priority": "高",
                "rationale": "糖尿病一线用药，漏续可能导致血糖失控",
            },
            {
                "drug_name": "培哚普利",
                "action": "续方",
                "dosage": "4mg",
                "frequency": "每日1次",
                "priority": "高",
                "rationale": "高血压合并糖尿病首选降压药",
            },
        ],
        "summary": "建议立即续方二甲双胍和培哚普利，密切监测血压血糖",
        "cautions": [
            "注意监测血压和血糖变化",
            "警惕高血钾风险（尤其肾功能不全患者）",
        ],
    }