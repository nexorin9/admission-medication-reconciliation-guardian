"""
OpenAI GPT Provider 实现
"""

import logging
import os
from typing import Optional

from openai import OpenAI

from .base import LLMProvider

logger = logging.getLogger(__name__)


class OpenAIProvider(LLMProvider):
    """OpenAI GPT 接口实现"""

    DEFAULT_MODEL = "gpt-4o"
    _client: OpenAI | None

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        初始化 OpenAI Provider

        Args:
            api_key: OpenAI API 密钥（如果为 None，从环境变量 OPENAI_API_KEY 读取）
            model: 模型名称，默认为 gpt-4o
        """
        if api_key is None:
            api_key = os.environ.get("OPENAI_API_KEY", "")
        super().__init__(api_key, model or self.DEFAULT_MODEL)
        self._client = None
        logger.info(f"OpenAI Provider 初始化，模型: {self.model}")

    def _get_client(self) -> OpenAI:
        """获取或创建 OpenAI 客户端"""
        if self._client is None:
            self._client = OpenAI(api_key=self.api_key)
        return self._client  # type: ignore[return-value]

    def generate(self, prompt: str, **kwargs) -> str:
        """
        使用 OpenAI GPT 生成文本

        Args:
            prompt: 输入提示词
            **kwargs: 支持 temperature, max_tokens, top_p 等参数

        Returns:
            生成的文本内容
        """
        temperature = kwargs.get("temperature", 0.7)
        max_tokens = kwargs.get("max_tokens", 2048)
        top_p = kwargs.get("top_p", 1.0)

        logger.debug(f"OpenAI API 调用，temperature={temperature}, max_tokens={max_tokens}")
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model,  # type: ignore[arg-type]
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
        )
        content = response.choices[0].message.content or ""
        logger.info(f"OpenAI API 调用成功，响应长度: {len(content)} 字符")
        return content

    def get_provider_name(self) -> str:
        """获取提供者名称"""
        return "openai"
