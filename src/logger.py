"""
日志管理模块
支持控制台和文件日志记录
"""

import logging
import sys
from pathlib import Path
from typing import Optional


# 全局日志级别配置
_log_level_config: Optional[str] = None


def setup_logger(
    name: str,
    log_file: Optional[str] = None,
    level: Optional[str] = None,
    log_format: Optional[str] = None
) -> logging.Logger:
    """
    设置并返回一个 logger

    Args:
        name: logger 名称
        log_file: 日志文件路径（如果为 None，则只输出到控制台）
        level: 日志级别字符串（DEBUG / INFO / WARNING / ERROR），如果为 None 则从配置读取
        log_format: 日志格式字符串，如果为 None 则使用默认格式

    Returns:
        配置好的 logger 实例
    """
    global _log_level_config

    logger = logging.getLogger(name)

    # 避免重复添加 handler
    if logger.handlers:
        return logger

    # 确定日志级别
    if level is None:
        level = _log_level_config or "INFO"

    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(numeric_level)

    # 日志格式
    if log_format is None:
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    formatter = logging.Formatter(log_format)

    # 控制台 handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件 handler（如果指定了日志文件）
    if log_file is not None:
        log_path = Path(log_file)
        # 确保日志目录存在
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def set_log_level(level: str) -> None:
    """
    设置全局默认日志级别

    Args:
        level: 日志级别字符串（DEBUG / INFO / WARNING / ERROR）
    """
    global _log_level_config
    _log_level_config = level.upper()


def get_logger(name: str) -> logging.Logger:
    """
    获取一个已配置的 logger（使用默认设置）

    Args:
        name: logger 名称

    Returns:
        logger 实例
    """
    return logging.getLogger(name)
