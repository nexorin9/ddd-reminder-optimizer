"""数据适配层 - 数据模型模块"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List


@dataclass
class DDDRecord:
    """DDD消耗记录"""
    date: date
    department: str  # 科室名称
    drug_code: str   # 药品编码
    drug_name: str   # 药品名称
    ddd_value: float  # DDD值（限定日剂量）
    consumption: float  # 实际消耗量

    def validate(self) -> List[str]:
        """验证数据完整性，返回错误信息列表"""
        errors = []
        if not self.department:
            errors.append("科室名称不能为空")
        if not self.drug_code:
            errors.append("药品编码不能为空")
        if self.ddd_value <= 0:
            errors.append(f"DDD值必须大于0，当前值: {self.ddd_value}")
        if self.consumption < 0:
            errors.append(f"消耗量不能为负数，当前值: {self.consumption}")
        return errors


@dataclass
class ReminderRecord:
    """抗菌药物提醒记录"""
    date: date
    department: str  # 科室名称
    drug_code: str   # 药品编码
    reminder_type: str  # 提醒类型（如：剂量提醒、频次提醒、过敏提醒等）
    reminder_count: int  # 提醒次数

    def validate(self) -> List[str]:
        """验证数据完整性，返回错误信息列表"""
        errors = []
        if not self.department:
            errors.append("科室名称不能为空")
        if not self.drug_code:
            errors.append("药品编码不能为空")
        if self.reminder_count < 0:
            errors.append(f"提醒次数不能为负数，当前值: {self.reminder_count}")
        return errors


@dataclass
class DeptDrugAggregate:
    """科室药品聚合数据（用于分析）"""
    department: str      # 科室名称
    drug_code: str       # 药品编码
    drug_name: str       # 药品名称
    total_reminder_count: int = 0       # 总提醒次数
    total_ddd_consumption: float = 0.0  # 总DDD消耗量
    correlation: Optional[float] = None  # Pearson相关系数
    effectiveness_score: float = 0.0     # 有效性评分（0-100）

    @property
    def avg_daily_reminder(self) -> float:
        """日均提醒次数（需要结合日期范围计算）"""
        return 0.0  # 需要外部提供天数信息

    def __repr__(self):
        return (f"DeptDrugAggregate(dept={self.department}, drug={self.drug_name}, "
                f"reminders={self.total_reminder_count}, consumption={self.total_ddd_consumption:.2f}, "
                f"correlation={self.correlation}, score={self.effectiveness_score:.1f})")


@dataclass
class DeptDrugDayAggregate:
    """科室药品每日聚合数据（用于时间序列分析）"""
    date: date
    department: str
    drug_code: str
    drug_name: str
    reminder_count: int = 0
    ddd_consumption: float = 0.0

    def __repr__(self):
        return (f"DeptDrugDayAggregate({self.date}, {self.department}, {self.drug_name}, "
                f"reminders={self.reminder_count}, consumption={self.ddd_consumption:.2f})")