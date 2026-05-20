"""项目专用异常类"""

from typing import Optional, Any


class DDDOptimizerError(Exception):
    """基础异常类"""

    def __init__(self, message: str, context: Optional[dict] = None):
        super().__init__(message)
        self.message = message
        self.context = context or {}

    def __str__(self) -> str:
        if self.context:
            context_str = ", ".join(f"{k}={v}" for k, v in self.context.items())
            return f"{self.message} ({context_str})"
        return self.message


class DataLoadError(DDDOptimizerError):
    """数据加载错误"""

    def __init__(self, message: str, file_path: Optional[str] = None, cause: Optional[Exception] = None):
        context = {}
        if file_path:
            context["file_path"] = file_path
        if cause:
            context["cause"] = str(cause)
        super().__init__(message, context)
        self.file_path = file_path
        self.cause = cause


class ValidationError(DDDOptimizerError):
    """数据验证错误"""

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        validator: Optional[str] = None,
    ):
        context = {}
        if field:
            context["field"] = field
        if value is not None:
            context["value"] = repr(value)
        if validator:
            context["validator"] = validator
        super().__init__(message, context)
        self.field = field
        self.value = value
        self.validator = validator


class AnalysisError(DDDOptimizerError):
    """分析过程错误"""

    def __init__(self, message: str, stage: Optional[str] = None, cause: Optional[Exception] = None):
        context = {}
        if stage:
            context["stage"] = stage
        if cause:
            context["cause"] = str(cause)
        super().__init__(message, context)
        self.stage = stage
        self.cause = cause


class ConfigurationError(DDDOptimizerError):
    """配置错误"""

    def __init__(self, message: str, config_key: Optional[str] = None):
        context = {}
        if config_key:
            context["config_key"] = config_key
        super().__init__(message, context)
        self.config_key = config_key


class ExportError(DDDOptimizerError):
    """导出错误"""

    def __init__(self, message: str, format: Optional[str] = None, file_path: Optional[str] = None):
        context = {}
        if format:
            context["format"] = format
        if file_path:
            context["file_path"] = file_path
        super().__init__(message, context)
        self.format = format
        self.file_path = file_path