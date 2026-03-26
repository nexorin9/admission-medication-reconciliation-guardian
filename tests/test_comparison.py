"""
用药对比引擎测试
测试漏续方检测、剂量变化检测、新增药品检测等功能
"""

import pytest
from datetime import date

from src.models.patient import PatientMedicationHistory
from src.models.admission_order import AdmissionMedication
from src.engine.comparison import (
    MedicationComparator,
    ComparisonResult,
    DrugMatch,
    _normalize_dosage,
    _is_same_drug,
    _calculate_dosage_change,
)
from src.engine.continuity_rules import (
    ImportanceLevel,
    get_importance_level,
    is_chronic_drug,
    ChronicDiseaseCategory,
)


class TestDosageNormalization:
    """测试剂量标准化"""

    def test_mg_dosage(self):
        assert _normalize_dosage("50mg") == 50.0
        assert _normalize_dosage("50 mg") == 50.0

    def test_g_dosage(self):
        assert _normalize_dosage("0.5g") == 500.0
        assert _normalize_dosage("1g") == 1000.0

    def test_microgram_dosage(self):
        assert _normalize_dosage("500μg") == 0.5
        assert _normalize_dosage("500mcg") == 0.5

    def test_iu_dosage(self):
        assert _normalize_dosage("4000IU") == 4.0
        assert _normalize_dosage("6000IU") == 6.0

    def test_empty_dosage(self):
        assert _normalize_dosage("") == 0.0
        assert _normalize_dosage(None) == 0.0

    def test_invalid_dosage(self):
        assert _normalize_dosage("abc") == 0.0


class TestDrugNameMatching:
    """测试药品名称匹配"""

    def test_exact_match(self):
        assert _is_same_drug("氨氯地平", "氨氯地平")

    def test_with_form(self):
        assert _is_same_drug("氨氯地平片", "氨氯地平")
        assert _is_same_drug("氨氯地平", "氨氯地平肠溶片")

    def test_partial_match(self):
        assert _is_same_drug("氨氯地平", "苯磺酸氨氯地平")
        assert _is_same_drug("阿司匹林", "阿司匹林肠溶片")

    def test_different_drugs(self):
        assert not _is_same_drug("氨氯地平", "硝苯地平")
        assert not _is_same_drug("二甲双胍", "格列美脲")


class TestDosageChangeCalculation:
    """测试剂量变化计算"""

    def test_no_change(self):
        is_changed, ratio = _calculate_dosage_change("50mg", "50mg")
        assert not is_changed
        assert ratio == 0.0

    def test_increase_50_percent(self):
        is_changed, ratio = _calculate_dosage_change("50mg", "75mg")
        assert is_changed
        assert abs(ratio - 0.5) < 0.01

    def test_decrease_50_percent(self):
        is_changed, ratio = _calculate_dosage_change("100mg", "50mg")
        assert is_changed
        assert abs(ratio - (-0.5)) < 0.01

    def test_small_change_within_threshold(self):
        is_changed, ratio = _calculate_dosage_change("100mg", "105mg")
        assert not is_changed

    def test_unit_conversion(self):
        is_changed, ratio = _calculate_dosage_change("0.05g", "50mg")
        assert not is_changed


class TestImportanceLevel:
    """测试重要性等级判断"""

    def test_known_hypertension_drug(self):
        level = get_importance_level("氨氯地平", "C08CA01", "高血压")
        assert level == ImportanceLevel.HIGH

    def test_known_diabetes_drug(self):
        level = get_importance_level("二甲双胍", "A10BA02", "糖尿病")
        assert level == ImportanceLevel.HIGH

    def test_known_antiplatelet_drug(self):
        level = get_importance_level("阿司匹林", "B01AC06", "冠心病")
        assert level == ImportanceLevel.HIGH

    def test_unknown_drug(self):
        level = get_importance_level("某药品", "XXXXXX", "")
        assert level == ImportanceLevel.LOW


class TestChronicDrugDetection:
    """测试慢病药品检测"""

    def test_hypertension_atc(self):
        assert is_chronic_drug("氨氯地平", "C08CA01", "") == True
        assert is_chronic_drug("培哚普利", "C09AA04", "") == True

    def test_diabetes_atc(self):
        assert is_chronic_drug("二甲双胍", "A10BA02", "") == True
        assert is_chronic_drug("格列美脲", "A10BB12", "") == True

    def test_coronary_atc(self):
        assert is_chronic_drug("阿司匹林", "B01AC06", "") == True
        assert is_chronic_drug("氯吡格雷", "B01AC04", "") == True

    def test_with_chronic_category(self):
        assert is_chronic_drug("某药", "", "高血压") == True
        assert is_chronic_drug("某药", "", "糖尿病") == True

    def test_non_chronic_drug(self):
        assert is_chronic_drug("布洛芬", "M01AE01", "") == False


