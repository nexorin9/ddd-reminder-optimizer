"""数据适配层 - CSV读取器模块"""
import csv
from datetime import datetime, date
from typing import Optional, Callable, List, Dict, Any
from pathlib import Path

from data_adapter.models import DDDRecord, ReminderRecord


class DateParseError(Exception):
    """日期解析错误"""
    pass


class CSVReadError(Exception):
    """CSV读取错误"""
    pass


class BaseCsvReader:
    """CSV读取器基类"""

    # 中文列名到英文字段的映射（子类覆盖）
    COLUMN_MAPPING: Dict[str, str] = {}

    def __init__(self, encoding: str = 'utf-8', date_formats: Optional[List[str]] = None):
        self.encoding = encoding
        self.date_formats = date_formats or [
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%Y%m%d",
            "%Y-%m-%d %H:%M:%S"
        ]

    def _parse_date(self, date_str: str) -> Optional[date]:
        """解析日期字符串，尝试多种格式"""
        if not date_str:
            return None

        date_str = str(date_str).strip()
        for fmt in self.date_formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.date()
            except ValueError:
                continue

        raise DateParseError(f"无法解析日期: {date_str}，支持的格式: {self.date_formats}")

    def _standardize_columns(self, row: Dict[str, str]) -> Dict[str, str]:
        """标准化列名（中文→英文）"""
        standardized = {}
        for key, value in row.items():
            # 查找映射
            mapped_key = self.COLUMN_MAPPING.get(key, key)
            standardized[mapped_key] = value
        return standardized

    def read(
        self,
        file_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[Any]:
        """读取CSV文件，子类实现具体逻辑"""
        raise NotImplementedError


class DDDCsvReader(BaseCsvReader):
    """DDD消耗数据CSV读取器"""

    COLUMN_MAPPING = {
        '日期': 'date',
        '科室': 'department',
        '药品编码': 'drug_code',
        '药品名称': 'drug_name',
        'DDD值': 'ddd_value',
        '消耗量': 'consumption',
        # 可能的变体
        '日期时间': 'date',
        '科室名称': 'department',
        '编码': 'drug_code',
        '名称': 'drug_name',
        'DDD': 'ddd_value',
        '实际消耗': 'consumption'
    }

    def read(
        self,
        file_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[DDDRecord]:
        """读取DDD消耗CSV文件"""
        path = Path(file_path)
        if not path.exists():
            raise CSVReadError(f"文件不存在: {file_path}")

        records = []
        total_lines = 0

        # 先统计行数
        with open(path, 'r', encoding=self.encoding, errors='replace') as f:
            total_lines = sum(1 for _ in f)

        with open(path, 'r', encoding=self.encoding, errors='replace') as f:
            reader = csv.DictReader(f)

            for line_num, row in enumerate(reader, start=2):  # start=2因为有表头
                try:
                    # 标准化列名
                    standardized = self._standardize_columns(row)

                    # 解析日期
                    parsed_date = self._parse_date(standardized.get('date', ''))
                    if parsed_date is None:
                        continue  # 跳过无效日期

                    # 解析数值
                    ddd_value = float(standardized.get('ddd_value', 0))
                    consumption = float(standardized.get('consumption', 0))

                    record = DDDRecord(
                        date=parsed_date,
                        department=standardized.get('department', '').strip(),
                        drug_code=standardized.get('drug_code', '').strip(),
                        drug_name=standardized.get('drug_name', '').strip(),
                        ddd_value=ddd_value,
                        consumption=consumption
                    )

                    # 验证
                    if record.validate():
                        continue  # 跳过无效记录

                    records.append(record)

                    # 进度回调
                    if progress_callback:
                        progress_callback(line_num, total_lines)

                except (ValueError, DateParseError) as e:
                    # 跳过解析错误的行
                    continue

        return records


class ReminderCsvReader(BaseCsvReader):
    """抗菌药物提醒日志CSV读取器"""

    COLUMN_MAPPING = {
        '日期': 'date',
        '科室': 'department',
        '药品编码': 'drug_code',
        '提醒类型': 'reminder_type',
        '提醒次数': 'reminder_count',
        # 可能的变体
        '日期时间': 'date',
        '科室名称': 'department',
        '编码': 'drug_code',
        '类型': 'reminder_type',
        '次数': 'reminder_count'
    }

    def read(
        self,
        file_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[ReminderRecord]:
        """读取提醒日志CSV文件"""
        path = Path(file_path)
        if not path.exists():
            raise CSVReadError(f"文件不存在: {file_path}")

        records = []
        total_lines = 0

        # 先统计行数
        with open(path, 'r', encoding=self.encoding, errors='replace') as f:
            total_lines = sum(1 for _ in f)

        with open(path, 'r', encoding=self.encoding, errors='replace') as f:
            reader = csv.DictReader(f)

            for line_num, row in enumerate(reader, start=2):
                try:
                    # 标准化列名
                    standardized = self._standardize_columns(row)

                    # 解析日期
                    parsed_date = self._parse_date(standardized.get('date', ''))
                    if parsed_date is None:
                        continue

                    # 解析提醒次数
                    reminder_count = int(float(standardized.get('reminder_count', 0)))

                    record = ReminderRecord(
                        date=parsed_date,
                        department=standardized.get('department', '').strip(),
                        drug_code=standardized.get('drug_code', '').strip(),
                        reminder_type=standardized.get('reminder_type', '').strip(),
                        reminder_count=reminder_count
                    )

                    # 验证
                    if record.validate():
                        continue

                    records.append(record)

                    # 进度回调
                    if progress_callback:
                        progress_callback(line_num, total_lines)

                except (ValueError, DateParseError) as e:
                    continue

        return records