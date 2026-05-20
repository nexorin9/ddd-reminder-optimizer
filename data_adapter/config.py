"""数据适配层 - 配置管理模块"""
import os
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import yaml


@dataclass
class DataPaths:
    """数据路径配置"""
    ddd_consumption_csv: str = "data/sample_ddd_consumption.csv"
    reminder_log_csv: str = "data/sample_reminder_log.csv"
    department_mapping_csv: str = "data/department_mapping.csv"


@dataclass
class DataFormat:
    """数据格式配置"""
    csv_encoding: str = "utf-8"
    date_formats: List[str] = field(default_factory=lambda: [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y%m%d",
        "%Y-%m-%d %H:%M:%S"
    ])


@dataclass
class AnalysisParams:
    """分析参数配置"""
    ewma_alpha: float = 0.3
    min_correlation_samples: int = 5
    inefficiency_threshold: float = 40.0


@dataclass
class LoggingConfig:
    """日志配置"""
    level: str = "INFO"
    log_dir: str = "logs"
    log_file: str = "ddd_reminder_optimizer.log"
    max_bytes: int = 10485760
    backup_count: int = 5


@dataclass
class NormalizationConfig:
    """标准化配置"""
    dept_suffixes: List[str] = field(default_factory=lambda: ["科", "部", "室", "病区"])


@dataclass
class Config:
    """主配置类"""
    data_paths: DataPaths = field(default_factory=DataPaths)
    data_format: DataFormat = field(default_factory=DataFormat)
    analysis: AnalysisParams = field(default_factory=AnalysisParams)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    normalization: NormalizationConfig = field(default_factory=NormalizationConfig)

    @classmethod
    def from_yaml(cls, yaml_path: str) -> 'Config':
        """从YAML文件加载配置"""
        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        data_paths = DataPaths(**data.get('data_paths', {}))
        data_format = DataFormat(**data.get('data_format', {}))
        analysis = AnalysisParams(**data.get('analysis', {}))
        logging_config = LoggingConfig(**data.get('logging', {}))
        normalization = NormalizationConfig(**data.get('normalization', {}))

        return cls(
            data_paths=data_paths,
            data_format=data_format,
            analysis=analysis,
            logging=logging_config,
            normalization=normalization
        )

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'data_paths': vars(self.data_paths),
            'data_format': vars(self.data_format),
            'analysis': vars(self.analysis),
            'logging': vars(self.logging),
            'normalization': vars(self.normalization)
        }


def load_config(config_path: Optional[str] = None) -> Config:
    """加载配置（YAML + 环境变量覆盖）"""
    if config_path is None:
        config_path = os.environ.get('CONFIG_PATH', 'config.yaml')

    # 尝试从项目根目录加载
    if not os.path.exists(config_path):
        config_path = os.path.join(os.path.dirname(__file__), '..', config_path)

    if os.path.exists(config_path):
        config = Config.from_yaml(config_path)
    else:
        config = Config()

    # 环境变量覆盖
    _apply_env_overrides(config)

    return config


def _apply_env_overrides(config: Config) -> None:
    """应用环境变量覆盖"""
    # 数据路径覆盖
    if os.environ.get('DDD_CONSUMPTION_CSV'):
        config.data_paths.ddd_consumption_csv = os.environ['DDD_CONSUMPTION_CSV']
    if os.environ.get('REMINDER_LOG_CSV'):
        config.data_paths.reminder_log_csv = os.environ['REMINDER_LOG_CSV']
    if os.environ.get('DEPT_MAPPING_CSV'):
        config.data_paths.department_mapping_csv = os.environ['DEPT_MAPPING_CSV']

    # 分析参数覆盖
    if os.environ.get('EWMA_ALPHA'):
        config.analysis.ewma_alpha = float(os.environ['EWMA_ALPHA'])
    if os.environ.get('MIN_CORRELATION_SAMPLES'):
        config.analysis.min_correlation_samples = int(os.environ['MIN_CORRELATION_SAMPLES'])
    if os.environ.get('INEFFICIENCY_THRESHOLD'):
        config.analysis.inefficiency_threshold = float(os.environ['INEFFICIENCY_THRESHOLD'])

    # 日志级别覆盖
    if os.environ.get('LOG_LEVEL'):
        config.logging.level = os.environ['LOG_LEVEL']