"""
用药连续性规则定义
定义慢病药品分类和续方重要性等级规则
"""

from enum import Enum
from typing import Optional


class ChronicDiseaseCategory(str, Enum):
    """慢病分类枚举"""
    HYPERTENSION = "高血压"      # 高血压
    DIABETES = "糖尿病"         # 糖尿病
    CORONARY_HEART_DISEASE = "冠心病"  # 冠心病
    HYPERLIPIDEMIA = "高血脂"   # 高血脂
    ASTHMA = "哮喘"             # 哮喘
    CHRONIC_KIDNEY_DISEASE = "慢性肾病"  # 慢性肾病
    ANTICOAGULATION = "抗凝"    # 抗凝治疗
    THYROID = "甲状腺"          # 甲状腺疾病
    OSTEOPOROSIS = "骨质疏松"   # 骨质疏松
    ANEMIA = "贫血"             # 贫血


class ImportanceLevel(str, Enum):
    """续方重要性等级"""
    HIGH = "高"     # 必须续方，漏续风险极高
    MEDIUM = "中"   # 建议续方，漏续有一定风险
    LOW = "低"      # 可选择续方，漏续风险较低


# ATC编码前缀与慢病分类的映射
# 用于根据ATC编码判断药品属于哪种慢病分类
ATC_CATEGORY_MAP = {
    # 高血压 - 钙通道阻滞剂
    "C08CA": ChronicDiseaseCategory.HYPERTENSION,  # 氨氯地平、硝苯地平等
    "C08DA": ChronicDiseaseCategory.HYPERTENSION,  # 维拉帕米、地尔硫卓

    # 高血压 - ACE抑制剂
    "C09AA": ChronicDiseaseCategory.HYPERTENSION,  # 培哚普利、贝那普利、卡托普利等
    "C09BA": ChronicDiseaseCategory.HYPERTENSION,  # ACEI+利尿剂复方

    # 高血压 - ARB类
    "C09CA": ChronicDiseaseCategory.HYPERTENSION,  # 厄贝沙坦、缬沙坦、替米沙坦等

    # 高血压 - β受体阻滞剂
    "C07AB": ChronicDiseaseCategory.HYPERTENSION,  # 美托洛尔、比索洛尔

    # 高血压 - 利尿剂
    "C03CA": ChronicDiseaseCategory.HYPERTENSION,  # 呋塞米、托拉塞米（袢利尿剂）
    "C03DA": ChronicDiseaseCategory.HYPERTENSION,  # 螺内酯、依普利酮（保钾利尿剂）
    "C03AA": ChronicDiseaseCategory.HYPERTENSION,  # 氢氯噻嗪（噻嗪类利尿剂）

    # 糖尿病 - 双胍类
    "A10BA": ChronicDiseaseCategory.DIABETES,  # 二甲双胍

    # 糖尿病 - 磺脲类
    "A10BB": ChronicDiseaseCategory.DIABETES,  # 格列美脲、格列齐特、格列吡嗪

    # 糖尿病 - α葡萄糖苷酶抑制剂
    "A10BF": ChronicDiseaseCategory.DIABETES,  # 阿卡波糖、伏格列波糖

    # 糖尿病 - DPP-4抑制剂
    "A10BH": ChronicDiseaseCategory.DIABETES,  # 西格列汀、利格列汀

    # 糖尿病 - 胰岛素
    "A10AC": ChronicDiseaseCategory.DIABETES,  # 胰岛素（短效）
    "A10AD": ChronicDiseaseCategory.DIABETES,  # 胰岛素（预混）
    "A10AE": ChronicDiseaseCategory.DIABETES,  # 胰岛素（长效）

    # 高血脂 - 他汀类
    "C10AA": ChronicDiseaseCategory.HYPERLIPIDEMIA,  # 阿托伐他汀、瑞舒伐他汀、辛伐他汀

    # 高血脂 - 胆固醇吸收抑制剂 / 贝特类
    "C10AB": ChronicDiseaseCategory.HYPERLIPIDEMIA,  # 依折麦布、非诺贝特

    # 冠心病/抗血小板 - 抗血小板药
    "B01AC": ChronicDiseaseCategory.CORONARY_HEART_DISEASE,  # 阿司匹林、氯吡格雷、替格瑞洛

    # 抗凝
    "B01AA": ChronicDiseaseCategory.ANTICOAGULATION,  # 华法林
    "B01AB": ChronicDiseaseCategory.ANTICOAGULATION,  # 低分子肝素

    # 哮喘 - β2激动剂
    "R03AC": ChronicDiseaseCategory.ASTHMA,  # 沙美特罗、福美特罗

    # 哮喘 - 吸入性糖皮质激素
    "R03BA": ChronicDiseaseCategory.ASTHMA,  # 布地奈德、氟替卡松

    # 哮喘 - 抗胆碱能药
    "R03BB": ChronicDiseaseCategory.ASTHMA,  # 噻托溴铵、异丙托溴铵

    # 甲状腺
    "H03AA": ChronicDiseaseCategory.THYROID,  # 左甲状腺素、甲状腺片

    # 骨质疏松
    "H02AB": ChronicDiseaseCategory.OSTEOPOROSIS,  # 甲泼尼龙、泼尼松（糖皮质激素）
    "M05BA": ChronicDiseaseCategory.OSTEOPOROSIS,  # 双膦酸盐（实际用于骨质疏松）

    # 贫血 - 铁剂
    "B03AA": ChronicDiseaseCategory.ANEMIA,  # 铁剂
    "B03AC": ChronicDiseaseCategory.ANEMIA,  # 重组人EPO

    # 慢性肾病
    "A12AA": ChronicDiseaseCategory.CHRONIC_KIDNEY_DISEASE,  # 碳酸钙、醋酸钙（磷结合剂）
}


