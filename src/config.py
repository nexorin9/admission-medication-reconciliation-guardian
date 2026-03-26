"""
配置管理模块
支持 YAML 配置文件加载和访问
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigManager:
    """
    配置管理器，加载并管理 YAML 配置文件
    """

    _instance: Optional["ConfigManager"] = None
    _config: Dict[str, Any] = {}
    _initialized: bool = False

    def __new__(cls, config_path: Optional[str] = None) -> "ConfigManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, config_path: Optional[str] = None):
        if self._initialized and config_path is None:
            return
        self._initialized = True
        if config_path is not None:
            self._config = self._load_config(config_path)
        else:
            self._config = self._load_default_config()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        从指定路径加载 YAML 配置文件

        Args:
            config_path: 配置文件路径

        Returns:
            配置字典
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")

        with open(path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        if config is None:
            config = {}

        # 支持环境变量覆盖
        config = self._apply_env_overrides(config)
        return config

    def _load_default_config(self) -> Dict[str, Any]:
        """
        加载默认配置文件（项目根目录的 config.yaml）
        """
        # 尝试从当前工作目录加载
        cwd_config = Path.cwd() / "config.yaml"
        if cwd_config.exists():
            return self._load_config(str(cwd_config))

        # 尝试从项目子目录加载
        project_root = Path(__file__).parent.parent / "config.yaml"
        if project_root.exists():
            return self._load_config(str(project_root))

        # 返回空配置
        return {}

    def _apply_env_overrides(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        应用环境变量覆盖配置项

        支持的环境变量：
        - LLM_PROVIDER: LLM 提供商
        - LLM_MODEL: LLM 模型
        - LOG_LEVEL: 日志级别
        - DRUG_KG_DATA_DIR: 药品知识图谱数据目录
        """
        # LLM 提供商
        if "LLM_PROVIDER" in os.environ:
            provider = os.environ["LLM_PROVIDER"].lower()
            if "llm" not in config:
                config["llm"] = {}
            config["llm"]["provider"] = provider

        # LLM 模型
        if "LLM_MODEL" in os.environ:
            model = os.environ["LLM_MODEL"]
            if "llm" not in config:
                config["llm"] = {}
            config["llm"]["model"] = model

        # 日志级别
        if "LOG_LEVEL" in os.environ:
            level = os.environ["LOG_LEVEL"].upper()
            if "logging" not in config:
                config["logging"] = {}
            config["logging"]["level"] = level

        # 药品知识图谱数据目录
        if "DRUG_KG_DATA_DIR" in os.environ:
            data_dir = os.environ["DRUG_KG_DATA_DIR"]
            if "drug_kg" not in config:
                config["drug_kg"] = {}
            config["drug_kg"]["data_dir"] = data_dir

        return config

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项，支持点号分隔的嵌套键

        Args:
            key: 配置键，支持 "section.subsection.key" 格式
            default: 默认值

        Returns:
            配置值，如果键不存在则返回默认值

        Example:
            config.get("llm.provider", "dashscope")
            config.get("alert.severe.high_importance_omission_count", 1)
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_section(self, section: str) -> Dict[str, Any]:
        """
        获取配置节

        Args:
            section: 配置节名称

        Returns:
            配置节字典，如果节不存在则返回空字典
        """
        return self._config.get(section, {})

    def get_drug_kg_path(self, key: str) -> str:
        """
        获取药品知识图谱数据文件路径

        Args:
            key: 文件类型（drug_dict / interactions / alternatives / data_dir）

        Returns:
            文件路径字符串
        """
        drug_kg = self.get_section("drug_kg")
        path = drug_kg.get(key)
        if path is None:
            # 返回默认值
            defaults = {
                "data_dir": "src/drug_kg/data",
                "drug_dict": "src/drug_kg/data/drug_atc_dict.json",
                "interactions": "src/drug_kg/data/drug_interactions.json",
                "alternatives": "src/drug_kg/data/drug_alternatives.json",
            }
            path = defaults.get(key, "")
        return path

    def get_llm_config(self) -> Dict[str, Any]:
        """
        获取 LLM 配置
        """
        return self.get_section("llm")

    def get_alert_threshold(self, level: str, key: str, default: Any = None) -> Any:
        """
        获取告警阈值

        Args:
            level: 告警级别（severe / warning）
            key: 阈值键
            default: 默认值
        """
        return self.get(f"alert.{level}.{key}", default)

    def get_scoring_config(self) -> Dict[str, Any]:
        """
        获取评分配置
        """
        return self.get_section("scoring")

    def reload(self, config_path: Optional[str] = None) -> None:
        """
        重新加载配置

        Args:
            config_path: 新的配置文件路径，如果为 None 则重新加载默认配置
        """
        if config_path is not None:
            self._config = self._load_config(config_path)
        else:
            self._config = self._load_default_config()

    @classmethod
    def reset(cls) -> None:
        """
        重置单例（主要用于测试）
        """
        cls._instance = None
