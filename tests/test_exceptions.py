"""测试项目异常类"""

import pytest
from utils.exceptions import (
    DDDOptimizerError,
    DataLoadError,
    ValidationError,
    AnalysisError,
    ConfigurationError,
    ExportError,
)


class TestDDDOptimizerError:
    """测试基础异常类"""

    def test_basic_error(self):
        error = DDDOptimizerError("Test error")
        assert str(error) == "Test error"
        assert error.message == "Test error"
        assert error.context == {}

    def test_error_with_context(self):
        error = DDDOptimizerError("Test error", {"key": "value"})
        assert error.message == "Test error"
        assert error.context == {"key": "value"}
        assert "key=value" in str(error)

    def test_error_inheritance(self):
        error = DDDOptimizerError("Base error")
        assert isinstance(error, Exception)


class TestDataLoadError:
    """测试数据加载错误"""

    def test_data_load_error_basic(self):
        error = DataLoadError("Failed to load file")
        assert "Failed to load file" in str(error)
        assert error.file_path is None

    def test_data_load_error_with_file_path(self):
        error = DataLoadError("Failed to load file", file_path="/path/to/file.csv")
        assert "/path/to/file.csv" in str(error)
        assert error.file_path == "/path/to/file.csv"

    def test_data_load_error_with_cause(self):
        cause = ValueError("Invalid format")
        error = DataLoadError("Failed to load", cause=cause)
        assert "Invalid format" in str(error)
        assert error.cause == cause


class TestValidationError:
    """测试数据验证错误"""

    def test_validation_error_basic(self):
        error = ValidationError("Invalid value")
        assert "Invalid value" in str(error)

    def test_validation_error_with_field(self):
        error = ValidationError("Invalid value", field="department")
        assert "department" in str(error)
        assert error.field == "department"

    def test_validation_error_with_value(self):
        error = ValidationError("Value out of range", value=-5)
        assert "-5" in str(error)
        assert error.value == -5

    def test_validation_error_with_validator(self):
        error = ValidationError("Invalid", validator="RangeValidator")
        assert "RangeValidator" in str(error)
        assert error.validator == "RangeValidator"


class TestAnalysisError:
    """测试分析过程错误"""

    def test_analysis_error_basic(self):
        error = AnalysisError("Analysis failed")
        assert "Analysis failed" in str(error)
        assert error.stage is None

    def test_analysis_error_with_stage(self):
        error = AnalysisError("Analysis failed", stage="correlation")
        assert "correlation" in str(error)
        assert error.stage == "correlation"

    def test_analysis_error_with_cause(self):
        cause = RuntimeError("Out of memory")
        error = AnalysisError("Analysis failed", cause=cause)
        assert "Out of memory" in str(error)
        assert error.cause == cause


class TestConfigurationError:
    """测试配置错误"""

    def test_configuration_error_basic(self):
        error = ConfigurationError("Invalid config")
        assert "Invalid config" in str(error)

    def test_configuration_error_with_key(self):
        error = ConfigurationError("Missing key", config_key="ddd_path")
        assert "ddd_path" in str(error)
        assert error.config_key == "ddd_path"


class TestExportError:
    """测试导出错误"""

    def test_export_error_basic(self):
        error = ExportError("Export failed")
        assert "Export failed" in str(error)

    def test_export_error_with_format(self):
        error = ExportError("Export failed", format="xlsx")
        assert "xlsx" in str(error)
        assert error.format == "xlsx"

    def test_export_error_with_file_path(self):
        error = ExportError("Export failed", file_path="/output/results.csv")
        assert "/output/results.csv" in str(error)
        assert error.file_path == "/output/results.csv"


class TestExceptionHierarchy:
    """测试异常层级"""

    def test_all_exceptions_inherit_from_base(self):
        """所有专用异常应继承自DDDOptimizerError"""
        assert issubclass(DataLoadError, DDDOptimizerError)
        assert issubclass(ValidationError, DDDOptimizerError)
        assert issubclass(AnalysisError, DDDOptimizerError)
        assert issubclass(ConfigurationError, DDDOptimizerError)
        assert issubclass(ExportError, DDDOptimizerError)

    def test_all_exceptions_inherit_from_exception(self):
        """所有异常应继承自Python基类Exception"""
        assert issubclass(DDDOptimizerError, Exception)
        assert issubclass(DataLoadError, Exception)
        assert issubclass(ValidationError, Exception)
        assert issubclass(AnalysisError, Exception)
        assert issubclass(ConfigurationError, Exception)
        assert issubclass(ExportError, Exception)