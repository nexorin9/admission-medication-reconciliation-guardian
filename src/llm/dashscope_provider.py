"""
阿里云 DashScope (通义千问) Provider 实现
"""

import logging
import os
from typing import Optional

import dashscope
from dashscope import Generation

from .base import LLMProvider

logger = logging.getLogger(__name__)


class DashScopeProvider(LLMProvider):
    """阿里云通义千问接口实现"""

    DEFAULT_MODEL = "qwen-max"

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        初始化 DashScope Provider

        Args:
            api_key: DashScope API 密钥（如果为 None，从环境变量 DASHSCOPE_API_KEY 读取）
            model: 模型名称，默认为 qwen-max
        """
        if api_key is None:
            api_key = os.environ.get("DASHSCOPE_API_KEY", "")
        super().__init__(api_key, model or self.DEFAULT_MODEL)
        dashscope.api_key = api_key
        logger.info(f"DashScope Provider 初始化，模型: {self.model}")

    def generate(self, prompt: str, **kwargs) -> str:
        """
        使用阿里云通义千问生成文本

        Args:
            prompt: 输入提示词
            **kwargs: 支持 temperature, top_p, max_tokens 等参数

        Returns:
            生成的文本内容
        """
        temperature = kwargs.get("temperature", 0.7)
        top_p = kwargs.get("top_p", 0.8)
        max_tokens = kwargs.get("max_tokens", 2048)

        logger.debug(f"DashScope API 调用，temperature={temperature}, max_tokens={max_tokens}")
        response = Generation.call(
            model=self.model,
            prompt=prompt,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
        )
        if response.status_code != 200:
            logger.error(f"DashScope API 调用失败: {response.code} - {response.message}")
            raise ValueError(
                f"DashScope API 调用失败: {response.code} - {response.message}"
            )
        logger.info(f"DashScope API 调用成功，响应长度: {len(response.output.text or '')} 字符")
        return response.output.text or ""

    def get_provider_name(self) -> str:
        """获取提供者名称"""
        return "dashscope"
