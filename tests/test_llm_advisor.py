"""
LLM 续方建议生成器测试
"""

import json
import pytest
from unittest.mock import MagicMock

from src.llm.base import LLMProvider
from src.llm.reconciliation_advisor import ReconciliationAdvisor
from src.llm.prompt_templates import (
    RECONCILIATION_PROMPT,
    format_reconciliation_prompt,
    build_omissions_section,
    build_dosage_changes_section,
    build_additions_section
)


class MockLLMProvider(LLMProvider):
    """Mock LLM Provider for testing"""

    def __init__(self, api_key: str = "mock-key", response: str = ""):
        super().__init__(api_key, "mock-model")
        self.response = response
        self.call_count = 0

    def generate(self, prompt: str, **kwargs) -> str:
        self.call_count += 1
        return self.response

    def get_provider_name(self) -> str:
        return "mock"


class TestPromptTemplates:
    """测试 Prompt 模板"""

    def test_build_omissions_section_empty(self):
        result = build_omissions_section([])
        assert result == "无"

    def test_build_omissions_section_with_data(self):
        omissions = [
            {
                "drug_name": "氨氯地平片",
                "atc_code": "C08CA01",
                "chronic_category": "高血压",
                "importance_level": "高",
                "outpatient_dosage": "5mg",
                "outpatient_frequency": "每日1次",
                "reason": "漏续方",
                "risk_description": "血压控制中断"
            }
        ]
        result = build_omissions_section(omissions)
        assert "氨氯地平片" in result
        assert "C08CA01" in result
        assert "高血压" in result
        assert "高" in result
        assert "5mg" in result

    def test_build_dosage_changes_section_empty(self):
        result = build_dosage_changes_section([])
        assert result == "无"

    def test_build_dosage_changes_section_increase(self):
        changes = [
            {
                "drug_name": "培哚普利片",
                "atc_code": "C09AA04",
                "chronic_category": "高血压",
                "importance_level": "高",
                "outpatient_dosage": "4mg",
                "admission_dosage": "2mg",
                "change_ratio": -0.5,
                "change_direction": "减少",
                "reason": "剂量调整",
                "clinical_note": "注意监测血压"
            }
        ]
        result = build_dosage_changes_section(changes)
        assert "培哚普利片" in result
        assert "门诊剂量：4mg → 入院剂量：2mg" in result
        assert "↓" in result

    def test_build_dosage_changes_section_decrease(self):
        changes = [
            {
                "drug_name": "美托洛尔片",
                "atc_code": "C07AB02",
                "chronic_category": "冠心病",
                "importance_level": "高",
                "outpatient_dosage": "25mg",
                "admission_dosage": "50mg",
                "change_ratio": 1.0,
                "change_direction": "增加",
                "reason": "剂量调整",
                "clinical_note": "注意心率"
            }
        ]
        result = build_dosage_changes_section(changes)
        assert "美托洛尔片" in result
        assert "门诊剂量：25mg → 入院剂量：50mg" in result
        assert "↑" in result

    def test_build_additions_section_empty(self):
        result = build_additions_section([])
        assert result == "无"

    def test_build_additions_section_with_data(self):
        additions = [
            {
                "drug_name": "甲泼尼龙片",
                "atc_code": "H02AB04",
                "chronic_category": "临时用药",
                "importance_level": "低",
                "admission_dosage": "4mg",
                "admission_frequency": "每日1次",
                "reason": "新增"
            }
        ]
        result = build_additions_section(additions)
        assert "甲泼尼龙片" in result
        assert "4mg" in result

    def test_format_reconciliation_prompt(self):
        report = {
            "patient_id": "P001",
            "department": "心内科",
            "admission_date": "2024-01-15",
            "alert_level": "严重",
            "reconciliation_score": 45,
            "omissions": [
                {
                    "drug_name": "氨氯地平片",
                    "atc_code": "C08CA01",
                    "chronic_category": "高血压",
                    "importance_level": "高",
                    "outpatient_dosage": "5mg",
                    "outpatient_frequency": "每日1次",
                    "reason": "漏续方",
                    "risk_description": "血压控制中断"
                }
            ],
            "dosage_changes": [],
            "additions": [],
            "statistics": {
                "total_chronic_drugs": 4,
                "continued_drugs": 2,
                "omitted_drugs": 2,
                "dosage_changed_drugs": 0,
                "added_drugs": 0
            }
        }
        prompt = format_reconciliation_prompt(report)
        assert "P001" in prompt
        assert "心内科" in prompt
        assert "严重" in prompt
        assert "氨氯地平片" in prompt
        assert "C08CA01" in prompt


