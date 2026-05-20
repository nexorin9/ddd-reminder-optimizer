"""测试配置管理模块"""
import os
import tempfile
import pytest
from data_adapter.config import (
    Config, DataPaths, DataFormat, AnalysisParams,
    LoggingConfig, NormalizationConfig, load_config
)


class TestDataPaths:
    def test_default_values(self):
        dp = DataPaths()
        assert dp.ddd_consumption_csv == "data/sample_ddd_consumption.csv"
        assert dp.reminder_log_csv == "data/sample_reminder_log.csv"

    def test_custom_values(self):
        dp = DataPaths(
            ddd_consumption_csv="custom_ddd.csv",
            reminder_log_csv="custom_reminder.csv"
        )
        assert dp.ddd_consumption_csv == "custom_ddd.csv"
        assert dp.reminder_log_csv == "custom_reminder.csv"


class TestDataFormat:
    def test_default_encoding(self):
        df = DataFormat()
        assert df.csv_encoding == "utf-8"

    def test_date_formats_list(self):
        df = DataFormat()
        assert len(df.date_formats) > 0
        assert "%Y-%m-%d" in df.date_formats


class TestAnalysisParams:
    def test_default_values(self):
        ap = AnalysisParams()
        assert ap.ewma_alpha == 0.3
        assert ap.min_correlation_samples == 5
        assert ap.inefficiency_threshold == 40.0


class TestConfig:
    def test_from_yaml(self):
        yaml_content = """
data_paths:
  ddd_consumption_csv: "test_ddd.csv"
  reminder_log_csv: "test_reminder.csv"
data_format:
  csv_encoding: "gbk"
  date_formats:
    - "%Y-%m-%d"
analysis:
  ewma_alpha: 0.5
  min_correlation_samples: 10
logging:
  level: "DEBUG"
normalization:
  dept_suffixes:
    - "科"
    - "部"
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False, encoding='utf-8') as f:
            f.write(yaml_content)
            temp_path = f.name

        try:
            config = Config.from_yaml(temp_path)
            assert config.data_paths.ddd_consumption_csv == "test_ddd.csv"
            assert config.data_format.csv_encoding == "gbk"
            assert config.analysis.ewma_alpha == 0.5
            assert config.logging.level == "DEBUG"
            assert "科" in config.normalization.dept_suffixes
        finally:
            os.unlink(temp_path)

    def test_to_dict(self):
        config = Config()
        d = config.to_dict()
        assert isinstance(d, dict)
        assert 'data_paths' in d
        assert 'analysis' in d


class TestLoadConfig:
    def test_load_config_default(self):
        """测试默认配置加载（无配置文件时）"""
        config = load_config('non_existent_config.yaml')
        assert isinstance(config, Config)
        assert config.data_paths.ddd_consumption_csv == "data/sample_ddd_consumption.csv"

    def test_env_override(self):
        """测试环境变量覆盖"""
        os.environ['EWMA_ALPHA'] = '0.8'
        os.environ['LOG_LEVEL'] = 'DEBUG'
        try:
            config = load_config()
            assert config.analysis.ewma_alpha == 0.8
            assert config.logging.level == "DEBUG"
        finally:
            del os.environ['EWMA_ALPHA']
            del os.environ['LOG_LEVEL']