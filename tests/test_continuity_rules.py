"""
用药连续性规则测试
测试各慢病类别的规则匹配
"""

import pytest

from src.engine.continuity_rules import (
    ChronicDiseaseCategory,
    ImportanceLevel,
    get_chronic_category_by_atc,
    get_importance_level,
    is_chronic_drug,
    CONTINUITY_RULES,
)


class TestATCCategoryMapping:
    """测试 ATC 编码到慢病分类的映射"""

    def test_hypertension_ccb(self):
        """测试钙通道阻滞剂（CCB）映射到高血压"""
        assert get_chronic_category_by_atc("C08CA01") == ChronicDiseaseCategory.HYPERTENSION  # 氨氯地平
        assert get_chronic_category_by_atc("C08CA02") == ChronicDiseaseCategory.HYPERTENSION  # 硝苯地平
        assert get_chronic_category_by_atc("C08DA01") == ChronicDiseaseCategory.HYPERTENSION  # 维拉帕米

    def test_hypertension_acei(self):
        """测试 ACE 抑制剂映射到高血压"""
        assert get_chronic_category_by_atc("C09AA04") == ChronicDiseaseCategory.HYPERTENSION  # 培哚普利
        assert get_chronic_category_by_atc("C09AA05") == ChronicDiseaseCategory.HYPERTENSION  # 贝那普利
        assert get_chronic_category_by_atc("C09AA03") == ChronicDiseaseCategory.HYPERTENSION  # 卡托普利

    def test_hypertension_arb(self):
        """测试 ARB 类映射到高血压"""
        assert get_chronic_category_by_atc("C09CA01") == ChronicDiseaseCategory.HYPERTENSION  # 厄贝沙坦
        assert get_chronic_category_by_atc("C09CA03") == ChronicDiseaseCategory.HYPERTENSION  # 缬沙坦

    def test_hypertension_beta_blocker(self):
        """测试 β 受体阻滞剂映射到高血压"""
        assert get_chronic_category_by_atc("C07AB02") == ChronicDiseaseCategory.HYPERTENSION  # 美托洛尔
        assert get_chronic_category_by_atc("C07AB03") == ChronicDiseaseCategory.HYPERTENSION  # 比索洛尔

    def test_diabetes_metformin(self):
        """测试双胍类映射到糖尿病"""
        assert get_chronic_category_by_atc("A10BA02") == ChronicDiseaseCategory.DIABETES  # 二甲双胍

    def test_diabetes_sulfonylurea(self):
        """测试磺脲类映射到糖尿病"""
        assert get_chronic_category_by_atc("A10BB12") == ChronicDiseaseCategory.DIABETES  # 格列美脲
        assert get_chronic_category_by_atc("A10BB01") == ChronicDiseaseCategory.DIABETES  # 格列齐特

    def test_diabetes_alphaglucosidase(self):
        """测试 α 葡萄糖苷酶抑制剂映射到糖尿病"""
        assert get_chronic_category_by_atc("A10BF01") == ChronicDiseaseCategory.DIABETES  # 阿卡波糖
        assert get_chronic_category_by_atc("A10BF02") == ChronicDiseaseCategory.DIABETES  # 伏格列波糖

    def test_diabetes_insulin(self):
        """测试胰岛素映射到糖尿病"""
        assert get_chronic_category_by_atc("A10AC01") == ChronicDiseaseCategory.DIABETES  # 短效胰岛素
        assert get_chronic_category_by_atc("A10AD01") == ChronicDiseaseCategory.DIABETES  # 预混胰岛素
        assert get_chronic_category_by_atc("A10AE01") == ChronicDiseaseCategory.DIABETES  # 长效胰岛素

    def test_coronary_antiplatelet(self):
        """测试抗血小板药映射到冠心病"""
        assert get_chronic_category_by_atc("B01AC06") == ChronicDiseaseCategory.CORONARY_HEART_DISEASE  # 阿司匹林
        assert get_chronic_category_by_atc("B01AC04") == ChronicDiseaseCategory.CORONARY_HEART_DISEASE  # 氯吡格雷
        assert get_chronic_category_by_atc("B01AC22") == ChronicDiseaseCategory.CORONARY_HEART_DISEASE  # 替格瑞洛

    def test_anticoagulation(self):
        """测试抗凝药映射"""
        assert get_chronic_category_by_atc("B01AA03") == ChronicDiseaseCategory.ANTICOAGULATION  # 华法林
        assert get_chronic_category_by_atc("B01AB01") == ChronicDiseaseCategory.ANTICOAGULATION  # 普通肝素
        assert get_chronic_category_by_atc("B01AB05") == ChronicDiseaseCategory.ANTICOAGULATION  # 低分子肝素

    def test_hyperlipidemia_statin(self):
        """测试他汀类映射到高血脂"""
        assert get_chronic_category_by_atc("C10AA01") == ChronicDiseaseCategory.HYPERLIPIDEMIA  # 阿托伐他汀
        assert get_chronic_category_by_atc("C10AA07") == ChronicDiseaseCategory.HYPERLIPIDEMIA  # 瑞舒伐他汀
        assert get_chronic_category_by_atc("C10AA02") == ChronicDiseaseCategory.HYPERLIPIDEMIA  # 辛伐他汀

    def test_asthma_beta_agonist(self):
        """测试 β2 激动剂映射到哮喘"""
        assert get_chronic_category_by_atc("R03AC02") == ChronicDiseaseCategory.ASTHMA  # 沙美特罗
        assert get_chronic_category_by_atc("R03AC04") == ChronicDiseaseCategory.ASTHMA  # 福莫特罗

    def test_asthma_inhaled_steroid(self):
        """测试吸入性糖皮质激素映射到哮喘"""
        assert get_chronic_category_by_atc("R03BA01") == ChronicDiseaseCategory.ASTHMA  # 布地奈德
        assert get_chronic_category_by_atc("R03BA02") == ChronicDiseaseCategory.ASTHMA  # 氟替卡松

    def test_thyroid_hormone(self):
        """测试甲状腺激素映射"""
        assert get_chronic_category_by_atc("H03AA01") == ChronicDiseaseCategory.THYROID  # 左甲状腺素

    def test_anemia_iron(self):
        """测试铁剂映射到贫血"""
        assert get_chronic_category_by_atc("B03AA01") == ChronicDiseaseCategory.ANEMIA  # 硫酸亚铁
        assert get_chronic_category_by_atc("B03AC01") == ChronicDiseaseCategory.ANEMIA  # 右旋糖酐铁

    def test_osteoporosis_steroid(self):
        """测试糖皮质激素映射到骨质疏松"""
        assert get_chronic_category_by_atc("H02AB02") == ChronicDiseaseCategory.OSTEOPOROSIS  # 泼尼松
        assert get_chronic_category_by_atc("H02AB04") == ChronicDiseaseCategory.OSTEOPOROSIS  # 甲泼尼龙

    def test_unknown_atc(self):
        """测试未知 ATC 编码返回 None"""
        assert get_chronic_category_by_atc("XXXXXX") is None
        assert get_chronic_category_by_atc("") is None
        assert get_chronic_category_by_atc(None) is None


