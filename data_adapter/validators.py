"""数据适配层 - 数据验证器模块"""
from datetime import date, datetime
from typing import List, Optional, Tuple

from data_adapter.models import DDDRecord, ReminderRecord, DeptDrugDayAggregate


class ValidationError(Exception):
    """验证错误"""
    pass


class DateRangeValidator:
    """日期范围验证器"""

    def __init__(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        self.start_date = start_date
        self.end_date = end_date

    def validate(self, record_date: date) -> Tuple[bool, str]:
        """验证日期是否在范围内"""
        if self.start_date and record_date < self.start_date:
            return False, f"日期 {record_date} 早于起始日期 {self.start_date}"
        if self.end_date and record_date > self.end_date:
            return False, f"日期 {record_date} 晚于结束日期 {self.end_date}"
        return True, ""

    def filter_records(self, records: List[DDDRecord]) -> List[DDDRecord]:
        """过滤出在日期范围内的记录"""
        return [r for r in records if self.validate(r.date)[0]]


class RequiredFieldValidator:
    """必填字段验证器"""

    def __init__(self, required_fields: List[str]):
        self.required_fields = required_fields

    def validate_ddd_record(self, record: DDDRecord) -> List[str]:
        """验证DDD记录的必填字段"""
        errors = []
        if not record.department:
            errors.append("科室名称不能为空")
        if not record.drug_code:
            errors.append("药品编码不能为空")
        if not record.drug_name:
            errors.append("药品名称不能为空")
        return errors

    def validate_reminder_record(self, record: ReminderRecord) -> List[str]:
        """验证提醒记录的必填字段"""
        errors = []
        if not record.department:
            errors.append("科室名称不能为空")
        if not record.drug_code:
            errors.append("药品编码不能为空")
        return errors


class RangeValidator:
    """数值范围验证器"""

    def __init__(
        self,
        ddd_min: float = 0,
        ddd_max: float = float('inf'),
        consumption_min: float = 0,
        consumption_max: float = float('inf'),
        reminder_min: int = 0,
        reminder_max: int = float('inf')
    ):
        self.ddd_min = ddd_min
        self.ddd_max = ddd_max
        self.consumption_min = consumption_min
        self.consumption_max = consumption_max
        self.reminder_min = reminder_min
        self.reminder_max = reminder_max

    def validate_ddd_record(self, record: DDDRecord) -> List[str]:
        """验证DDD记录的数值范围"""
        errors = []

        if record.ddd_value <= 0:
            errors.append(f"DDD值必须大于0，当前值: {record.ddd_value}")
        elif record.ddd_value < self.ddd_min or record.ddd_value > self.ddd_max:
            errors.append(f"DDD值超出合理范围 [{self.ddd_min}, {self.ddd_max}]，当前值: {record.ddd_value}")

        if record.consumption < 0:
            errors.append(f"消耗量不能为负数，当前值: {record.consumption}")
        elif record.consumption > self.consumption_max:
            errors.append(f"消耗量超出合理范围 [0, {self.consumption_max}]，当前值: {record.consumption}")

        return errors

    def validate_reminder_count(self, reminder_count: int) -> List[str]:
        """验证提醒次数"""
        errors = []

        if reminder_count < self.reminder_min:
            errors.append(f"提醒次数不能小于 {self.reminder_min}，当前值: {reminder_count}")
        if reminder_count > self.reminder_max:
            errors.append(f"提醒次数超出合理范围 [{self.reminder_min}, {self.reminder_max}]，当前值: {reminder_count}")

        return errors


class OutlierDetector:
    """异常值检测器"""

    def __init__(self, z_threshold: float = 3.0):
        self.z_threshold = z_threshold

    def detect_ddd_outliers(
        self,
        records: List[DDDRecord]
    ) -> List[Tuple[DDDRecord, str]]:
        """检测DDD消耗异常值（使用Z-score方法）"""
        if len(records) < 3:
            return []

        # 计算消耗量的均值和标准差
        consumptions = [r.consumption for r in records]
        mean_consumption = sum(consumptions) / len(consumptions)
        variance = sum((c - mean_consumption) ** 2 for c in consumptions) / len(consumptions)
        std_dev = variance ** 0.5

        if std_dev == 0:
            return []  # 所有值相同，无异常

        outliers = []
        for record in records:
            z_score = abs((record.consumption - mean_consumption) / std_dev)
            if z_score > self.z_threshold:
                outliers.append((record, f"Z-score={z_score:.2f} 超出阈值 {self.z_threshold}"))

        return outliers

    def detect_future_dates(
        self,
        records: List[DDDRecord]
    ) -> List[Tuple[DDDRecord, str]]:
        """检测未来日期"""
        today = date.today()
        future_records = []

        for record in records:
            if record.date > today:
                future_records.append((record, f"日期 {record.date} 在未来"))

        return future_records


class CompositeValidator:
    """组合验证器"""

    def __init__(
        self,
        date_range: Optional[DateRangeValidator] = None,
        required_field: Optional[RequiredFieldValidator] = None,
        range_validator: Optional[RangeValidator] = None,
        outlier_detector: Optional[OutlierDetector] = None
    ):
        self.date_range = date_range
        self.required_field = required_field
        self.range_validator = range_validator
        self.outlier_detector = outlier_detector

    def validate_ddd_record(self, record: DDDRecord) -> List[str]:
        """组合验证DDD记录"""
        errors = []

        if self.required_field:
            errors.extend(self.required_field.validate_ddd_record(record))

        if self.range_validator:
            errors.extend(self.range_validator.validate_ddd_record(record))

        if self.date_range:
            valid, msg = self.date_range.validate(record.date)
            if not valid:
                errors.append(msg)

        return errors

    def validate_reminder_record(self, record: ReminderRecord) -> List[str]:
        """组合验证提醒记录"""
        errors = []

        if self.required_field:
            errors.extend(self.required_field.validate_reminder_record(record))

        if self.range_validator and self.range_validator.reminder_min >= 0:
            errors.extend(self.range_validator.validate_reminder_count(record.reminder_count))

        return errors

    def validate_batch_ddd(
        self,
        records: List[DDDRecord]
    ) -> Tuple[List[DDDRecord], List[Tuple[DDDRecord, List[str]]]]:
        """批量验证DDD记录，返回有效记录和无效记录及错误"""
        valid_records = []
        invalid_records = []

        for record in records:
            errors = self.validate_ddd_record(record)
            if errors:
                invalid_records.append((record, errors))
            else:
                valid_records.append(record)

        return valid_records, invalid_records