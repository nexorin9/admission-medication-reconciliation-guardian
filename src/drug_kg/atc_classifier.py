"""
ATC 药品分类系统
支持 ATC 分类查询和分类树构建
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ATCCode:
    """ATC 分类节点

    Attributes:
        code: ATC 编码（如 "C09AA"）
        name: 分类名称（如 "ACE 抑制剂类"）
        level: 分类层级（1-5）
        parent_code: 父级编码（除第一层级外均有父级）
        description: 分类描述
    """
    code: str
    name: str
    level: int
    parent_code: Optional[str] = None
    description: str = ""

    def __str__(self):
        return f"{self.code} - {self.name}"

    def __hash__(self):
        return hash(self.code)

    def __eq__(self, other):
        if not isinstance(other, ATCCode):
            return False
        return self.code == other.code


# ATC 分类层级名称映射
ATC_LEVEL_NAMES = {
    1: "解剖学分类（解剖学主群）",
    2: "治疗学分类（治疗亚群）",
    3: "药理学分类（药理学亚群）",
    4: "化学分类（化学亚群）",
    5: "化学物质（单一物质）",
}

# 常用慢病相关 ATC 分类前缀
CHRONIC_DISEASE_ATC_PREFIXES = {
    "C09": "高血压（肾素-血管紧张素系统）",
    "C07": "高血压（β受体阻滞剂）",
    "C08": "高血压（钙通道阻滞剂）",
    "C03": "高血压（利尿剂）",
    "C10": "高血脂",
    "A10": "糖尿病",
    "B01": "抗血栓/抗凝",
    "R03": "哮喘/COPD",
    "N06": "抑郁/焦虑",
    "M05": "骨质疏松",
    "N02": "镇痛",
}


def load_atc_tree() -> dict[str, ATCCode]:
    """加载 ATC 标准分类树

    Returns:
        ATC 编码到 ATCCode 对象的字典
    """
    atc_tree: dict[str, ATCCode] = {}

    # 第一层级：解剖学分类（字母）
    anatomical_groups = {
        "A": "消化系统及代谢",
        "B": "血液及造血器官",
        "C": "心血管系统",
        "D": "皮肤科用药",
        "G": "泌尿生殖系统及性激素",
        "H": "系统性激素及避孕药",
        "J": "抗感染药",
        "L": "抗肿瘤药及免疫用药",
        "M": "肌肉-骨骼系统",
        "N": "神经系统",
        "P": "抗寄生虫药",
        "R": "呼吸系统",
        "S": "感觉器官",
        "V": "其他",
    }
    for code, name in anatomical_groups.items():
        atc_tree[code] = ATCCode(
            code=code,
            name=name,
            level=1,
            description=ATC_LEVEL_NAMES[1],
        )

    # 第二层级：治疗学分类（两位数字）
    therapeutic_groups: dict[str, dict[str, str]] = {
        "A": {
            "10": "糖尿病用药",
            "11": "维生素类",
            "12": "补血剂",
        },
        "B": {
            "01": "抗血栓药",
            "03": "止血药",
        },
        "C": {
            "01": "心脏治疗药",
            "02": "抗高血压药",
            "03": "利尿剂",
            "07": "β受体阻滞剂",
            "08": "钙通道阻滞剂",
            "09": "作用于肾素-血管紧张素系统的药物",
            "10": "血脂调节药",
        },
        "N": {
            "02": "镇痛药",
            "03": "抗癫痫药",
            "05": "精神安定药",
            "06": "精神类药物",
        },
        "R": {
            "03": "阻塞性气管疾病用药",
        },
        "M": {
            "05": "治疗骨疾病的药物",
        },
    }

    for group_code, subgroups in therapeutic_groups.items():
        for subgroup_code, name in subgroups.items():
            code = group_code + subgroup_code
            atc_tree[code] = ATCCode(
                code=code,
                name=name,
                level=2,
                parent_code=group_code,
                description=ATC_LEVEL_NAMES[2],
            )

    # 第三层级：药理学分类（字母）
    pharmacological_groups: dict[str, dict[str, str]] = {
        "A10": {
            "A": "胰岛素",
            "B": "非胰岛素降糖药",
        },
        "C09": {
            "A": "ACE 抑制剂",
            "B": "血管紧张素II拮抗剂",
        },
        "C07": {
            "A": "β受体阻滞剂",
        },
        "C08": {
            "A": "二氢吡啶类",
            "B": "非二氢吡啶类",
        },
        "C10": {
            "A": "血脂调节药（主要降胆固醇）",
            "B": "血脂调节药（主要降甘油三酯）",
        },
        "B01": {
            "A": "抗血栓药（维生素K拮抗剂）",
            "B": "抗血栓药（肝素类）",
            "C": "抗血小板药",
        },
    }

    for group_code, subgroups in pharmacological_groups.items():
        for subgroup_code, name in subgroups.items():
            code = group_code + subgroup_code
            atc_tree[code] = ATCCode(
                code=code,
                name=name,
                level=3,
                parent_code=group_code,
                description=ATC_LEVEL_NAMES[3],
            )

    # 第四层级：化学分类（字母）
    chemical_groups: dict[str, dict[str, str]] = {
        "C09AA": {
            "01": "卡托普利",
            "02": "依那普利",
            "03": "赖诺普利",
            "04": "培哚普利",
            "05": "贝那普利",
        },
        "C09CA": {
            "01": "氯沙坦",
            "02": "缬沙坦",
            "03": "厄贝沙坦",
            "04": "坎地沙坦",
        },
        "A10BH": {
            "01": "DPP-4 抑制剂",
            "02": "GLP-1 受体激动剂（注射）",
        },
        "A10BD": {
            "01": "二甲双胍+磺酰脲类复方",
            "02": "二甲双胍+吡格列酮复方",
        },
        "C10AA": {
            "01": "洛伐他汀",
            "02": "辛伐他汀",
            "03": "普伐他汀",
            "04": "氟伐他汀",
            "05": "阿托伐他汀",
            "06": "瑞舒伐他汀",
        },
        "B01AC": {
            "01": "阿司匹林",
            "04": "氯吡格雷",
            "06": "替格瑞洛",
        },
        "R03AK": {
            "01": "吸入性糖皮质激素+长效β2受体激动剂复方",
        },
        "R03BA": {
            "01": "布地奈德",
            "02": "氟替卡松",
            "03": "倍氯米松",
        },
        "R03AC": {
            "02": "沙丁胺醇",
            "03": "特布他林",
        },
    }

    for group_code, subgroups in chemical_groups.items():
        for subgroup_code, name in subgroups.items():
            code = group_code + subgroup_code
            atc_tree[code] = ATCCode(
                code=code,
                name=name,
                level=4,
                parent_code=group_code,
                description=ATC_LEVEL_NAMES[4],
            )

    return atc_tree


def get_atc_by_prefix(atc_tree: dict[str, ATCCode], prefix: str) -> list[ATCCode]:
    """根据 ATC 编码前缀查找所有匹配的分类

    Args:
        atc_tree: ATC 分类树
        prefix: ATC 编码前缀（如 "C09" 匹配所有 C09 开头的分类）

    Returns:
        匹配的 ATCCode 列表
    """
    return [atc for code, atc in atc_tree.items() if code.startswith(prefix)]


def get_atc_chain(atc_tree: dict[str, ATCCode], code: str) -> list[ATCCode]:
    """获取 ATC 编码的完整分类链（从根到该节点）

    Args:
        atc_tree: ATC 分类树
        code: ATC 编码

    Returns:
        从第一层级到该节点的 ATCCode 列表
    """
    chain: list[ATCCode] = []
    current_code: str | None = code

    while current_code and current_code in atc_tree:
        atc = atc_tree[current_code]
        chain.insert(0, atc)
        current_code = atc.parent_code

    return chain
