"""配置验证器模块"""
import os
import csv
import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

from data_adapter.config import Config


@dataclass
class ValidationResult:
    """验证结果"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]

    def __bool__(self):
        return self.is_valid


class ConfigValidator:
    """配置验证器 - 验证配置文件和CSV文件的有效性"""

    # DDD消耗CSV必需列
    DDD_REQUIRED_COLUMNS = ['日期', 'date', '科室', 'department', '药品编码', 'drug_code', 'DDD值', 'ddd_value']
    # 提醒日志CSV必需列
    REMINDER_REQUIRED_COLUMNS = ['日期', 'date', '科室', 'department', '药品编码', 'drug_code', '提醒类型', 'reminder_type']

    def __init__(self, config: Config):
        """初始化验证器

        Args:
            config: 配置对象
        """
        self.config = config
        self.logger = logging.getLogger(__name__)

    def validate_all(self) -> ValidationResult:
        """执行全部验证

        Returns:
            验证结果
        """
        errors: List[str] = []
        warnings: List[str] = []

        # 验证数据路径
        path_errors = self._validate_paths()
        errors.extend(path_errors)

        # 验证CSV格式
        format_errors = self._validate_csv_formats()
        errors.extend(format_errors)

        # 警告（不影响运行但建议修复）
        if not errors:
            warnings = self._generate_warnings()

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )

    def _validate_paths(self) -> List[str]:
        """验证路径有效性

        Returns:
            错误列表
        """
        errors: List[str] = []
        base_dir = self._get_base_dir()

        path_checks = [
            ('DDD消耗CSV', self.config.data_paths.ddd_consumption_csv),
            ('提醒日志CSV', self.config.data_paths.reminder_log_csv),
        ]

        for name, path in path_checks:
            if not path:
                errors.append(f"{name}路径未设置")
                continue

            # 转换为绝对路径
            abs_path = self._to_abs_path(path, base_dir)

            if not os.path.exists(abs_path):
                errors.append(f"{name}文件不存在: {path}")
            elif not os.path.isfile(abs_path):
                errors.append(f"{name}不是有效文件: {path}")

        return errors

    def _validate_csv_formats(self) -> List[str]:
        """验证CSV格式

        Returns:
            错误列表
        """
        errors: List[str] = []
        base_dir = self._get_base_dir()

        # 验证DDD消耗CSV
        ddd_path = self._to_abs_path(self.config.data_paths.ddd_consumption_csv, base_dir)
        if os.path.exists(ddd_path):
            col_errors = self._validate_csv_columns(
                ddd_path,
                self.DDD_REQUIRED_COLUMNS,
                'DDD消耗CSV'
            )
            errors.extend(col_errors)

        # 验证提醒日志CSV
        reminder_path = self._to_abs_path(self.config.data_paths.reminder_log_csv, base_dir)
        if os.path.exists(reminder_path):
            col_errors = self._validate_csv_columns(
                reminder_path,
                self.REMINDER_REQUIRED_COLUMNS,
                '提醒日志CSV'
            )
            errors.extend(col_errors)

        return errors

    def _validate_csv_columns(
        self,
        file_path: str,
        required_columns: List[str],
        file_label: str
    ) -> List[str]:
        """验证CSV列名

        Args:
            file_path: CSV文件路径
            required_columns: 必需的列名列表（支持多个别名）
            file_label: 文件标签（用于错误信息）

        Returns:
            错误列表
        """
        errors: List[str] = []

        try:
            with open(file_path, 'r', encoding=self.config.data_format.csv_encoding) as f:
                # 读取第一行作为列名
                reader = csv.reader(f)
                headers = next(reader)

                if not headers:
                    errors.append(f"{file_label}文件为空")
                    return errors

                # 标准化列名（转小写、去除空格）
                normalized_headers = set()
                for h in headers:
                    normalized_headers.add(h.strip().lower())

                # 检查必需列（任一别名匹配即可）
                found_any = False
                for col in required_columns:
                    if col.lower() in normalized_headers:
                        found_any = True
                        break

                if not found_any:
                    # 提供友好的列名提示
                    possible_cols = ', '.join(required_columns[:4])
                    errors.append(
                        f"{file_label}缺少必需列。期望至少包含: {possible_cols}..."
                    )

        except Exception as e:
            errors.append(f"{file_label}读取失败: {str(e)}")

        return errors

    def _generate_warnings(self) -> List[str]:
        """生成警告信息

        Returns:
            警告列表
        """
        warnings: List[str] = []

        # 检查科室映射表
        if self.config.data_paths.department_mapping_csv:
            mapping_path = self._to_abs_path(
                self.config.data_paths.department_mapping_csv,
                self._get_base_dir()
            )
            if not os.path.exists(mapping_path):
                warnings.append(f"科室映射表不存在: {self.config.data_paths.department_mapping_csv}（将使用默认标准化）")

        return warnings

    def _get_base_dir(self) -> str:
        """获取基础目录

        Returns:
            项目根目录路径
        """
        # 尝试从config.py所在目录推断
        from data_adapter.config import load_config
        config_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.dirname(config_dir)  # 项目根目录

    def _to_abs_path(self, path: str, base_dir: str) -> str:
        """转换为绝对路径

        Args:
            path: 相对路径
            base_dir: 基础目录

        Returns:
            绝对路径
        """
        if os.path.isabs(path):
            return path
        return os.path.join(base_dir, path)


def validate_config(config_path: Optional[str] = None) -> ValidationResult:
    """便捷函数：验证配置

    Args:
        config_path: 配置文件路径

    Returns:
        验证结果
    """
    from data_adapter.config import load_config

    config = load_config(config_path)
    validator = ConfigValidator(config)
    return validator.validate_all()


def format_validation_errors(result: ValidationResult) -> str:
    """格式化验证错误信息

    Args:
        result: 验证结果

    Returns:
        格式化的错误字符串
    """
    if result.is_valid:
        return "配置验证通过"

    lines = ["配置验证失败:", ""]

    for i, error in enumerate(result.errors, 1):
        lines.append(f"  {i}. {error}")

    if result.warnings:
        lines.append("")
        lines.append("警告:")
        for i, warning in enumerate(result.warnings, 1):
            lines.append(f"  {i}. {warning}")

    lines.append("")
    lines.append("请检查配置文件或数据文件后重试")

    return "\n".join(lines)