class TestMedicationComparator:
    """测试用药对比器"""

    def setup_method(self):
        """设置测试数据"""
        self.comparator = MedicationComparator()

        # P001: 氨氯地平和二甲双胍漏续，阿托伐他汀续方（正常）
        self.outpatient_P001 = [
            PatientMedicationHistory(
                patient_id="P001",
                drug_name="氨氯地平",
                dosage="5mg",
                frequency="每日1次",
                atc_code="C08CA01",
                chronic_category="高血压",
                start_date=date(2023, 1, 15),
            ),
            PatientMedicationHistory(
                patient_id="P001",
                drug_name="二甲双胍",
                dosage="500mg",
                frequency="每日2次",
                atc_code="A10BA02",
                chronic_category="糖尿病",
                start_date=date(2023, 6, 10),
            ),
            PatientMedicationHistory(
                patient_id="P001",
                drug_name="阿托伐他汀",
                dosage="20mg",
                frequency="每晚1次",
                atc_code="C10AA01",
                chronic_category="高血脂",
                start_date=date(2023, 3, 20),
            ),
            PatientMedicationHistory(
                patient_id="P001",
                drug_name="阿司匹林",
                dosage="100mg",
                frequency="每日1次",
                atc_code="B01AC06",
                chronic_category="冠心病",
                start_date=date(2023, 1, 15),
            ),
        ]

        self.admission_P001 = [
            AdmissionMedication(
                patient_id="P001",
                drug_name="阿托伐他汀",
                dosage="20mg",
                frequency="每晚1次",
                atc_code="C10AA01",
                chronic_category="高血脂",
                start_date=date(2024, 3, 1),
            ),
            AdmissionMedication(
                patient_id="P001",
                drug_name="阿司匹林",
                dosage="100mg",
                frequency="每日1次",
                atc_code="B01AC06",
                chronic_category="冠心病",
                start_date=date(2024, 3, 1),
            ),
        ]

    def test_detect_omissions(self):
        """测试漏续方检测"""
        result = self.comparator.compare_medications(
            "P001", self.outpatient_P001, self.admission_P001
        )

        omissions = self.comparator.detect_omissions(result)

        assert len(omissions) == 2

        omission_names = [m.drug_name for m in omissions]
        assert "氨氯地平" in omission_names
        assert "二甲双胍" in omission_names

    def test_detect_continued_medications(self):
        """测试正常续方检测"""
        result = self.comparator.compare_medications(
            "P001", self.outpatient_P001, self.admission_P001
        )

        continued = [m for m in result.matches if m.is_continued]

        continued_names = [m.drug_name for m in continued]
        assert "阿托伐他汀" in continued_names
        assert "阿司匹林" in continued_names

    def test_no_omission_when_all_continued(self):
        """测试全部续方时无漏续"""
        result = self.comparator.compare_medications(
            "P001", self.admission_P001, self.admission_P001
        )

        omissions = self.comparator.detect_omissions(result)
        assert len(omissions) == 0

    def test_empty_outpatient_records(self):
        """测试门诊记录为空"""
        result = self.comparator.compare_medications(
            "P001", [], self.admission_P001
        )

        omissions = self.comparator.detect_omissions(result)
        assert len(omissions) == 0

        additions = self.comparator.detect_additions(result)
        # 入院药品都是慢病用药，应该被标记为新增
        assert len(additions) == 2

    def test_empty_admission_records(self):
        """测试入院记录为空（全部漏续）"""
        result = self.comparator.compare_medications(
            "P001", self.outpatient_P001, []
        )

        omissions = self.comparator.detect_omissions(result)
        # 所有门诊药品都漏续
        assert len(omissions) == 4


