"""
LLM 模块 - 提供多后端 LLM 接口封装

支持 OpenAI GPT、Anthropic Claude、阿里云通义千问
"""

from .base import LLMProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .dashscope_provider import DashScopeProvider
from .factory import create_llm_provider, create_llm_provider_from_env
from .reconciliation_advisor import ReconciliationAdvisor
from .prompt_templates import format_reconciliation_prompt

__all__ = [
    "LLMProvider",
    "OpenAIProvider",
    "AnthropicProvider",
    "DashScopeProvider",
    "create_llm_provider",
    "create_llm_provider_from_env",
    "ReconciliationAdvisor",
    "format_reconciliation_prompt",
]