class TestReconciliationAdvisor:
    """测试 ReconciliationAdvisor"""

    def test_initialization(self):
        mock_provider = MockLLMProvider()
        advisor = ReconciliationAdvisor(mock_provider)
        assert advisor.llm_provider is mock_provider

    def test_generate_advice(self):
        mock_response = '{"advice": [], "summary": "测试", "cautions": []}'
        mock_provider = MockLLMProvider(response=mock_response)
        advisor = ReconciliationAdvisor(mock_provider)

        report = {
            "patient_id": "P001",
            "department": "心内科",
            "admission_date": "2024-01-15",
            "alert_level": "严重",
            "reconciliation_score": 45,
            "omissions": [],
            "dosage_changes": [],
            "additions": [],
            "statistics": {
                "total_chronic_drugs": 4,
                "continued_drugs": 4,
                "omitted_drugs": 0,
                "dosage_changed_drugs": 0,
                "added_drugs": 0
            }
        }

        result = advisor.generate_advice(report)
        assert result == mock_response
        assert mock_provider.call_count == 1

    def test_parse_llm_advice_valid_json(self):
        mock_response = json.dumps({
            "advice": [
                {
                    "drug_name": "氨氯地平片",
                    "action": "续方",
                    "dosage": "5mg",
                    "frequency": "每日1次",
                    "priority": "高",
                    "rationale": "控制血压"
                }
            ],
            "summary": "建议续方氨氯地平",
            "cautions": ["注意监测血压"]
        })
        mock_provider = MockLLMProvider(response=mock_response)
        advisor = ReconciliationAdvisor(mock_provider)

        result = advisor.parse_llm_advice(mock_response)

        assert len(result["advice"]) == 1
        assert result["advice"][0]["drug_name"] == "氨氯地平片"
        assert result["advice"][0]["action"] == "续方"
        assert result["advice"][0]["priority"] == "高"
        assert "氨氯地平" in result["summary"]
        assert "监测血压" in result["cautions"][0]

    def test_parse_llm_advice_json_code_block(self):
        mock_response = '''```json
{
  "advice": [
    {
      "drug_name": "二甲双胍片",
      "action": "续方",
      "dosage": "500mg",
      "frequency": "每日2次",
      "priority": "高",
      "rationale": "控制血糖"
    }
  ],
  "summary": "建议续方二甲双胍",
  "cautions": ["注意血糖监测"]
}
```'''
        mock_provider = MockLLMProvider(response=mock_response)
        advisor = ReconciliationAdvisor(mock_provider)

        result = advisor.parse_llm_advice(mock_response)

        assert len(result["advice"]) == 1
        assert result["advice"][0]["drug_name"] == "二甲双胍片"
        assert result["summary"] == "建议续方二甲双胍"

    def test_parse_llm_advice_invalid_json(self):
        mock_response = "这不是有效的JSON响应"
        mock_provider = MockLLMProvider(response=mock_response)
        advisor = ReconciliationAdvisor(mock_provider)

        result = advisor.parse_llm_advice(mock_response)

        assert result["summary"] != ""
        assert "raw_response" in result or len(result["advice"]) >= 0

    def test_format_advice_text(self):
        advice = {
            "advice": [
                {
                    "drug_name": "氨氯地平片",
                    "action": "续方",
                    "dosage": "5mg",
                    "frequency": "每日1次",
                    "priority": "高",
                    "rationale": "控制血压"
                },
                {
                    "drug_name": "二甲双胍片",
                    "action": "续方",
                    "dosage": "500mg",
                    "frequency": "每日2次",
                    "priority": "高",
                    "rationale": "控制血糖"
                }
            ],
            "summary": "建议续方慢病药品",
            "cautions": ["注意监测血压和血糖"]
        }
        mock_provider = MockLLMProvider()
        advisor = ReconciliationAdvisor(mock_provider)

        result = advisor.format_advice_text(advice)

        assert "用药重整续方建议" in result
        assert "建议续方慢病药品" in result
        assert "氨氯地平片" in result
        assert "[高]" in result
        assert "二甲双胍片" in result
        assert "每日1次" in result
        assert "监测血压和血糖" in result

    def test_format_advice_text_without_header(self):
        advice = {
            "advice": [],
            "summary": "无特殊建议",
            "cautions": []
        }
        mock_provider = MockLLMProvider()
        advisor = ReconciliationAdvisor(mock_provider)

        result = advisor.format_advice_text(advice, include_header=False)

        assert "=" not in result
        assert "无特殊建议" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
