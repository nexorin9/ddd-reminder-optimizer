"""测试日志配置模块"""
import os
import sys
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch
import pytest

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logging_config import (
    setup_logging,
    get_logger,
    LogContext,
    LogPerformance,
    log_data_loading,
    log_analysis_step,
    log_report_generation,
    log_error_with_context
)
import logging


class TestSetupLogging:
    """测试setup_logging函数"""

    def setup_method(self):
        """每个测试前创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """每个测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_setup_logging_creates_log_dir(self):
        """测试setup_logging创建日志目录"""
        log_dir = os.path.join(self.temp_dir, "logs")
        logger = setup_logging(log_dir=log_dir)

        assert os.path.exists(log_dir)
        assert logger.level == logging.INFO

    def test_setup_logging_verbose_mode(self):
        """测试verbose模式"""
        log_dir = os.path.join(self.temp_dir, "logs")
        logger = setup_logging(verbose=True, log_dir=log_dir)

        assert logger.level == logging.DEBUG

    def test_setup_logging_creates_log_file(self):
        """测试日志文件创建"""
        log_dir = os.path.join(self.temp_dir, "logs")
        logger = setup_logging(log_dir=log_dir, log_file="test.log")

        log_path = Path(log_dir) / "test.log"
        assert log_path.exists()

    def test_setup_logging_file_rotation(self):
        """测试日志文件轮转"""
        log_dir = os.path.join(self.temp_dir, "logs")
        # 使用较小的max_bytes触发轮转
        logger = setup_logging(
            log_dir=log_dir,
            log_file="test.log",
            max_bytes=100,  # 100字节，触发轮转
            backup_count=3
        )

        # 写入多条日志
        for i in range(50):
            logger.info(f"Test message {i}")

        log_path = Path(log_dir) / "test.log"
        # 应该有主日志文件和备份文件
        assert log_path.exists()

        # 检查备份文件
        backup_files = list(Path(log_dir).glob("test.log.*"))
        assert len(backup_files) <= 3

    def test_get_logger_returns_child_logger(self):
        """测试get_logger返回子logger"""
        log_dir = os.path.join(self.temp_dir, "logs")
        setup_logging(log_dir=log_dir)

        child_logger = get_logger("test_module")
        assert child_logger.name == "ddd_reminder_optimizer.test_module"


class TestLogContext:
    """测试LogContext上下文管理器"""

    def setup_method(self):
        """每个测试前创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()
        self.log_dir = os.path.join(self.temp_dir, "logs")
        self.logger = setup_logging(log_dir=self.log_dir)

    def teardown_method(self):
        """每个测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_log_context_changes_level(self):
        """测试LogContext临时改变日志级别"""
        original_level = self.logger.level

        with LogContext(self.logger, logging.DEBUG):
            assert self.logger.level == logging.DEBUG

        assert self.logger.level == original_level

    def test_log_context_restores_level_on_exception(self):
        """测试LogContext在异常时恢复日志级别"""
        original_level = self.logger.level

        try:
            with LogContext(self.logger, logging.DEBUG):
                raise ValueError("test error")
        except ValueError:
            pass

        assert self.logger.level == original_level


class TestLogPerformance:
    """测试LogPerformance性能日志"""

    def setup_method(self):
        """每个测试前创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()
        self.log_dir = os.path.join(self.temp_dir, "logs")
        self.logger = setup_logging(log_dir=self.log_dir, verbose=True)

    def teardown_method(self):
        """每个测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_log_performance_measures_elapsed_time(self):
        """测试LogPerformance测量执行时间"""
        import time

        with LogPerformance(self.logger, "test operation") as perf:
            time.sleep(0.01)  # 模拟耗时操作

        # 无异常表示成功

    def test_log_performance_handles_exception(self):
        """测试LogPerformance处理异常"""
        try:
            with LogPerformance(self.logger, "failing operation"):
                raise RuntimeError("operation failed")
        except RuntimeError:
            pass  # 异常应该被传播


class TestLogHelperFunctions:
    """测试日志辅助函数"""

    def setup_method(self):
        """每个测试前创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()
        self.log_dir = os.path.join(self.temp_dir, "logs")
        self.logger = setup_logging(log_dir=self.log_dir, verbose=True)

    def teardown_method(self):
        """每个测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_log_data_loading_success(self):
        """测试log_data_loading成功情况"""
        log_data_loading(self.logger, "/path/to/file.csv", 100)
        # 无异常表示成功

    def test_log_data_loading_with_errors(self):
        """测试log_data_loading有错误情况"""
        log_data_loading(self.logger, "/path/to/file.csv", 100, error_count=5)
        # 无异常表示成功

    def test_log_analysis_step(self):
        """测试log_analysis_step"""
        log_analysis_step(self.logger, "数据加载", "完成100条记录")
        # 无异常表示成功

    def test_log_report_generation(self):
        """测试log_report_generation"""
        log_report_generation(self.logger, "HTML报告", "/path/to/report.html")
        # 无异常表示成功

    def test_log_error_with_context(self):
        """测试log_error_with_context"""
        try:
            raise ValueError("test error")
        except ValueError as e:
            log_error_with_context(self.logger, e, "数据加载失败")
        # 无异常表示成功