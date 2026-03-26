"""
用药重整报告构建器测试
测试告警级别计算、重整评分计算、报告构建
"""

import pytest
from datetime import date

from src.engine.result_builder import (
    calculate_alert_level,
    calculate_reconciliation_score,
    build_report,
    _build_omission_item,
    _build_dosage_change_item,
    _build_addition_item,
)
from src.engine.comparison import ComparisonResult, DrugMatch
from src.engine.continuity_rules import ImportanceLevel, ChronicDiseaseCategory
from src.models.patient import PatientMedicationHistory
from src.models.admission_order import AdmissionMedication
from src.models.analysis_result import AlertLevel


class TestAlertLevelCalculation:
    """测试告警级别计算"""

    def test_critical_with_high_risk_omissions_2_or_more(self):
        """测试高风险漏续方>=2时为严重"""
        assert calculate_alert_level(
            high_risk_omissions=2,
            critical_dosage_changes=0,
            total_omissions=2,
            total_dosage_changes=0
        ) == AlertLevel.CRITICAL

    def test_critical_with_high_risk_omissions_1(self):
        """测试高风险漏续方>=1时为严重"""
        assert calculate_alert_level(
            high_risk_omissions=1,
            critical_dosage_changes=0,
            total_omissions=1,
            total_dosage_changes=0
        ) == AlertLevel.CRITICAL

    def test_critical_with_critical_dosage_changes_2_or_more(self):
        """测试显著剂量变化>=2时为严重"""
        assert calculate_alert_level(
            high_risk_omissions=0,
            critical_dosage_changes=2,
            total_omissions=0,
            total_dosage_changes=2
        ) == AlertLevel.CRITICAL

    def test_warning_with_critical_dosage_changes_1(self):
        """测试显著剂量变化>=1时为警告"""
        assert calculate_alert_level(
            high_risk_omissions=0,
            critical_dosage_changes=1,
            total_omissions=0,
            total_dosage_changes=1
        ) == AlertLevel.WARNING

    def test_warning_with_total_omissions_2_or_more(self):
        """测试总漏续方>=2时为警告"""
        assert calculate_alert_level(
            high_risk_omissions=0,
            critical_dosage_changes=0,
            total_omissions=2,
            total_dosage_changes=0
        ) == AlertLevel.WARNING

    def test_warning_with_total_dosage_changes_1(self):
        """测试总剂量变化>=1时为警告"""
        assert calculate_alert_level(
            high_risk_omissions=0,
            critical_dosage_changes=0,
            total_omissions=0,
            total_dosage_changes=1
        ) == AlertLevel.WARNING

    def test_info_with_single_omission(self):
        """测试仅有单个漏续方时为提示"""
        assert calculate_alert_level(
            high_risk_omissions=0,
            critical_dosage_changes=0,
            total_omissions=1,
            total_dosage_changes=0
        ) == AlertLevel.INFO

    def test_info_no_abnormalities(self):
        """测试无异常时为提示"""
        assert calculate_alert_level(
            high_risk_omissions=0,
            critical_dosage_changes=0,
            total_omissions=0,
            total_dosage_changes=0
        ) == AlertLevel.INFO


