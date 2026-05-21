"""
日志配置和管理
"""

import logging
from datetime import datetime
from pathlib import Path

# 创建日志目录
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

# 定义日志文件路径
LOG_FILE = LOG_DIR / f"review_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
PROMPT_LOG_FILE = LOG_DIR / "prompts.log"
RESULT_LOG_FILE = LOG_DIR / "results.log"


def setup_logger(name: str, log_file: str) -> logging.Logger:
    """
    配置并返回日志记录器

    Args:
        name: 日志记录器名称
        log_file: 日志文件路径

    Returns:
        配置好的日志记录器
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # 文件处理器
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)

    # 日志格式
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(formatter)

    # 清除已存在的处理器，避免重复
    if logger.handlers:
        logger.handlers.clear()

    logger.addHandler(file_handler)

    return logger


# 初始化各个日志记录器
general_logger = setup_logger("general", LOG_FILE)
prompt_logger = setup_logger("prompt", PROMPT_LOG_FILE)
result_logger = setup_logger("result", RESULT_LOG_FILE)


def log_prompt(contract_text: str, rules: str):
    """
    记录审查提示词

    Args:
        contract_text: 合同文本
        rules: 审查规则
    """
    prompt_logger.info(f"=== 新的审查请求 ===")
    prompt_logger.info(f"审查规则:\n{rules}")
    prompt_logger.info(f"合同文本:\n{contract_text}")
    prompt_logger.info("=" * 50)


def log_result(contract_text: str, result: str):
    """
    记录审查结果

    Args:
        contract_text: 合同文本
        result: 审查结果
    """
    result_logger.info(f"=== 审查结果 ===")
    result_logger.info(f"合同文本摘要: {contract_text[:100]}...")
    result_logger.info(f"审查结果:\n{result}")
    result_logger.info("=" * 50)


def log_info(message: str):
    """记录一般信息"""
    general_logger.info(message)


def log_error(message: str, exc_info=False):
    """记录错误信息"""
    general_logger.error(message, exc_info=exc_info)
