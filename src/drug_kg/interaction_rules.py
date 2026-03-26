"""
药物相互作用规则库
定义常用药物相互作用检测规则
"""

from dataclasses import dataclass
from typing import Optional

from .drug_graph import DrugRelation, RELATION_TYPE_INTERACTION


@dataclass
class InteractionRule:
    """药物相互作用规则

    Attributes:
        drug_a: 药品A名称（支持通配符 *）
        drug_b: 药品B名称（支持通配符 *）
        severity: 严重程度：严重/中等/轻微
        description: 相互作用描述
        mechanism: 机制说明
        clinical_advice: 临床处理建议
    """
    drug_a: str
    drug_b: str
    severity: str  # 严重/中等/轻微
    description: str
    mechanism: str = ""
    clinical_advice: str = ""


# 常用药物相互作用规则库
# 注意：实际应用中应从数据库或外部知识库加载
drug_interaction_rules: list[InteractionRule] = [
    # 抗凝药相关
    InteractionRule(
        drug_a="华法林",
        drug_b="阿司匹林",
        severity="严重",
        description="华法林与阿司匹林联用增加出血风险",
        mechanism="阿司匹林抑制血小板聚集，华法林抑制凝血因子，两药联用协同抗凝",
        clinical_advice="尽量避免联用，如必须使用应密切监测INR和出血迹象",
    ),
    InteractionRule(
        drug_a="华法林",
        drug_b="布洛芬",
        severity="严重",
        description="华法林与布洛芬联用增加出血风险",
        mechanism="布洛芬抑制血小板聚集并可能增强华法林抗凝作用",
        clinical_advice="建议换用对乙酰氨基酚或使用胃黏膜保护剂",
    ),
    InteractionRule(
        drug_a="氯吡格雷",
        drug_b="奥美拉唑",
        severity="中等",
        description="氯吡格雷与奥美拉唑存在相互作用",
        mechanism="奥美拉唑抑制CYP2C19酶，影响氯吡格雷活化",
        clinical_advice="建议使用泮托拉唑或雷贝拉唑替代",
    ),

    # ACE抑制剂+保钾利尿剂相关
    InteractionRule(
        drug_a="培哚普利",
        drug_b="螺内酯",
        severity="严重",
        description="ACE抑制剂与保钾利尿剂联用可能引起高钾血症",
        mechanism="两药均可升高血钾，联用时高钾风险增加",
        clinical_advice="监测血钾水平，如需联用应减量并密切随访",
    ),
    InteractionRule(
        drug_a="贝那普利",
        drug_b="氨苯蝶啶",
        severity="严重",
        description="ACE抑制剂与保钾利尿剂联用可能引起高钾血症",
        mechanism="两药均可升高血钾，联用时高钾风险增加",
        clinical_advice="监测血钾水平，必要时停用保钾利尿剂",
    ),

    # 他汀类药物相关
    InteractionRule(
        drug_a="辛伐他汀",
        drug_b="氨氯地平",
        severity="中等",
        description="辛伐他汀与氨氯地平联用应限制剂量",
        mechanism="氨氯地平抑制CYP3A4酶，增加辛伐他汀血药浓度",
        clinical_advice="辛伐他汀日剂量不应超过20mg",
    ),
    InteractionRule(
        drug_a="阿托伐他汀",
        drug_b="地尔硫卓",
        severity="中等",
        description="阿托伐他汀与地尔硫卓联用应谨慎",
        mechanism="地尔硫卓抑制CYP3A4酶，增加阿托伐他汀暴露",
        clinical_advice="监测不良反应，考虑减量",
    ),

    # 降糖药相关
    InteractionRule(
        drug_a="二甲双胍",
        drug_b="碘对比剂",
        severity="严重",
        description="使用碘对比剂前后应停用二甲双胍",
        mechanism="碘对比剂可能导致急性肾损伤，二甲双胍蓄积增加乳酸酸中毒风险",
        clinical_advice="使用对比剂前48小时停用对比剂后48小时评估肾功能再恢复用药",
    ),
    InteractionRule(
        drug_a="格列美脲",
        drug_b="氟康唑",
        severity="中等",
        description="格列美脲与氟康唑联用可能引起低血糖",
        mechanism="氟康唑抑制CYP2C9酶，延缓格列美脲代谢",
        clinical_advice="密切监测血糖，必要时调整格列美脲剂量",
    ),

    # β受体阻滞剂相关
    InteractionRule(
        drug_a="美托洛尔",
        drug_b="维拉帕米",
        severity="严重",
        description="β受体阻滞剂与维拉帕米联用可能引起严重心动过缓",
        mechanism="两药均有负性肌力和负性频率作用",
        clinical_advice="尽量避免联用，如必须使用应密切心电监护",
    ),

    # NSAIDs相关
    InteractionRule(
        drug_a="培哚普利",
        drug_b="布洛芬",
        severity="中等",
        description="ACE抑制剂与NSAIDs联用可能降低降压效果并增加肾损伤风险",
        mechanism="NSAIDs抑制前列腺素合成，减少肾血流",
        clinical_advice="短期使用可获益，长期联用应谨慎，监测血压和肾功能",
    ),

    # 抗感染药相关
    InteractionRule(
        drug_a="阿托伐他汀",
        drug_b="克拉霉素",
        severity="严重",
        description="阿托伐他汀与克拉霉素联用增加肌病风险",
        mechanism="克拉霉素是CYP3A4强抑制剂，显著升高他汀类药物血药浓度",
        clinical_advice="避免联用，可使用阿奇霉素替代",
    ),
    InteractionRule(
        drug_a="辛伐他汀",
        drug_b="伊曲康唑",
        severity="严重",
        description="辛伐他汀与伊曲康唑联用禁忌",
        mechanism="伊曲康唑是CYP3A4强抑制剂，严重升高辛伐他汀血药浓度",
        clinical_advice="禁止联用，抗真菌治疗期间暂停他汀类药物",
    ),

    # 抗血小板药相关
    InteractionRule(
        drug_a="阿司匹林",
        drug_b="布洛芬",
        severity="中等",
        description="布洛芬可能拮抗阿司匹林的心血管保护作用",
        mechanism="布洛芬阻塞阿司匹林结合位点，减少其抗血小板作用",
        clinical_advice="两药应间隔2-4小时服用",
    ),

    # 糖皮质激素相关
    InteractionRule(
        drug_a="地塞米松",
        drug_b="华法林",
        severity="中等",
        description="糖皮质激素可能增强华法林抗凝作用",
        mechanism="糖皮质激素增强华法林敏感性，增加出血风险",
        clinical_advice="密切监测INR，及时调整华法林剂量",
    ),

    # 甲状腺药相关
    InteractionRule(
        drug_a="左甲状腺素",
        drug_b="碳酸钙",
        severity="中等",
        description="碳酸钙影响左甲状腺素吸收",
        mechanism="钙剂与甲状腺素形成难溶性复合物，减少吸收",
        clinical_advice="两药应间隔4小时服用",
    ),

    # 抗癫痫药相关
    InteractionRule(
        drug_a="苯妥英钠",
        drug_b="华法林",
        severity="中等",
        description="苯妥英钠可能改变华法林抗凝效果",
        mechanism="苯妥英钠是CYP2C9酶诱导剂，加速华法林代谢",
        clinical_advice="密切监测INR，苯妥英钠使用时及停用后需调整华法林剂量",
    ),

    # 质子泵抑制剂相关
    InteractionRule(
        drug_a="氯吡格雷",
        drug_b="埃索美拉唑",
        severity="中等",
        description="埃索美拉唑可能降低氯吡格雷抗血小板效果",
        mechanism="埃索美拉唑抑制CYP2C19酶，影响氯吡格雷活化",
        clinical_advice="建议使用泮托拉唑或雷贝拉唑替代",
    ),

    # 利尿剂相关
    InteractionRule(
        drug_a="呋塞米",
        drug_b="庆大霉素",
        severity="严重",
        description="袢利尿剂与氨基糖苷类抗生素联用增加耳肾毒性",
        mechanism="两药均有耳毒性和肾毒性，联用时毒性叠加",
        clinical_advice="尽量避免联用，如必须使用应监测血药浓度和肾功能",
    ),
]


