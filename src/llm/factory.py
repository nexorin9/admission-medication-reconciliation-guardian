"""
LLM Provider 工厂函数
根据配置创建对应的 LLM Provider 实例
"""

import logging
import os
from typing import Optional

from .base import LLMProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .dashscope_provider import DashScopeProvider

logger = logging.getLogger(__name__)


def create_llm_provider(
    provider_name: str, api_key: Optional[str] = None, model: Optional[str] = None
) -> LLMProvider:
    """
    工厂函数：根据配置创建 LLM Provider

    Args:
        provider_name: 提供者名称，支持: openai, anthropic, dashscope
        api_key: API 密钥（可选，如果不提供则从环境变量读取）
        model: 模型名称（可选，不同提供者有不同的默认值）

    Returns:
        LLMProvider 实例

    Raises:
        ValueError: 当 provider_name 不支持时抛出
    """
    provider_name = provider_name.lower().strip()

    if provider_name == "openai":
        logger.info(f"创建 OpenAI Provider，模型: {model or 'default'}")
        return OpenAIProvider(api_key=api_key, model=model)
    elif provider_name == "anthropic":
        logger.info(f"创建 Anthropic Provider，模型: {model or 'default'}")
        return AnthropicProvider(api_key=api_key, model=model)
    elif provider_name == "dashscope":
        logger.info(f"创建 DashScope Provider，模型: {model or 'default'}")
        return DashScopeProvider(api_key=api_key, model=model)
    else:
        logger.error(f"不支持的 LLM 提供者: {provider_name}")
        raise ValueError(
            f"不支持的 LLM 提供者: {provider_name}。"
            f"支持的提供者: openai, anthropic, dashscope"
        )


def create_llm_provider_from_env(provider_name: Optional[str] = None) -> LLMProvider:
    """
    从环境变量创建 LLM Provider

    Args:
        provider_name: 提供者名称（如果为 None，从环境变量 LLM_PROVIDER 读取）

    Returns:
        LLMProvider 实例
    """
    if provider_name is None:
        provider_name = os.environ.get("LLM_PROVIDER", "dashscope")

    api_key: Optional[str] = None
    model: Optional[str] = None

    if provider_name == "openai":
        api_key = os.environ.get("OPENAI_API_KEY")
        model = os.environ.get("OPENAI_MODEL")
    elif provider_name == "anthropic":
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        model = os.environ.get("ANTHROPIC_MODEL")
    elif provider_name == "dashscope":
        api_key = os.environ.get("DASHSCOPE_API_KEY")
        model = os.environ.get("DASHSCOPE_MODEL")

    return create_llm_provider(provider_name, api_key=api_key, model=model)
