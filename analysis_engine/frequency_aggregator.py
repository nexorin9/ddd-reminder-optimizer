"""分析引擎 - 提醒频率聚合器"""
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from datetime import date

from data_adapter.models import ReminderRecord, DeptDrugDayAggregate


class FrequencyAggregator:
    """提醒频率聚合器 - 按多维度聚合提醒次数"""

    def __init__(self):
        self.aggregated_data: List[DeptDrugDayAggregate] = []

    def aggregate_by_dept_drug_date(
        self,
        reminder_records: List[ReminderRecord]
    ) -> List[DeptDrugDayAggregate]:
        """按(科室, 药品, 日期)聚合提醒次数

        Args:
            reminder_records: 提醒记录列表

        Returns:
            聚合后的数据列表
        """
        # 按key聚合
        agg_dict: Dict[Tuple[str, str, date], Dict[str, any]] = defaultdict(lambda: {
            'reminder_count': 0,
            'drug_name': ''
        })

        for record in reminder_records:
            key = (record.department, record.drug_code, record.date)
            agg_dict[key]['reminder_count'] += record.reminder_count

        # 转换为输出格式
        result = []
        for (dept, drug_code, record_date), agg_info in agg_dict.items():
            result.append(DeptDrugDayAggregate(
                date=record_date,
                department=dept,
                drug_code=drug_code,
                drug_name=agg_info['drug_name'] or drug_code,
                reminder_count=agg_info['reminder_count'],
                ddd_consumption=0.0  # 提醒数据不包含DDD消耗
            ))

        result.sort(key=lambda x: (x.department, x.drug_code, x.date))
        self.aggregated_data = result
        return result

    def aggregate_by_dept_drug(
        self,
        reminder_records: List[ReminderRecord]
    ) -> Dict[Tuple[str, str], int]:
        """按(科室, 药品)汇总提醒次数（跨日期）

        Args:
            reminder_records: 提醒记录列表

        Returns:
            dict: {(科室, 药品): 总提醒次数}
        """
        agg_dict: Dict[Tuple[str, str], int] = defaultdict(int)

        for record in reminder_records:
            key = (record.department, record.drug_code)
            agg_dict[key] += record.reminder_count

        return dict(agg_dict)

    def aggregate_by_dept(
        self,
        reminder_records: List[ReminderRecord]
    ) -> Dict[str, int]:
        """按科室汇总提醒次数（跨药品）

        Args:
            reminder_records: 提醒记录列表

        Returns:
            dict: {科室: 总提醒次数}
        """
        agg_dict: Dict[str, int] = defaultdict(int)

        for record in reminder_records:
            agg_dict[record.department] += record.reminder_count

        return dict(agg_dict)

    def aggregate_by_drug(
        self,
        reminder_records: List[ReminderRecord]
    ) -> Dict[str, int]:
        """按药品汇总提醒次数（跨科室）

        Args:
            reminder_records: 提醒记录列表

        Returns:
            dict: {药品编码: 总提醒次数}
        """
        agg_dict: Dict[str, int] = defaultdict(int)

        for record in reminder_records:
            agg_dict[record.drug_code] += record.reminder_count

        return dict(agg_dict)

    def aggregate_total(self, reminder_records: List[ReminderRecord]) -> int:
        """汇总总提醒次数

        Args:
            reminder_records: 提醒记录列表

        Returns:
            总提醒次数
        """
        return sum(r.reminder_count for r in reminder_records)

    def get_dept_drug_summary(
        self,
        reminder_records: List[ReminderRecord]
    ) -> List[Dict]:
        """获取科室药品汇总摘要

        Args:
            reminder_records: 提醒记录列表

        Returns:
            汇总列表 [{dept, drug_code, total_reminders, days_count, avg_daily}]
        """
        by_dept_drug = self.aggregate_by_dept_drug(reminder_records)
        by_dept_drug_date = self.aggregate_by_dept_drug_date(reminder_records)

        # 统计天数
        days_count: Dict[Tuple[str, str], int] = defaultdict(int)
        for record in by_dept_drug_date:
            days_count[(record.department, record.drug_code)] += 1

        summary = []
        for (dept, drug_code), total in by_dept_drug.items():
            days = days_count.get((dept, drug_code), 1)
            summary.append({
                'department': dept,
                'drug_code': drug_code,
                'total_reminders': total,
                'days_count': days,
                'avg_daily': round(total / days, 2)
            })

        # 按总提醒次数降序
        summary.sort(key=lambda x: x['total_reminders'], reverse=True)
        return summary