def query_interactions(drug_list: list[str]) -> list[DrugRelation]:
    """查询给定的药品列表中存在的药物相互作用

    Args:
        drug_list: 药品名称列表

    Returns:
        DrugRelation 列表，表示存在的相互作用
    """
    interactions: list[DrugRelation] = []

    for rule in drug_interaction_rules:
        # 检查规则中的药品是否都在给定的药品列表中
        drug_a_lower = rule.drug_a.lower()
        drug_b_lower = rule.drug_b.lower()

        # 精确匹配或模糊匹配（药品名称包含）
        match_a = any(drug_a_lower in d.lower() or d.lower() in drug_a_lower
                      for d in drug_list)
        match_b = any(drug_b_lower in d.lower() or d.lower() in drug_b_lower
                      for d in drug_list)

        if match_a and match_b:
            # 找到匹配的药品名称
            matched_drug_a = next(d for d in drug_list
                                  if drug_a_lower in d.lower() or d.lower() in drug_a_lower)
            matched_drug_b = next(d for d in drug_list
                                  if drug_b_lower in d.lower() or d.lower() in drug_b_lower)

            interaction = DrugRelation(
                source=matched_drug_a,
                target=matched_drug_b,
                relation_type=RELATION_TYPE_INTERACTION,
                description=rule.description,
                severity=rule.severity,
            )
            interactions.append(interaction)

    return interactions


def get_interaction_rule(drug_a: str, drug_b: str) -> Optional[InteractionRule]:
    """查询两个药品之间的相互作用规则

    Args:
        drug_a: 药品A名称
        drug_b: 药品B名称

    Returns:
        InteractionRule 如果存在相互作用，否则返回 None
    """
    drug_a_lower = drug_a.lower()
    drug_b_lower = drug_b.lower()

    for rule in drug_interaction_rules:
        rule_a_lower = rule.drug_a.lower()
        rule_b_lower = rule.drug_b.lower()

        if ((drug_a_lower in rule_a_lower or rule_a_lower in drug_a_lower) and
                (drug_b_lower in rule_b_lower or rule_b_lower in drug_b_lower)):
            return rule
        if ((drug_a_lower in rule_b_lower or rule_b_lower in drug_a_lower) and
                (drug_b_lower in rule_a_lower or rule_a_lower in drug_b_lower)):
            return rule

    return None
