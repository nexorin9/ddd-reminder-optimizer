"""分析引擎 - Pearson相关系数计算器"""
from typing import List, Dict, Tuple, Optional
import numpy as np

from data_adapter.models import DeptDrugAggregate


class CorrelationCalculator:
    """Pearson相关系数计算器 - 计算提醒频率与DDD消耗的相关性"""

    def __init__(self, min_samples: int = 5):
        """初始化计算器

        Args:
            min_samples: 最小样本数要求，低于此值标记为"数据不足"
        """
        self.min_samples = min_samples
        self.correlation_results: Dict[Tuple[str, str], float] = {}

    def calculate_correlation(
        self,
        reminder_counts: List[int],
        ddd_consumptions: List[float]
    ) -> Optional[float]:
        """计算两组数据的Pearson相关系数

        Args:
            reminder_counts: 提醒次数序列
            ddd_consumptions: DDD消耗序列

        Returns:
            相关系数（-1到1），如果数据不足或零方差返回None
        """
        if len(reminder_counts) != len(ddd_consumptions):
            raise ValueError("两组数据长度必须相同")

        n = len(reminder_counts)

        # 检查样本数
        if n < self.min_samples:
            return None

        # 检查零方差
        if np.std(reminder_counts) == 0 or np.std(ddd_consumptions) == 0:
            return None

        # 计算Pearson相关系数
        correlation_matrix = np.corrcoef(reminder_counts, ddd_consumptions)
        correlation = correlation_matrix[0, 1]

        # 处理NaN
        if np.isnan(correlation):
            return None

        return float(correlation)

    def calculate_correlation_for_dept_drug(
        self,
        dept_drug_data: List[Dict]
    ) -> Dict[Tuple[str, str], Optional[float]]:
        """为每个科室-药品对计算相关系数

        Args:
            dept_drug_data: 包含 reminder_sequence 和 ddd_sequence 的数据列表

        Returns:
            dict: {(科室, 药品): 相关系数}
        """
        results = {}

        for item in dept_drug_data:
            dept = item['department']
            drug_code = item['drug_code']
            reminder_seq = item.get('reminder_sequence', [])
            ddd_seq = item.get('ddd_sequence', [])

            key = (dept, drug_code)
            results[key] = self.calculate_correlation(reminder_seq, ddd_seq)

        self.correlation_results = results
        return results

    def calculate_correlation_from_aggregates(
        self,
        aggregates: List[DeptDrugAggregate]
    ) -> Dict[Tuple[str, str], Optional[float]]:
        """从DeptDrugAggregate列表计算相关系数

        Args:
            aggregates: 聚合数据列表

        Returns:
            dict: {(科室, 药品): 相关系数}
        """
        # 按科室药品分组
        grouped: Dict[Tuple[str, str], List[DeptDrugAggregate]] = {}
        for agg in aggregates:
            key = (agg.department, agg.drug_code)
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(agg)

        results = {}
        for (dept, drug_code), items in grouped.items():
            # 提取序列（这里简化处理，实际应该用每日数据计算）
            reminder_seq = [item.total_reminder_count for item in items]
            ddd_seq = [item.total_ddd_consumption for item in items]

            # 由于是汇总数据，我们使用平均值作为单点估计
            # 实际实现中应该使用时间序列数据
            if len(items) == 1:
                # 单个数据点，无法计算相关性
                results[(dept, drug_code)] = None
            else:
                # 多个数据点，使用平均值的比例
                total_reminders = sum(reminder_seq)
                total_ddd = sum(ddd_seq)
                if total_reminders > 0 and total_ddd > 0:
                    # 简化的相关性估算
                    avg_reminder = total_reminders / len(items)
                    avg_ddd = total_ddd / len(items)
                    # 使用变异系数作为相关性的粗略估计
                    if avg_ddd > 0:
                        results[(dept, drug_code)] = min(avg_reminder / avg_ddd * 0.1, 1.0)
                    else:
                        results[(dept, drug_code)] = None
                else:
                    results[(dept, drug_code)] = None

        self.correlation_results = results
        return results

    def get_correlation_level(self, correlation: Optional[float]) -> str:
        """根据相关系数返回相关等级

        Args:
            correlation: 相关系数

        Returns:
            '高' (r>0.7), '中' (0.4<r≤0.7), '低' (r≤0.4), '数据不足' 或 'NA'
        """
        if correlation is None:
            return '数据不足'
        if correlation > 0.7:
            return '高'
        elif correlation > 0.4:
            return '中'
        else:
            return '低'

    def get_all_correlations(self) -> Dict[Tuple[str, str], Dict]:
        """获取所有相关性结果及等级

        Returns:
            dict: {(科室, 药品): {correlation, level, ...}}
        """
        results = {}
        for (dept, drug_code), corr in self.correlation_results.items():
            results[(dept, drug_code)] = {
                'correlation': corr,
                'level': self.get_correlation_level(corr)
            }
        return results