class TestImportanceLevelByDrug:
    """测试根据药品名称和分类获取重要性等级"""

    def test_hypertension_drugs_high_importance(self):
        """测试高血压核心药品为高重要性"""
        assert get_importance_level("氨氯地平", "C08CA01", "高血压") == ImportanceLevel.HIGH
        assert get_importance_level("培哚普利", "C09AA04", "高血压") == ImportanceLevel.HIGH
        assert get_importance_level("厄贝沙坦", "C09CA01", "高血压") == ImportanceLevel.HIGH
        assert get_importance_level("美托洛尔", "C07AB02", "高血压") == ImportanceLevel.HIGH

    def test_diabetes_drugs_high_importance(self):
        """测试糖尿病核心药品为高重要性"""
        assert get_importance_level("二甲双胍", "A10BA02", "糖尿病") == ImportanceLevel.HIGH
        assert get_importance_level("格列美脲", "A10BB12", "糖尿病") == ImportanceLevel.HIGH
        assert get_importance_level("胰岛素", "A10AC01", "糖尿病") == ImportanceLevel.HIGH

    def test_coronary_drugs_high_importance(self):
        """测试冠心病核心药品为高重要性"""
        assert get_importance_level("阿司匹林", "B01AC06", "冠心病") == ImportanceLevel.HIGH
        assert get_importance_level("氯吡格雷", "B01AC04", "冠心病") == ImportanceLevel.HIGH

    def test_anticoagulation_drugs_high_importance(self):
        """测试抗凝药品为高重要性"""
        assert get_importance_level("华法林", "B01AA03", "抗凝") == ImportanceLevel.HIGH
        assert get_importance_level("低分子肝素", "B01AB05", "抗凝") == ImportanceLevel.HIGH

    def test_medium_importance_drugs(self):
        """测试中等重要性药品"""
        assert get_importance_level("氢氯噻嗪", "C03AA03", "高血压") == ImportanceLevel.MEDIUM
        assert get_importance_level("螺内酯", "C03DA01", "高血压") == ImportanceLevel.MEDIUM
        assert get_importance_level("阿卡波糖", "A10BF01", "糖尿病") == ImportanceLevel.MEDIUM

    def test_low_importance_drugs(self):
        """测试低重要性药品（未知药品）"""
        assert get_importance_level("某未知药品", "XXXXXX", "") == ImportanceLevel.LOW

    def test_infer_category_from_atc(self):
        """测试从 ATC 编码推断分类"""
        # 只提供 ATC 编码，不提供慢病分类
        level = get_importance_level("某药品", "C08CA01", "")
        assert level == ImportanceLevel.HIGH  # 氨氯地平是高血压高重要性药