def get_chronic_category_by_atc(atc_code: str) -> Optional[ChronicDiseaseCategory]:
    """
    根据ATC编码获取慢病分类

    Args:
        atc_code: ATC编码

    Returns:
        慢病分类，如未匹配则返回None
    """
    if not atc_code:
        return None

    # ATC分类键为5位ATC编码（如C08CA、C09AA等）
    # 尝试5位前缀匹配
    if len(atc_code) >= 5:
        prefix_5 = atc_code[:5]
        if prefix_5 in ATC_CATEGORY_MAP:
            return ATC_CATEGORY_MAP[prefix_5]

    # 再尝试4位匹配
    prefix_4 = atc_code[:4]
    if prefix_4 in ATC_CATEGORY_MAP:
        return ATC_CATEGORY_MAP[prefix_4]

    return None


# 慢病分类对应的核心药物重要性等级
# 格式: {慢病分类: [(ATC前缀, 药品名关键词, 重要性等级), ...]}
CONTINUITY_RULES = {
    ChronicDiseaseCategory.HYPERTENSION: [
        # 钙通道阻滞剂 - 高血压首选药之一
        ("C08CA", "氨氯地平", ImportanceLevel.HIGH),
        ("C08CA", "硝苯地平", ImportanceLevel.HIGH),
        ("C08CA", "非洛地平", ImportanceLevel.HIGH),
        ("C08DA", "维拉帕米", ImportanceLevel.MEDIUM),
        ("C08DA", "地尔硫卓", ImportanceLevel.MEDIUM),
        # ACE抑制剂 - 高血压合并糖尿病、心衰首选
        ("C09AA", "培哚普利", ImportanceLevel.HIGH),
        ("C09AA", "贝那普利", ImportanceLevel.HIGH),
        ("C09AA", "卡托普利", ImportanceLevel.HIGH),
        ("C09AA", "雷米普利", ImportanceLevel.HIGH),
        ("C09AA", "依那普利", ImportanceLevel.HIGH),
        # ARB类 - 高血压合并糖尿病、心衰首选
        ("C09CA", "厄贝沙坦", ImportanceLevel.HIGH),
        ("C09CA", "缬沙坦", ImportanceLevel.HIGH),
        ("C09CA", "替米沙坦", ImportanceLevel.HIGH),
        # β受体阻滞剂 - 合并冠心病、心衰
        ("C07AB", "美托洛尔", ImportanceLevel.HIGH),
        ("C07AB", "比索洛尔", ImportanceLevel.HIGH),
        # 利尿剂 - 高血压常用药
        ("C03DA", "螺内酯", ImportanceLevel.MEDIUM),
        ("C03CA", "呋塞米", ImportanceLevel.MEDIUM),
        ("C03AA", "氢氯噻嗪", ImportanceLevel.MEDIUM),
    ],
    ChronicDiseaseCategory.DIABETES: [
        # 双胍类 - 2型糖尿病一线用药
        ("A10BA", "二甲双胍", ImportanceLevel.HIGH),
        # 磺脲类 - 胰岛素分泌剂
        ("A10BB", "格列美脲", ImportanceLevel.HIGH),
        ("A10BB", "格列齐特", ImportanceLevel.HIGH),
        ("A10BB", "格列吡嗪", ImportanceLevel.HIGH),
        ("A10BB", "格列喹酮", ImportanceLevel.MEDIUM),
        # α葡萄糖苷酶抑制剂
        ("A10BF", "阿卡波糖", ImportanceLevel.MEDIUM),
        ("A10BF", "伏格列波糖", ImportanceLevel.MEDIUM),
        # DPP-4抑制剂
        ("A10BH", "西格列汀", ImportanceLevel.MEDIUM),
        ("A10BH", "利格列汀", ImportanceLevel.MEDIUM),
        # 胰岛素 - 依赖性必须续
        ("A10AC", "胰岛素", ImportanceLevel.HIGH),
        ("A10AD", "胰岛素", ImportanceLevel.HIGH),
        ("A10AE", "胰岛素", ImportanceLevel.HIGH),
    ],
    ChronicDiseaseCategory.CORONARY_HEART_DISEASE: [
        # 抗血小板药 - 冠心病核心用药
        ("B01AC", "阿司匹林", ImportanceLevel.HIGH),
        ("B01AC", "氯吡格雷", ImportanceLevel.HIGH),
        ("B01AC", "替格瑞洛", ImportanceLevel.HIGH),
        ("B01AC", "替格瑞洛", ImportanceLevel.HIGH),
    ],
    ChronicDiseaseCategory.HYPERLIPIDEMIA: [
        # 他汀类 - 高血脂一线用药
        ("C10AA", "阿托伐他汀", ImportanceLevel.HIGH),
        ("C10AA", "瑞舒伐他汀", ImportanceLevel.HIGH),
        ("C10AA", "辛伐他汀", ImportanceLevel.HIGH),
        ("C10AA", "普伐他汀", ImportanceLevel.HIGH),
        # 胆固醇吸收抑制剂
        ("C10AB", "依折麦布", ImportanceLevel.MEDIUM),
    ],
    ChronicDiseaseCategory.ANTICOAGULATION: [
        # 抗凝药 - 房颤、静脉血栓核心用药
        ("B01AA", "华法林", ImportanceLevel.HIGH),
        ("B01AB", "低分子肝素", ImportanceLevel.HIGH),
    ],
    ChronicDiseaseCategory.ASTHMA: [
        # β2激动剂 - 哮喘急性发作和维持
        ("R03AC", "沙美特罗", ImportanceLevel.HIGH),
        ("R03AC", "福美特罗", ImportanceLevel.HIGH),
        ("R03AC", "特布他林", ImportanceLevel.MEDIUM),
        # 吸入性糖皮质激素 - 哮喘控制核心
        ("R03BA", "布地奈德", ImportanceLevel.HIGH),
        ("R03BA", "氟替卡松", ImportanceLevel.HIGH),
        # 抗胆碱能药
        ("R03BB", "噻托溴铵", ImportanceLevel.MEDIUM),
        ("R03BB", "异丙托溴铵", ImportanceLevel.MEDIUM),
    ],
    ChronicDiseaseCategory.CHRONIC_KIDNEY_DISEASE: [
        # 磷结合剂 - CKD高磷血症
        ("A12AA", "碳酸钙", ImportanceLevel.MEDIUM),
        ("A12AA", "醋酸钙", ImportanceLevel.MEDIUM),
        # 贫血治疗
        ("B03XA", "重组人EPO", ImportanceLevel.HIGH),
        ("B03AC", "重组人EPO", ImportanceLevel.HIGH),
    ],
    ChronicDiseaseCategory.THYROID: [
        # 甲状腺激素替代
        ("H03AA", "左甲状腺素", ImportanceLevel.HIGH),
        ("H03AA", "甲状腺片", ImportanceLevel.HIGH),
    ],
    ChronicDiseaseCategory.OSTEOPOROSIS: [
        # 糖皮质激素（骨质疏松风险）
        ("H02AB", "泼尼松", ImportanceLevel.MEDIUM),
        ("H02AB", "甲泼尼龙", ImportanceLevel.MEDIUM),
    ],
    ChronicDiseaseCategory.ANEMIA: [
        # 铁剂
        ("B03AA", "铁剂", ImportanceLevel.HIGH),
        ("B03AA", "硫酸亚铁", ImportanceLevel.HIGH),
        ("B03AC", "右旋糖酐铁", ImportanceLevel.HIGH),
    ],
}