class TestReconciliationScoreCalculation:
    """测试重整评分计算"""

    def test_full_continuation_score(self):
        """测试完整续方得分（基础分 = 续方比例 * 60）"""
        score = calculate_reconciliation_score(
            total_chronic_drugs=4,
            continued_drugs=4,
            omitted_drugs=0,
            dosage_changed_drugs=0,
            added_drugs=0,
            high_risk_omissions=0,
            critical_dosage_changes=0,
        )
        # 基础分 = 续方比例(4/4) * 60 = 60
        assert score == 60

    def test_partial_continuation_score(self):
        """测试部分续方得分"""
        # 4 drugs, 2 continued: 2/4 * 60 = 30
        score = calculate_reconciliation_score(
            total_chronic_drugs=4,
            continued_drugs=2,
            omitted_drugs=2,
            dosage_changed_drugs=0,
            added_drugs=0,
            high_risk_omissions=0,
            critical_dosage_changes=0,
        )
        # 30 + 0 - 2*5 = 30 - 10 = 20
        assert score == 20

    def test_zero_chronic_drugs(self):
        """测试无慢病药品时得满分"""
        score = calculate_reconciliation_score(
            total_chronic_drugs=0,
            continued_drugs=0,
            omitted_drugs=0,
            dosage_changed_drugs=0,
            added_drugs=0,
            high_risk_omissions=0,
            critical_dosage_changes=0,
        )
        assert score == 100

    def test_high_risk_omission_penalty(self):
        """测试高风险漏续方扣分"""
        # 2 continued out of 4: 2/4 * 60 = 30
        # no omissions penalty (0 omitted)
        # but 1 high risk omission: -10
        score = calculate_reconciliation_score(
            total_chronic_drugs=4,
            continued_drugs=2,
            omitted_drugs=0,
            dosage_changed_drugs=0,
            added_drugs=0,
            high_risk_omissions=1,
            critical_dosage_changes=0,
        )
        # 30 - 10 = 20
        assert score == 20

    def test_critical_dosage_change_penalty(self):
        """测试显著剂量变化扣分"""
        score = calculate_reconciliation_score(
            total_chronic_drugs=4,
            continued_drugs=4,
            omitted_drugs=0,
            dosage_changed_drugs=0,
            added_drugs=0,
            high_risk_omissions=0,
            critical_dosage_changes=1,
        )
        # 60 - 5 = 55
        assert score == 55

    def test_addition_bonus(self):
        """测试新增药品加分"""
        score = calculate_reconciliation_score(
            total_chronic_drugs=4,
            continued_drugs=4,
            omitted_drugs=0,
            dosage_changed_drugs=0,
            added_drugs=2,
            high_risk_omissions=0,
            critical_dosage_changes=0,
        )
        # 60 + 2*5 = 70
        assert score == 70

    def test_score_minimum_zero(self):
        """测试分数最低为0"""
        score = calculate_reconciliation_score(
            total_chronic_drugs=4,
            continued_drugs=0,
            omitted_drugs=4,
            dosage_changed_drugs=4,
            added_drugs=0,
            high_risk_omissions=4,
            critical_dosage_changes=4,
        )
        # Should be clamped to 0
        assert score >= 0
        assert score <= 100

    def test_score_maximum_100(self):
        """测试分数最高为100"""
        score = calculate_reconciliation_score(
            total_chronic_drugs=4,
            continued_drugs=4,
            omitted_drugs=0,
            dosage_changed_drugs=0,
            added_drugs=10,  # Many additions could theoretically push over 100
            high_risk_omissions=0,
            critical_dosage_changes=0,
        )
        assert score <= 100


class TestBuildReport:
    """测试报告构建"""

    def test_build_report_with_omissions(self, comparator, sample_outpatient_hypertension, sample_admission_partial):
        """测试带漏续方的报告构建"""
        result = comparator.compare_medications(
            "TEST001", sample_outpatient_hypertension, sample_admission_partial
        )
        report = build_report("TEST001", result, department="心内科", admission_date="2024-03-01")

        assert report.patient_id == "TEST001"
        assert report.department == "心内科"
        assert report.admission_date == "2024-03-01"
        assert len(report.omissions) == 2  # 培哚普利和阿托伐他汀漏续
        assert report.omitted_drugs == 2
        assert report.continued_drugs == 1  # 只有氨氯地平续方

    def test_build_report_full_continuation(self, comparator, sample_outpatient_hypertension, sample_admission_continuation):
        """测试完整续方报告"""
        result = comparator.compare_medications(
            "TEST001", sample_outpatient_hypertension, sample_admission_continuation
        )
        report = build_report("TEST001", result)

        assert len(report.omissions) == 0
        assert len(report.dosage_changes) == 0
        assert report.continued_drugs == 3
        # 基础分 = 续方比例(3/3) * 60 = 60
        assert report.reconciliation_score == 60
        assert report.alert_level == AlertLevel.INFO

    def test_build_report_with_dosage_change(self, comparator, sample_outpatient_hypertension, sample_admission_dosage_changed):
        """测试带剂量变化的报告"""
        result = comparator.compare_medications(
            "TEST001", sample_outpatient_hypertension, sample_admission_dosage_changed
        )
        report = build_report("TEST001", result)

        assert len(report.dosage_changes) == 1
        assert report.dosage_changes[0].drug_name == "培哚普利"
        assert report.dosage_changes[0].outpatient_dosage == "4mg"
        assert report.dosage_changes[0].admission_dosage == "2mg"

    def test_build_report_empty_admission(self, comparator, sample_outpatient_complex, sample_admission_empty):
        """测试空入院数据的报告（全漏续）"""
        result = comparator.compare_medications(
            "TEST003", sample_outpatient_complex, sample_admission_empty
        )
        report = build_report("TEST003", result)

        assert len(report.omissions) == 5  # 所有慢病药都漏续
        assert report.alert_level == AlertLevel.CRITICAL
        assert report.high_risk_omissions >= 3  # 高血压、糖尿病、冠心病都是高重要性

    def test_build_report_with_additions(self, comparator, sample_outpatient_hypertension):
        """测试带新增药品的报告"""
        # 入院新增了二甲双胍（慢病用药）
        admission_with_addition = [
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
                drug_name="二甲双胍",
                dosage="500mg",
                frequency="每日2次",
                atc_code="A10BA02",
                chronic_category="糖尿病",
                start_date=date(2024, 3, 1),
            ),
        ]
        result = comparator.compare_medications(
            "TEST001", sample_outpatient_hypertension, admission_with_addition
        )
        report = build_report("TEST001", result)

        assert len(report.additions) == 1
        assert report.additions[0].drug_name == "二甲双胍"
        assert report.added_drugs == 1


