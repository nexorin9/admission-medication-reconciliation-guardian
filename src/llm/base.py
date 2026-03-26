"""
LLM Provider 抽象基类
定义所有 LLM 提供者的统一接口
"""

from abc import ABC, abstractmethod
from typing import Optional


class LLMProvider(ABC):
    """LLM Provider 抽象基类"""

    def __init__(self, api_key: str, model: Optional[str] = None):
        """
        初始化 LLM Provider

        Args:
            api_key: API 密钥
            model: 模型名称（可选，提供者有默认值）
        """
        self.api_key = api_key
        self.model = model

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """
        生成文本

        Args:
            prompt: 输入提示词
            **kwargs: 其他参数（如 temperature, max_tokens 等）

        Returns:
            生成的文本内容
        """
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        """
        获取提供者名称

        Returns:
            提供者名称字符串
        """
        pass
