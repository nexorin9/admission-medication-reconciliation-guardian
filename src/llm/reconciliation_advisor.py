"""
LLM 续方建议生成器
基于用药重整分析结果，调用 LLM 生成结构化续方建议
"""

import json
import logging

from .base import LLMProvider
from .prompt_templates import format_reconciliation_prompt

logger = logging.getLogger(__name__)

# Type alias for LLM advice result
AdviceResult = dict[str, list[dict[str, str]] | str | list[str]]


class ReconciliationAdvisor:
    """续方建议生成器"""

    def __init__(self, llm_provider: LLMProvider):
        """
        初始化续方建议生成器

        Args:
            llm_provider: LLM 提供者实例
        """
        self.llm_provider = llm_provider

    def generate_advice(self, report: dict, temperature: float = 0.3, max_tokens: int = 2048) -> str:
        """
        调用 LLM 生成续方建议

        Args:
            report: MedicationReconciliationReport.to_dict() 序列化的字典
            temperature: 生成温度（0-1，越低越确定）
            max_tokens: 最大 token 数

        Returns:
            LLM 原始响应文本
        """
        prompt = format_reconciliation_prompt(report)
        logger.info(f"生成续方建议，患者ID: {report.get('patient_id', '未知')}")

        raw_response = self.llm_provider.generate(
            prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )

        logger.info(f"LLM 响应长度: {len(raw_response)} 字符")
        return raw_response

    def parse_llm_advice(self, raw_response: str) -> dict:
        """
        解析 LLM 输出为结构化建议

        Args:
            raw_response: LLM 原始响应文本

        Returns:
            解析后的结构化建议字典
        """
        try:
            # 尝试提取 JSON 块
            json_str = self._extract_json(raw_response)
            parsed = json.loads(json_str)
            return self._validate_parsed_advice(parsed)
        except json.JSONDecodeError as e:
            logger.warning(f"JSON 解析失败，尝试文本解析: {e}")
            return self._parse_text_advice(raw_response)
        except Exception as e:
            logger.error(f"解析 LLM 响应失败: {e}")
            return {
                "advice": [],
                "summary": "解析失败，请人工评估",
                "cautions": ["LLM 响应解析异常，建议人工审核"],
                "raw_response": raw_response[:500]
            }

    def _extract_json(self, text: str) -> str:
        """从文本中提取 JSON 内容"""
        text = text.strip()

        # 尝试提取 ```json ... ``` 代码块
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            if end > start:
                return text[start:end].strip()

        # 尝试提取 ``` ... ``` 代码块
        if "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            if end > start:
                return text[start:end].strip()

        # 尝试找 { ... } JSON 对象
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start:end + 1]

        # 直接返回原文
        return text

    def _validate_parsed_advice(self, parsed: dict) -> AdviceResult:
        """验证解析结果的结构完整性"""
        advice_list: list[dict[str, str]] = []
        summary_str = ""
        cautions_list: list[str] = []

        # 提取 advice 列表
        if "advice" in parsed and isinstance(parsed["advice"], list):
            for item in parsed["advice"]:
                if isinstance(item, dict) and "drug_name" in item:
                    advice_list.append({
                        "drug_name": item.get("drug_name", ""),
                        "action": item.get("action", "评估"),
                        "dosage": item.get("dosage", ""),
                        "frequency": item.get("frequency", ""),
                        "priority": item.get("priority", "中"),
                        "rationale": item.get("rationale", "")
                    })

        # 提取 summary
        if "summary" in parsed:
            summary_str = str(parsed["summary"])

        # 提取 cautions
        if "cautions" in parsed and isinstance(parsed["cautions"], list):
            cautions_list = [str(c) for c in parsed["cautions"]]

        return {
            "advice": advice_list,
            "summary": summary_str,
            "cautions": cautions_list
        }

    def _parse_text_advice(self, raw_response: str) -> AdviceResult:
        """当 JSON 解析失败时，尝试文本解析"""
        advice_list: list[dict[str, str]] = []
        summary_str = raw_response[:100] + "..." if len(raw_response) > 100 else raw_response
        cautions_list = ["建议通过 JSON 格式返回，请人工审核内容"]

        # 简单尝试提取 "药品名称" 等关键词行
        lines = raw_response.split("\n")
        current_item: dict[str, str] = {}

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 检测优先级
            if "优先级" in line or "priority" in line.lower():
                for p in ["高", "中", "低"]:
                    if p in line:
                        if current_item:
                            current_item["priority"] = p
                        break

            # 检测药品名称（通常以数字或 bullet 开头）
            if line and line[0].isdigit() and "。" in line:
                if current_item and "drug_name" in current_item:
                    advice_list.append(current_item)
                current_item = {"drug_name": line, "action": "评估", "dosage": "", "frequency": "", "priority": "中", "rationale": ""}

        if current_item and "drug_name" in current_item:
            advice_list.append(current_item)

        return {
            "advice": advice_list,
            "summary": summary_str,
            "cautions": cautions_list
        }

    def format_advice_text(self, advice_list: dict, include_header: bool = True) -> str:
        """
        将结构化建议格式化为可读文本

        Args:
            advice_list: parse_llm_advice() 返回的结构化建议
            include_header: 是否包含报告头部

        Returns:
            格式化的可读文本
        """
        lines = []

        if include_header:
            lines.append("=" * 60)
            lines.append("用药重整续方建议")
            lines.append("=" * 60)

        # 总体建议
        if advice_list.get("summary"):
            lines.append(f"\n【总体建议】{advice_list['summary']}")

        # 详细建议
        advice_items = advice_list.get("advice", [])
        if advice_items:
            lines.append("\n【续方建议详情】")
            for i, item in enumerate(advice_items, 1):
                priority_tag = f"[{item.get('priority', '中')}]"
                lines.append(f"\n{i}. {item.get('drug_name', '')} {priority_tag}")
                lines.append(f"   操作：{item.get('action', '评估')}")
                if item.get("dosage"):
                    lines.append(f"   剂量：{item['dosage']}")
                if item.get("frequency"):
                    lines.append(f"   频次：{item['frequency']}")
                if item.get("rationale"):
                    lines.append(f"   理由：{item['rationale']}")

        # 注意事项
        cautions = advice_list.get("cautions", [])
        if cautions:
            lines.append("\n【注意事项】")
            for caution in cautions:
                lines.append(f"  - {caution}")

        return "\n".join(lines)