def get_importance_level(
    drug_name: str,
    atc_code: str,
    chronic_category: str
) -> ImportanceLevel:
    """
    获取药品的续方重要性等级

    Args:
        drug_name: 药品名称
        atc_code: ATC编码
        chronic_category: 慢病分类字符串

    Returns:
        重要性等级
    """
    # 如果已知慢病分类，从规则中查找
    if chronic_category:
        try:
            cat = ChronicDiseaseCategory(chronic_category)
            rules = CONTINUITY_RULES.get(cat, [])

            for prefix, keyword, level in rules:
                if atc_code and atc_code.startswith(prefix):
                    return level
                if keyword in drug_name:
                    return level
        except ValueError:
            pass

    # 如果有ATC编码，尝试从ATC推断分类
    if atc_code:
        inferred_cat = get_chronic_category_by_atc(atc_code)
        if inferred_cat:
            rules = CONTINUITY_RULES.get(inferred_cat, [])
            for prefix, keyword, level in rules:
                if atc_code.startswith(prefix):
                    return level

    # 默认返回低重要性
    return ImportanceLevel.LOW


def is_chronic_drug(
    drug_name: str,
    atc_code: str,
    chronic_category: Optional[str]
) -> bool:
    """
    判断药品是否为慢病用药

    Args:
        drug_name: 药品名称
        atc_code: ATC编码
        chronic_category: 慢病分类字符串（None或空字符串表示未记录，需要ATC推断）

    Returns:
        是否为慢病用药
    """
    # 如果有明确的慢病分类（有效枚举值），直接返回True
    if chronic_category:
        try:
            ChronicDiseaseCategory(chronic_category)
            return True
        except ValueError:
            pass

    # 如果没有慢病分类信息（None或空字符串），通过ATC编码推断
    if not chronic_category and atc_code:
        return get_chronic_category_by_atc(atc_code) is not None

    return False