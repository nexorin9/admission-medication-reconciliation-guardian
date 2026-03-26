"""
药品知识图谱 - 核心数据模型
定义药品节点和关系结构
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DrugNode:
    """药品节点

    Attributes:
        name: 药品通用名称
        atc_code: ATC 分类编码
        dosage_spec: 剂量规格（如 "50mg/片"）
        contraindications: 禁忌症列表
        category: 药品类别（西药/中成药/中药饮片）
    """
    name: str
    atc_code: str
    dosage_spec: Optional[str] = None
    contraindications: list[str] = field(default_factory=list)
    category: str = "西药"

    def __hash__(self):
        return hash((self.name, self.atc_code))

    def __eq__(self, other):
        if not isinstance(other, DrugNode):
            return False
        return self.name == other.name and self.atc_code == other.atc_code


@dataclass
class DrugRelation:
    """药品关系

    Attributes:
        source: 源药品名称
        target: 目标药品名称
        relation_type: 关系类型
            - "同类替代": 同类药物可替代使用
            - "相互作用": 两药存在相互作用
            - "剂量等价": 剂量可等价转换
        description: 关系描述
        severity: 严重程度（仅对"相互作用"有效）："严重"/"中等"/"轻微"
    """
    source: str
    target: str
    relation_type: str  # 同类替代、相互作用、剂量等价
    description: str = ""
    severity: Optional[str] = None  # 严重/中等/轻微（仅对相互作用有效）

    def __hash__(self):
        return hash((self.source, self.target, self.relation_type))

    def __eq__(self, other):
        if not isinstance(other, DrugRelation):
            return False
        return (self.source == other.source and
                self.target == other.target and
                self.relation_type == other.relation_type)


# 预定义的关系类型常量
RELATION_TYPE_SUBSTITUTE = "同类替代"
RELATION_TYPE_INTERACTION = "相互作用"
RELATION_TYPE_DOSE_EQUIVALENCE = "剂量等价"
