"""工具模块 - 日志配置"""
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from rich.logging import RichHandler
from rich.console import Console


# 全局console用于彩色输出
_console = Console()


def setup_logging(
    verbose: bool = False,
    log_dir: str = "logs",
    log_file: str = "ddd_reminder_optimizer.log",
    log_level: str = "INFO",
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    设置日志系统

    Args:
        verbose: 是否输出DEBUG级别日志
        log_dir: 日志目录
        log_file: 日志文件名
        log_level: 日志级别（从配置读取）
        max_bytes: 单个日志文件最大字节数
        backup_count: 保留的备份文件数量

    Returns:
        配置好的logger
    """
    # 确定日志级别
    if verbose:
        level = logging.DEBUG
    else:
        level = getattr(logging, log_level.upper(), logging.INFO)

    # 创建logs目录
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # 获取根logger
    logger = logging.getLogger("ddd_reminder_optimizer")
    logger.setLevel(level)
    logger.handlers.clear()  # 清除已有的handlers

    # 1. Rich控制台处理器（彩色输出）
    rich_handler = RichHandler(
        console=_console,
        show_time=True,
        show_level=True,
        show_path=False,
        markup=True,
        rich_tracebacks=True,
        tracebacks_show_locals=False
    )
    rich_handler.setLevel(level)
    logger.addHandler(rich_handler)

    # 2. 文件处理器（按大小轮转）
    file_path = log_path / log_file
    file_handler = RotatingFileHandler(
        filename=str(file_path),
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)  # 文件记录所有级别
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """获取指定名称的logger"""
    return logging.getLogger(f"ddd_reminder_optimizer.{name}")


class LogContext:
    """日志上下文管理器，用于在代码块中临时调整日志级别"""

    def __init__(self, logger: logging.Logger, level: int):
        self.logger = logger
        self.new_level = level
        self.old_level = None

    def __enter__(self):
        self.old_level = self.logger.level
        self.logger.setLevel(self.new_level)
        return self.logger

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.logger.setLevel(self.old_level)
        return False


def log_data_loading(logger: logging.Logger, file_path: str, record_count: int, error_count: int = 0):
    """记录数据加载完成"""
    if error_count > 0:
        logger.warning(f"数据加载完成: {file_path}, 记录数: {record_count}, 错误数: {error_count}")
    else:
        logger.info(f"数据加载完成: {file_path}, 记录数: {record_count}")


def log_analysis_step(logger: logging.Logger, step: str, details: str = ""):
    """记录分析步骤"""
    msg = f"分析步骤: {step}"
    if details:
        msg += f" - {details}"
    logger.info(msg)


def log_report_generation(logger: logging.Logger, report_type: str, output_path: str):
    """记录报告生成"""
    logger.info(f"报告生成: {report_type} -> {output_path}")


def log_error_with_context(logger: logging.Logger, error: Exception, context: str):
    """记录错误，包含上下文信息"""
    logger.error(f"{context}: {type(error).__name__}: {str(error)}", exc_info=True)


# 日志性能标记
class LogPerformance:
    """性能日志上下文"""

    def __init__(self, logger: logging.Logger, operation: str):
        self.logger = logger
        self.operation = operation
        self.start_time = None

    def __enter__(self):
        import time
        self.start_time = time.time()
        self.logger.debug(f"开始: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        elapsed = time.time() - self.start_time
        if exc_type is None:
            self.logger.debug(f"完成: {self.operation} ({elapsed:.3f}s)")
        else:
            self.logger.debug(f"失败: {self.operation} ({elapsed:.3f}s)")
        return False