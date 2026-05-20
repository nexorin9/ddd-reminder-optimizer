"""数据适配层 - 数据适配器整合模块"""
import logging
from typing import List, Optional, Tuple, Dict
from datetime import date

from data_adapter.config import Config, load_config
from data_adapter.csv_reader import DDDCsvReader, ReminderCsvReader, CSVReadError
from data_adapter.validators import (
    DateRangeValidator, RequiredFieldValidator, RangeValidator,
    CompositeValidator, OutlierDetector
)
from data_adapter.normalizer import DataNormalizer
from data_adapter.models import (
    DDDRecord, ReminderRecord, DeptDrugDayAggregate, DeptDrugAggregate
)


class DataAdapterError(Exception):
    """数据适配器错误"""
    pass


class DataAdapter:
    """数据适配器 - 整合所有数据适配组件"""

    def __init__(self, config: Optional[Config] = None):
        """初始化数据适配器

        Args:
            config: 配置对象，如果为None则使用默认配置
        """
        self.config = config or load_config()
        self.logger = logging.getLogger(__name__)

        # 初始化各个组件
        self.ddd_csv_reader = DDDCsvReader(
            encoding=self.config.data_format.csv_encoding,
            date_formats=self.config.data_format.date_formats
        )
        self.reminder_csv_reader = ReminderCsvReader(
            encoding=self.config.data_format.csv_encoding,
            date_formats=self.config.data_format.date_formats
        )

        # 初始化验证器
        self.validator = CompositeValidator(
            required_field=RequiredFieldValidator(['department', 'drug_code']),
            range_validator=RangeValidator()
        )

        # 初始化标准化器
        self.normalizer = DataNormalizer()

        # 错误日志
        self.errors: List[str] = []

    def load_ddd_data(
        self,
        file_path: Optional[str] = None,
        progress_callback=None
    ) -> Tuple[List[DDDRecord], List[str]]:
        """加载DDD消耗数据

        Args:
            file_path: CSV文件路径，如果为None使用配置中的默认路径
            progress_callback: 进度回调函数

        Returns:
            (有效记录列表, 错误信息列表)
        """
        if file_path is None:
            file_path = self.config.data_paths.ddd_consumption_csv

        self.logger.info(f"加载DDD消耗数据: {file_path}")

        try:
            records = self.ddd_csv_reader.read(file_path, progress_callback)
            self.logger.info(f"读取到 {len(records)} 条原始记录")

            # 标准化
            normalized_records = self.normalizer.normalize_ddd_records(records)
            self.logger.info(f"标准化后 {len(normalized_records)} 条记录")

            # 验证
            valid_records, invalid_records = self.validator.validate_batch_ddd(normalized_records)
            self.logger.info(f"验证通过 {len(valid_records)} 条")

            # 记录错误
            errors = []
            for record, err_list in invalid_records:
                errors.append(f"DDD记录验证失败 {record.drug_code}: {err_list}")

            return valid_records, errors

        except CSVReadError as e:
            self.logger.error(f"CSV读取错误: {e}")
            raise DataAdapterError(f"无法读取DDD数据文件: {e}")

    def load_reminder_data(
        self,
        file_path: Optional[str] = None,
        progress_callback=None
    ) -> Tuple[List[ReminderRecord], List[str]]:
        """加载提醒数据

        Args:
            file_path: CSV文件路径，如果为None使用配置中的默认路径
            progress_callback: 进度回调函数

        Returns:
            (有效记录列表, 错误信息列表)
        """
        if file_path is None:
            file_path = self.config.data_paths.reminder_log_csv

        self.logger.info(f"加载提醒数据: {file_path}")

        try:
            records = self.reminder_csv_reader.read(file_path, progress_callback)
            self.logger.info(f"读取到 {len(records)} 条原始记录")

            # 标准化
            normalized_records = self.normalizer.normalize_reminder_records(records)
            self.logger.info(f"标准化后 {len(normalized_records)} 条记录")

            # 验证
            errors = []
            valid_records = []

            for record in normalized_records:
                err_list = self.validator.validate_reminder_record(record)
                if err_list:
                    errors.append(f"提醒记录验证失败 {record.drug_code}: {err_list}")
                else:
                    valid_records.append(record)

            self.logger.info(f"验证通过 {len(valid_records)} 条")

            return valid_records, errors

        except CSVReadError as e:
            self.logger.error(f"CSV读取错误: {e}")
            raise DataAdapterError(f"无法读取提醒数据文件: {e}")

    def merge_data(
        self,
        ddd_records: List[DDDRecord],
        reminder_records: List[ReminderRecord]
    ) -> List[DeptDrugDayAggregate]:
        """合并DDD数据和提醒数据

        按(科室, 药品, 日期)对齐数据

        Args:
            ddd_records: DDD消耗记录列表
            reminder_records: 提醒记录列表

        Returns:
            对齐后的每日聚合数据列表
        """
        self.logger.info(f"合并数据: DDD={len(ddd_records)}条, 提醒={len(reminder_records)}条")

        # 创建DDD lookup: (科室, 药品, 日期) -> DDD消耗
        ddd_lookup: Dict[Tuple[str, str, date], float] = {}
        for record in ddd_records:
            key = (record.department, record.drug_code, record.date)
            ddd_lookup[key] = record.consumption

        # 创建提醒lookup: (科室, 药品, 日期) -> 提醒次数
        reminder_lookup: Dict[Tuple[str, str, date], int] = {}
        for record in reminder_records:
            key = (record.department, record.drug_code, record.date)
            reminder_lookup[key] = reminder_lookup.get(key, 0) + record.reminder_count

        # 合并
        all_keys = set(ddd_lookup.keys()) | set(reminder_lookup.keys())

        merged_data: List[DeptDrugDayAggregate] = []
        for key in all_keys:
            dept, drug_code, record_date = key
            ddd_consumption = ddd_lookup.get(key, 0.0)
            reminder_count = reminder_lookup.get(key, 0)

            # 尝试获取药品名称（从DDD记录）
            drug_name = drug_code
            for record in ddd_records:
                if record.drug_code == drug_code:
                    drug_name = record.drug_name
                    break

            merged_data.append(DeptDrugDayAggregate(
                date=record_date,
                department=dept,
                drug_code=drug_code,
                drug_name=drug_name,
                reminder_count=reminder_count,
                ddd_consumption=ddd_consumption
            ))

        # 按日期排序
        merged_data.sort(key=lambda x: x.date)

        self.logger.info(f"合并完成，共 {len(merged_data)} 条汇总记录")

        return merged_data

    def aggregate_by_dept_drug(
        self,
        merged_data: List[DeptDrugDayAggregate]
    ) -> List[DeptDrugAggregate]:
        """按科室+药品聚合数据

        Args:
            merged_data: 合并后的每日数据

        Returns:
            按科室+药品聚合的数据列表
        """
        agg_lookup: Dict[Tuple[str, str], DeptDrugAggregate] = {}

        for record in merged_data:
            key = (record.department, record.drug_code)

            if key not in agg_lookup:
                agg_lookup[key] = DeptDrugAggregate(
                    department=record.department,
                    drug_code=record.drug_code,
                    drug_name=record.drug_name,
                    total_reminder_count=0,
                    total_ddd_consumption=0.0
                )

            agg_lookup[key].total_reminder_count += record.reminder_count
            agg_lookup[key].total_ddd_consumption += record.ddd_consumption

        return list(agg_lookup.values())

    def get_error_summary(self) -> str:
        """获取错误汇总"""
        if not self.errors:
            return "无错误"
        return f"共 {len(self.errors)} 个错误:\n" + "\n".join(self.errors[:10])