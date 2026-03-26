"""
药品知识图谱构建器
构建和管理药品知识图谱，支持药品查询、同类替代、相互作用查询
"""

import json
from typing import Optional

import networkx as nx

from .drug_graph import (
    DrugNode,
    DrugRelation,
    RELATION_TYPE_INTERACTION,
    RELATION_TYPE_SUBSTITUTE,
)
from .atc_classifier import ATCCode, load_atc_tree
from .interaction_rules import query_interactions


class DrugKnowledgeGraph:
    """药品知识图谱

    基于 NetworkX 构建的药品知识图谱，支持：
    - 药品节点管理
    - 药品关系管理
    - 同类替代查询
    - 药物相互作用查询
    - ATC 分类查询
    """

    def __init__(self):
        self.graph: nx.MultiDiGraph = nx.MultiDiGraph()
        self.atc_tree: dict[str, ATCCode] = load_atc_tree()
        self._drugs: dict[str, DrugNode] = {}
        self._relations: list[DrugRelation] = []

    def add_drug(self, drug: DrugNode) -> None:
        """添加药品节点

        Args:
            drug: 药品节点
        """
        if drug.name in self._drugs:
            # 更新已存在的药品
            self._drugs[drug.name].__dict__.update(drug.__dict__)
        else:
            self._drugs[drug.name] = drug

        self.graph.add_node(
            drug.name,
            atc_code=drug.atc_code,
            dosage_spec=drug.dosage_spec,
            contraindications=drug.contraindications,
            category=drug.category,
        )

    def add_relation(self, relation: DrugRelation) -> None:
        """添加药品关系

        Args:
            relation: 药品关系
        """
        if relation.source not in self._drugs:
            raise ValueError(f"源药品 {relation.source} 未添加到图谱中")
        if relation.target not in self._drugs:
            raise ValueError(f"目标药品 {relation.target} 未添加到图谱中")

        self._relations.append(relation)

        self.graph.add_edge(
            relation.source,
            relation.target,
            relation_type=relation.relation_type,
            description=relation.description,
            severity=relation.severity,
        )

    def find_similar_drugs(self, drug_name: str) -> list[DrugNode]:
        """查找同类药品

        Args:
            drug_name: 药品名称

        Returns:
            同类药品列表
        """
        if drug_name not in self._drugs:
            return []

        similar = []
        drug = self._drugs[drug_name]

        for name, node in self._drugs.items():
            if name != drug_name and node.atc_code == drug.atc_code:
                similar.append(node)

        return similar

    def find_alternatives(self, drug_name: str) -> list[DrugNode]:
        """查找同类替代药品

        Args:
            drug_name: 药品名称

        Returns:
            替代药品列表
        """
        if drug_name not in self._drugs:
            return []

        alternatives = []

        # 查找直接替代关系
        for relation in self._relations:
            if relation.relation_type == RELATION_TYPE_SUBSTITUTE:
                if relation.source == drug_name:
                    if relation.target in self._drugs:
                        alternatives.append(self._drugs[relation.target])
                elif relation.target == drug_name:
                    if relation.source in self._drugs:
                        alternatives.append(self._drugs[relation.source])

        # 通过 ATC 分类查找同类药品
        drug = self._drugs[drug_name]
        atc_prefix = drug.atc_code[:4]  # 使用前4位 ATC 编码匹配

        for name, node in self._drugs.items():
            if name != drug_name and name not in [a.name for a in alternatives]:
                if node.atc_code.startswith(atc_prefix) or drug.atc_code.startswith(node.atc_code[:4]):
                    alternatives.append(node)

        return alternatives

    def query_drug_interactions(self, drug_list: list[str]) -> list[DrugRelation]:
        """查询药物相互作用

        Args:
            drug_list: 药品名称列表

        Returns:
            存在的相互作用列表
        """
        return query_interactions(drug_list)

    def get_drug_info(self, drug_name: str) -> Optional[DrugNode]:
        """获取药品信息

        Args:
            drug_name: 药品名称

        Returns:
            药品节点，如不存在则返回 None
        """
        return self._drugs.get(drug_name)

    def get_atc_info(self, atc_code: str) -> Optional[ATCCode]:
        """获取 ATC 分类信息

        Args:
            atc_code: ATC 编码

        Returns:
            ATCCode 对象，如不存在则返回 None
        """
        return self.atc_tree.get(atc_code)

    def get_drugs_by_atc_prefix(self, prefix: str) -> list[DrugNode]:
        """根据 ATC 前缀查找药品

        Args:
            prefix: ATC 编码前缀

        Returns:
            匹配的药品列表
        """
        return [
            node for name, node in self._drugs.items()
            if node.atc_code.startswith(prefix)
        ]

    def load_drug_dict(self, file_path: str) -> None:
        """从 JSON 文件加载药品字典

        Args:
            file_path: JSON 文件路径
        """
        with open(file_path, "r", encoding="utf-8") as f:
            drug_data = json.load(f)

        for drug_dict in drug_data:
            drug = DrugNode(
                name=drug_dict["name"],
                atc_code=drug_dict["atc_code"],
                dosage_spec=drug_dict.get("dosage_spec"),
                contraindications=drug_dict.get("contraindications", []),
                category=drug_dict.get("category", "西药"),
            )
            self.add_drug(drug)

    def load_interactions(self, file_path: str) -> None:
        """从 JSON 文件加载药物相互作用数据

        Args:
            file_path: JSON 文件路径
        """
        with open(file_path, "r", encoding="utf-8") as f:
            interaction_data = json.load(f)

        for item in interaction_data:
            relation = DrugRelation(
                source=item["source"],
                target=item["target"],
                relation_type=RELATION_TYPE_INTERACTION,
                description=item.get("description", ""),
                severity=item.get("severity"),
            )
            self.add_relation(relation)

    def load_alternatives(self, file_path: str) -> None:
        """从 JSON 文件加载同类替代数据

        Args:
            file_path: JSON 文件路径
        """
        with open(file_path, "r", encoding="utf-8") as f:
            alternatives_data = json.load(f)

        for item in alternatives_data:
            relation = DrugRelation(
                source=item["source"],
                target=item["target"],
                relation_type=RELATION_TYPE_SUBSTITUTE,
                description=item.get("description", ""),
            )
            try:
                self.add_relation(relation)
            except ValueError:
                # 如果药品不存在，先创建节点
                if item["source"] not in self._drugs:
                    self.add_drug(DrugNode(name=item["source"], atc_code=""))
                if item["target"] not in self._drugs:
                    self.add_drug(DrugNode(name=item["target"], atc_code=""))
                self.add_relation(relation)

    def get_drug_count(self) -> int:
        """获取图谱中的药品数量"""
        return len(self._drugs)

    def get_relation_count(self) -> int:
        """获取图谱中的关系数量"""
        return len(self._relations)

    def __repr__(self):
        return f"DrugKnowledgeGraph(drugs={len(self._drugs)}, relations={len(self._relations)})"
