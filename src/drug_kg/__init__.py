"""
药品知识图谱模块

导出核心类和函数供其他模块使用
"""

from .drug_graph import DrugNode, DrugRelation, RELATION_TYPE_INTERACTION, RELATION_TYPE_SUBSTITUTE, RELATION_TYPE_DOSE_EQUIVALENCE
from .atc_classifier import ATCCode, load_atc_tree, get_atc_by_prefix, get_atc_chain, CHRONIC_DISEASE_ATC_PREFIXES
from .interaction_rules import InteractionRule, drug_interaction_rules, query_interactions, get_interaction_rule
from .graph_builder import DrugKnowledgeGraph

__all__ = [
    "DrugNode",
    "DrugRelation",
    "RELATION_TYPE_INTERACTION",
    "RELATION_TYPE_SUBSTITUTE",
    "RELATION_TYPE_DOSE_EQUIVALENCE",
    "ATCCode",
    "load_atc_tree",
    "get_atc_by_prefix",
    "get_atc_chain",
    "CHRONIC_DISEASE_ATC_PREFIXES",
    "InteractionRule",
    "drug_interaction_rules",
    "query_interactions",
    "get_interaction_rule",
    "DrugKnowledgeGraph",
]