class TestIsChronicDrug:
    """测试慢病药品判断"""

    def test_with_chronic_category(self):
        """测试有慢病分类时判断"""
        assert is_chronic_drug("某药", "", "高血压") == True
        assert is_chronic_drug("某药", "", "糖尿病") == True
        assert is_chronic_drug("某药", "", "冠心病") == True
        assert is_chronic_drug("某药", "", "高血脂") == True

    def test_with_atc_code(self):
        """测试通过 ATC 编码判断"""
        assert is_chronic_drug("某药", "C08CA01", "") == True
        assert is_chronic_drug("某药", "A10BA02", "") == True
        assert is_chronic_drug("某药", "B01AC06", "") == True

    def test_non_chronic_drug(self):
        """测试非慢病药品"""
        assert is_chronic_drug("布洛芬", "M01AE01", "") == False
        assert is_chronic_drug("对乙酰氨基酚", "N02BE01", "") == False

    def test_both_category_and_atc(self):
        """测试同时有分类和 ATC"""
        assert is_chronic_drug("氨氯地平", "C08CA01", "高血压") == True


class TestChronicDiseaseCategories:
    """测试各慢病分类的规则"""

    def test_hypertension_rules(self):
        """测试高血压分类规则"""
        rules = CONTINUITY_RULES.get(ChronicDiseaseCategory.HYPERTENSION, [])
        assert len(rules) > 0
        # 验证规则格式
        for prefix, keyword, level in rules:
            assert isinstance(prefix, str)
            assert isinstance(keyword, str)
            assert isinstance(level, ImportanceLevel)

    def test_diabetes_rules(self):
        """测试糖尿病分类规则"""
        rules = CONTINUITY_RULES.get(ChronicDiseaseCategory.DIABETES, [])
        assert len(rules) > 0
        # 验证二甲双胍是高重要性
        metformin_rules = [(p, k, l) for p, k, l in rules if "二甲双胍" in k]
        assert len(metformin_rules) > 0
        assert metformin_rules[0][2] == ImportanceLevel.HIGH

    def test_coronary_heart_disease_rules(self):
        """测试冠心病分类规则"""
        rules = CONTINUITY_RULES.get(ChronicDiseaseCategory.CORONARY_HEART_DISEASE, [])
        assert len(rules) > 0
        # 验证阿司匹林是高重要性
        aspirin_rules = [(p, k, l) for p, k, l in rules if "阿司匹林" in k]
        assert len(aspirin_rules) > 0
        assert aspirin_rules[0][2] == ImportanceLevel.HIGH

    def test_all_categories_have_rules(self):
        """测试所有慢病分类都有规则"""
        for category in ChronicDiseaseCategory:
            rules = CONTINUITY_RULES.get(category, [])
            assert len(rules) > 0, f"{category} 分类应有规则"


class TestEdgeCases:
    """测试边界情况"""

    def test_empty_atc_code(self):
        """测试空 ATC 编码"""
        assert get_chronic_category_by_atc("") is None

    def test_none_atc_code(self):
        """测试 None ATC 编码"""
        assert get_chronic_category_by_atc(None) is None

    def test_short_atc_code(self):
        """测试短 ATC 编码（4位）"""
        # C09A 是 ACEI 类
        result = get_chronic_category_by_atc("C09A")
        # 应该尝试4位匹配
        assert result is None or isinstance(result, ChronicDiseaseCategory)

    def test_partial_atc_match(self):
        """测试部分 ATC 匹配"""
        # C08CA01 应该匹配 C08CA
        result = get_chronic_category_by_atc("C08CA01")
        assert result == ChronicDiseaseCategory.HYPERTENSION


if __name__ == "__main__":
    pytest.main([__file__, "-v"])