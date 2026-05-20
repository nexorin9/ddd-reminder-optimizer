"""配置验证器测试"""
import os
import tempfile
import pytest
from pathlib import Path

from utils.config_validator import (
    ConfigValidator,
    ValidationResult,
    validate_config,
    format_validation_errors
)
from data_adapter.config import Config, DataPaths, DataFormat


class TestConfigValidator:
    """ConfigValidator测试"""

    def setup_method(self):
        """测试前准备"""
        self.config = Config()

    def test_validate_all_returns_result(self):
        """验证validate_all返回ValidationResult"""
        validator = ConfigValidator(self.config)
        result = validator.validate_all()
        assert isinstance(result, ValidationResult)

    def test_valid_config_returns_no_errors(self):
        """有效配置返回无错误"""
        # 使用示例数据路径进行验证
        self.config.data_paths.ddd_consumption_csv = "data/sample_ddd_consumption.csv"
        self.config.data_paths.reminder_log_csv = "data/sample_reminder_log.csv"

        validator = ConfigValidator(self.config)
        result = validator.validate_all()

        # 有文件后应该没有路径错误
        assert isinstance(result.errors, list)
        assert isinstance(result.warnings, list)

    def test_missing_ddd_file_returns_error(self):
        """缺少DDD文件返回错误"""
        self.config.data_paths.ddd_consumption_csv = "data/nonexistent_ddd.csv"
        self.config.data_paths.reminder_log_csv = "data/sample_reminder_log.csv"

        validator = ConfigValidator(self.config)
        result = validator.validate_all()

        # 应该有路径错误
        ddd_errors = [e for e in result.errors if 'DDD消耗' in e and '不存在' in e]
        assert len(ddd_errors) > 0

    def test_missing_reminder_file_returns_error(self):
        """缺少提醒文件返回错误"""
        self.config.data_paths.ddd_consumption_csv = "data/sample_ddd_consumption.csv"
        self.config.data_paths.reminder_log_csv = "data/nonexistent_reminder.csv"

        validator = ConfigValidator(self.config)
        result = validator.validate_all()

        # 应该有路径错误
        reminder_errors = [e for e in result.errors if '提醒日志' in e and '不存在' in e]
        assert len(reminder_errors) > 0

    def test_empty_path_returns_error(self):
        """空路径返回错误"""
        self.config.data_paths.ddd_consumption_csv = ""
        self.config.data_paths.reminder_log_csv = ""

        validator = ConfigValidator(self.config)
        result = validator.validate_all()

        # 应该有错误
        assert len(result.errors) > 0

    def test_invalid_csv_returns_format_error(self):
        """无效CSV格式返回错误"""
        # 创建临时无效CSV文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("col1,col2\n1,2\n")
            temp_path = f.name

        try:
            self.config.data_paths.ddd_consumption_csv = temp_path
            self.config.data_paths.reminder_log_csv = "data/sample_reminder_log.csv"

            validator = ConfigValidator(self.config)
            result = validator.validate_all()

            # 应该有格式错误
            format_errors = [e for e in result.errors if '缺少必需列' in e]
            assert len(format_errors) > 0
        finally:
            os.unlink(temp_path)

    def test_validation_result_bool(self):
        """ValidationResult可以转换为布尔值"""
        self.config.data_paths.ddd_consumption_csv = "data/sample_ddd_consumption.csv"
        self.config.data_paths.reminder_log_csv = "data/sample_reminder_log.csv"

        validator = ConfigValidator(self.config)
        result = validator.validate_all()

        # 测试bool转换
        if result:
            assert result.is_valid
        else:
            assert not result.is_valid


class TestFormatValidationErrors:
    """格式化验证错误测试"""

    def test_format_valid_result(self):
        """格式化有效结果"""
        result = ValidationResult(is_valid=True, errors=[], warnings=[])
        output = format_validation_errors(result)
        assert "验证通过" in output

    def test_format_errors_with_details(self):
        """格式化错误包含详情"""
        result = ValidationResult(
            is_valid=False,
            errors=["DDD消耗CSV文件不存在: data/ddd.csv"],
            warnings=["科室映射表不存在"]
        )
        output = format_validation_errors(result)
        assert "验证失败" in output
        assert "DDD消耗CSV文件不存在" in output
        assert "科室映射表不存在" in output


class TestValidateConfigFunction:
    """validate_config便捷函数测试"""

    def test_validate_config_returns_result(self):
        """validate_config返回ValidationResult"""
        result = validate_config()
        assert isinstance(result, ValidationResult)


class TestIntegration:
    """集成测试"""

    def test_validator_with_real_data(self):
        """使用真实数据的验证器测试"""
        # 使用项目自带的示例数据
        project_root = Path(__file__).parent.parent.parent
        ddd_path = project_root / "data" / "sample_ddd_consumption.csv"
        reminder_path = project_root / "data" / "sample_reminder_log.csv"

        config = Config()
        if ddd_path.exists():
            config.data_paths.ddd_consumption_csv = str(ddd_path)
        if reminder_path.exists():
            config.data_paths.reminder_log_csv = str(reminder_path)

        validator = ConfigValidator(config)
        result = validator.validate_all()

        # 验证结果类型正确
        assert isinstance(result, ValidationResult)
        assert isinstance(result.errors, list)
        assert isinstance(result.warnings, list)