class TestDosageChangeDetection:
    """测试剂量变化检测"""

    def setup_method(self):
        """设置测试数据"""
        self.comparator = MedicationComparator()

    def test_dosage_decrease(self):
        """测试剂量减少（培哚普利从4mg减至2mg）"""
        outpatient = [
            PatientMedicationHistory(
                patient_id="P003",
                drug_name="培哚普利",
                dosage="4mg",
                frequency="每日1次",
                atc_code="C09AA04",
                chronic_category="高血压",
            )
        ]

        admission = [
            AdmissionMedication(
                patient_id="P003",
                drug_name="培哚普利",
                dosage="2mg",
                frequency="每日1次",
                start_date=date(2024, 3, 1),
                atc_code="C09AA04",
                chronic_category="高血压",
            )
        ]

        result = self.comparator.compare_medications("P003", outpatient, admission)
        dosage_changes = self.comparator.detect_dosage_changes(result)

        assert len(dosage_changes) == 1
        assert dosage_changes[0].dosage_change_ratio == -0.5  # 减少50%

    def test_dosage_increase(self):
        """测试剂量增加"""
        outpatient = [
            PatientMedicationHistory(
                patient_id="test",
                drug_name="美托洛尔",
                dosage="25mg",
                frequency="每日1次",
                atc_code="C07AB02",
                chronic_category="高血压",
            )
        ]

        admission = [
            AdmissionMedication(
                patient_id="test",
                drug_name="美托洛尔",
                dosage="50mg",
                frequency="每日1次",
                start_date=date(2024, 3, 1),
                atc_code="C07AB02",
                chronic_category="高血压",
            )
        ]

        result = self.comparator.compare_medications("test", outpatient, admission)
        dosage_changes = self.comparator.detect_dosage_changes(result)

        assert len(dosage_changes) == 1
        assert abs(dosage_changes[0].dosage_change_ratio - 1.0) < 0.01  # 增加100%

    def test_dosage_unchanged(self):
        """测试剂量未变"""
        outpatient = [
            PatientMedicationHistory(
                patient_id="test",
                drug_name="氨氯地平",
                dosage="5mg",
                frequency="每日1次",
                atc_code="C08CA01",
                chronic_category="高血压",
            )
        ]

        admission = [
            AdmissionMedication(
                patient_id="test",
                drug_name="氨氯地平",
                dosage="5mg",
                frequency="每日1次",
                start_date=date(2024, 3, 1),
                atc_code="C08CA01",
                chronic_category="高血压",
            )
        ]

        result = self.comparator.compare_medications("test", outpatient, admission)
        dosage_changes = self.comparator.detect_dosage_changes(result)

        assert len(dosage_changes) == 0


class TestAdditionDetection:
    """测试新增药品检测"""

    def setup_method(self):
        self.comparator = MedicationComparator()

    def test_detect_new_chronic_drug(self):
        """测试检测新增慢病药品"""
        outpatient = [
            PatientMedicationHistory(
                patient_id="test",
                drug_name="氨氯地平",
                dosage="5mg",
                frequency="每日1次",
                atc_code="C08CA01",
                chronic_category="高血压",
            )
        ]

        # 入院新增二甲双胍（慢病用药）
        admission = [
            AdmissionMedication(
                patient_id="test",
                drug_name="氨氯地平",
                dosage="5mg",
                frequency="每日1次",
                start_date=date(2024, 3, 1),
                atc_code="C08CA01",
                chronic_category="高血压",
            ),
            AdmissionMedication(
                patient_id="test",
                drug_name="二甲双胍",
                dosage="500mg",
                frequency="每日2次",
                start_date=date(2024, 3, 1),
                atc_code="A10BA02",
                chronic_category="糖尿病",
            ),
        ]

        result = self.comparator.compare_medications("test", outpatient, admission)
        additions = self.comparator.detect_additions(result)

        assert len(additions) == 1
        assert additions[0].drug_name == "二甲双胍"

    def test_ignore_new_temporary_drug(self):
        """测试忽略临时新增药品（不含慢病分类）"""
        outpatient = [
            PatientMedicationHistory(
                patient_id="test",
                drug_name="氨氯地平",
                dosage="5mg",
                frequency="每日1次",
                atc_code="C08CA01",
                chronic_category="高血压",
            )
        ]

        # 入院新增布洛芬（临时止痛药，无慢性病分类，ATC M01AE01不在慢病地图中）
        admission = [
            AdmissionMedication(
                patient_id="test",
                drug_name="氨氯地平",
                dosage="5mg",
                frequency="每日1次",
                start_date=date(2024, 3, 1),
                atc_code="C08CA01",
                chronic_category="高血压",
            ),
            AdmissionMedication(
                patient_id="test",
                drug_name="布洛芬",
                dosage="200mg",
                frequency="每日3次",
                start_date=date(2024, 3, 1),
                atc_code="M01AE01",  # 不在慢性病ATC地图中
                chronic_category=None,  # 无慢病分类
            ),
        ]

        result = self.comparator.compare_medications("test", outpatient, admission)
        additions = self.comparator.detect_additions(result)

        # 布洛芬是临时止痛药，且ATC不在慢病地图中，不应被标记为新增慢病药
        assert len(additions) == 0


class TestHighRiskDetection:
    """测试高风险检测"""

    def setup_method(self):
        self.comparator = MedicationComparator()

    def test_high_risk_omissions(self):
        """测试高风险漏续方检测"""
        outpatient = [
            PatientMedicationHistory(
                patient_id="test",
                drug_name="二甲双胍",
                dosage="500mg",
                frequency="每日2次",
                atc_code="A10BA02",
                chronic_category="糖尿病",  # 高重要性
            ),
            PatientMedicationHistory(
                patient_id="test",
                drug_name="某维生素",
                dosage="10mg",
                frequency="每日1次",
                atc_code="",  # 低重要性
                chronic_category=None,
            ),
        ]

        admission = []  # 全部漏续

        result = self.comparator.compare_medications("test", outpatient, admission)
        high_risk = self.comparator.get_high_risk_omissions(result)

        assert len(high_risk) == 1
        assert high_risk[0].drug_name == "二甲双胍"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])