class TestOmissionItemBuilder:
    """测试漏续方项构建"""

    def test_build_omission_high_importance(self):
        """测试高重要性漏续方项"""
        match = DrugMatch(
            drug_name="二甲双胍",
            atc_code="A10BA02",
            chronic_category="糖尿病",
            importance_level=ImportanceLevel.HIGH,
            outpatient_record=PatientMedicationHistory(
                patient_id="TEST",
                drug_name="二甲双胍",
                dosage="500mg",
                frequency="每日2次",
                atc_code="A10BA02",
                chronic_category="糖尿病",
                start_date=date(2023, 1, 1),
            ),
            admission_record=None,
            is_continued=False,
            is_dosage_changed=False,
        )

        item = _build_omission_item(match)
        assert item.drug_name == "二甲双胍"
        assert item.importance_level == "高"
        assert "高风险" in item.risk_description


class TestDosageChangeItemBuilder:
    """测试剂量变化项构建"""

    def test_build_dosage_change_decrease(self):
        """测试剂量减少项"""
        match = DrugMatch(
            drug_name="培哚普利",
            atc_code="C09AA04",
            chronic_category="高血压",
            importance_level=ImportanceLevel.HIGH,
            outpatient_record=PatientMedicationHistory(
                patient_id="TEST",
                drug_name="培哚普利",
                dosage="4mg",
                frequency="每日1次",
                atc_code="C09AA04",
                chronic_category="高血压",
                start_date=date(2023, 1, 1),
            ),
            admission_record=AdmissionMedication(
                patient_id="TEST",
                drug_name="培哚普利",
                dosage="2mg",
                frequency="每日1次",
                atc_code="C09AA04",
                chronic_category="高血压",
                start_date=date(2024, 3, 1),
            ),
            is_continued=False,
            is_dosage_changed=True,
            dosage_change_ratio=-0.5,
            outpatient_dosage="4mg",
            admission_dosage="2mg",
        )

        item = _build_dosage_change_item(match)
        assert item.drug_name == "培哚普利"
        assert item.outpatient_dosage == "4mg"
        assert item.admission_dosage == "2mg"
        assert item.change_direction == "减少"
        assert "50%" in item.reason


class TestAdditionItemBuilder:
    """测试新增药品项构建"""

    def test_build_addition_item(self):
        """测试新增药品项"""
        match = DrugMatch(
            drug_name="二甲双胍",
            atc_code="A10BA02",
            chronic_category="糖尿病",
            importance_level=ImportanceLevel.HIGH,
            outpatient_record=None,
            admission_record=AdmissionMedication(
                patient_id="TEST",
                drug_name="二甲双胍",
                dosage="500mg",
                frequency="每日2次",
                atc_code="A10BA02",
                chronic_category="糖尿病",
                start_date=date(2024, 3, 1),
            ),
            is_continued=False,
            is_dosage_changed=False,
            admission_dosage="500mg",
        )

        item = _build_addition_item(match)
        assert item.drug_name == "二甲双胍"
        assert item.admission_dosage == "500mg"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])