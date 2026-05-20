"""分析引擎 - DDD消耗聚合器"""
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from datetime import date

from data_adapter.models import DDDRecord, DeptDrugDayAggregate


class ConsumptionAggregator:
    """DDD消耗聚合器 - 按多维度聚合DDD消耗量"""

    def __init__(self):
        self.aggregated_data: List[DeptDrugDayAggregate] = []

    def aggregate_by_dept_drug_date(
        self,
        ddd_records: List[DDDRecord]
    ) -> List[DeptDrugDayAggregate]:
        """按(科室, 药品, 日期)聚合DDD消耗量

        Args:
            ddd_records: DDD消耗记录列表

        Returns:
            聚合后的数据列表
        """
        # 按key聚合
        agg_dict: Dict[Tuple[str, str, date], Dict[str, any]] = defaultdict(lambda: {
            'ddd_consumption': 0.0,
            'drug_name': ''
        })

        for record in ddd_records:
            key = (record.department, record.drug_code, record.date)
            agg_dict[key]['ddd_consumption'] += record.consumption
            agg_dict[key]['drug_name'] = record.drug_name

        # 转换为输出格式
        result = []
        for (dept, drug_code, record_date), agg_info in agg_dict.items():
            result.append(DeptDrugDayAggregate(
                date=record_date,
                department=dept,
                drug_code=drug_code,
                drug_name=agg_info['drug_name'] or drug_code,
                reminder_count=0,  # DDD数据不包含提醒
                ddd_consumption=agg_info['ddd_consumption']
            ))

        result.sort(key=lambda x: (x.department, x.drug_code, x.date))
        self.aggregated_data = result
        return result

    def aggregate_by_dept_drug(
        self,
        ddd_records: List[DDDRecord]
    ) -> Dict[Tuple[str, str], float]:
        """按(科室, 药品)汇总DDD消耗量（跨日期）

        Args:
            ddd_records: DDD消耗记录列表

        Returns:
            dict: {(科室, 药品): 总DDD消耗量}
        """
        agg_dict: Dict[Tuple[str, str], float] = defaultdict(float)

        for record in ddd_records:
            key = (record.department, record.drug_code)
            agg_dict[key] += record.consumption

        return dict(agg_dict)

    def aggregate_by_dept(
        self,
        ddd_records: List[DDDRecord]
    ) -> Dict[str, float]:
        """按科室汇总DDD消耗量（跨药品）

        Args:
            ddd_records: DDD消耗记录列表

        Returns:
            dict: {科室: 总DDD消耗量}
        """
        agg_dict: Dict[str, float] = defaultdict(float)

        for record in ddd_records:
            agg_dict[record.department] += record.consumption

        return dict(agg_dict)

    def aggregate_by_drug(
        self,
        ddd_records: List[DDDRecord]
    ) -> Dict[str, float]:
        """按药品汇总DDD消耗量（跨科室）

        Args:
            ddd_records: DDD消耗记录列表

        Returns:
            dict: {药品编码: 总DDD消耗量}
        """
        agg_dict: Dict[str, float] = defaultdict(float)

        for record in ddd_records:
            agg_dict[record.drug_code] += record.consumption

        return dict(agg_dict)

    def aggregate_total(self, ddd_records: List[DDDRecord]) -> float:
        """汇总总DDD消耗量

        Args:
            ddd_records: DDD消耗记录列表

        Returns:
            总DDD消耗量
        """
        return sum(r.consumption for r in ddd_records)

    def get_consumption_density(
        self,
        ddd_records: List[DDDRecord],
        reminder_records_count: int
    ) -> Dict[str, float]:
        """计算消耗密度（DDD消耗量/提醒次数）

        Args:
            ddd_records: DDD消耗记录列表
            reminder_records_count: 提醒记录总数

        Returns:
            dict: {密度指标: 值}
        """
        total_consumption = self.aggregate_total(ddd_records)

        if reminder_records_count == 0:
            return {
                'total_consumption': total_consumption,
                'total_reminders': 0,
                'density': 0.0
            }

        return {
            'total_consumption': total_consumption,
            'total_reminders': reminder_records_count,
            'density': round(total_consumption / reminder_records_count, 2)
        }

    def align_with_reminders(
        self,
        merged_data: List[DeptDrugDayAggregate]
    ) -> List[DeptDrugDayAggregate]:
        """与提醒数据对齐（填充缺失值）

        Args:
            merged_data: 合并后的数据列表

        Returns:
            对齐后的数据列表（确保DDD消耗和提醒次数都有值）
        """
        # 确保所有记录都有明确的值（0而不是None）
        aligned = []
        for record in merged_data:
            aligned.append(DeptDrugDayAggregate(
                date=record.date,
                department=record.department,
                drug_code=record.drug_code,
                drug_name=record.drug_name,
                reminder_count=record.reminder_count or 0,
                ddd_consumption=record.ddd_consumption or 0.0
            ))

        return aligned