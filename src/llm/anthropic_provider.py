"""
Anthropic Claude Provider 实现
"""

import logging
import os
from typing import Optional

from anthropic import Anthropic

from .base import LLMProvider

logger = logging.getLogger(__name__)


class AnthropicProvider(LLMProvider):
    """Anthropic Claude 接口实现"""

    DEFAULT_MODEL = "claude-3-5-sonnet-20241022"
    _client: Anthropic | None

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        初始化 Anthropic Provider

        Args:
            api_key: Anthropic API 密钥（如果为 None，从环境变量 ANTHROPIC_API_KEY 读取）
            model: 模型名称，默认为 claude-3-5-sonnet
        """
        if api_key is None:
            api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        super().__init__(api_key, model or self.DEFAULT_MODEL)
        self._client = None
        logger.info(f"Anthropic Provider 初始化，模型: {self.model}")

    def _get_client(self) -> Anthropic:
        """获取或创建 Anthropic 客户端"""
        if self._client is None:
            self._client = Anthropic(api_key=self.api_key)
        return self._client  # type: ignore[return-value]

    def generate(self, prompt: str, **kwargs) -> str:
        """
        使用 Anthropic Claude 生成文本

        Args:
            prompt: 输入提示词
            **kwargs: 支持 temperature, max_tokens, top_p 等参数

        Returns:
            生成的文本内容
        """
        temperature = kwargs.get("temperature", 0.7)
        max_tokens = kwargs.get("max_tokens", 2048)

        logger.debug(f"Anthropic API 调用，temperature={temperature}, max_tokens={max_tokens}")
        client = self._get_client()
        response = client.messages.create(
            model=self.model,  # type: ignore[arg-type]
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.content[0].text  # type: ignore[union-attr]
        logger.info(f"Anthropic API 调用成功，响应长度: {len(content)} 字符")
        return content

    def get_provider_name(self) -> str:
        """获取提供者名称"""
        return "anthropic"
