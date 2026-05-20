"""分析引擎 - 低效提醒检测器"""
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from data_adapter.models import DeptDrugAggregate


@dataclass
class InefficiencyRecommendation:
    """低效提醒降频建议"""
    department: str
    drug_code: str
    drug_name: str
    current_reminder_count: int
    suggested_frequency: str  # '立即降频', '观察一周', '维持现状'
    reason: str
    expected_impact: str  # 预期效果描述


class InefficiencyDetector:
    """低效提醒检测器 - 基于有效性评分识别低效组合"""

    def __init__(self, threshold: float = 40.0):
        """初始化检测器

        Args:
            threshold: 低效阈值（有效性评分低于此值认为是低效）
        """
        self.threshold = threshold
        self.inefficient_items: List[DeptDrugAggregate] = []
        self.recommendations: List[InefficiencyRecommendation] = []

    def detect_inefficient_combinations(
        self,
        aggregates: List[DeptDrugAggregate]
    ) -> List[DeptDrugAggregate]:
        """识别低效提醒组合

        Args:
            aggregates: 带有效性评分的聚合数据列表

        Returns:
            低效组合列表
        """
        self.inefficient_items = [
            agg for agg in aggregates
            if agg.effectiveness_score < self.threshold
        ]

        # 按评分升序排列（最需要优化的排在前面）
        self.inefficient_items.sort(key=lambda x: x.effectiveness_score)

        return self.inefficient_items

    def generate_recommendations(
        self,
        aggregates: List[DeptDrugAggregate]
    ) -> List[InefficiencyRecommendation]:
        """为低效组合生成降频建议

        Args:
            aggregates: 带有效性评分的聚合数据列表

        Returns:
            降频建议列表
        """
        # 先检测低效
        if not self.inefficient_items:
            self.detect_inefficient_combinations(aggregates)

        self.recommendations = []

        for agg in self.inefficient_items:
            # 计算提醒密度
            density = 0
            if agg.total_ddd_consumption > 0:
                density = agg.total_reminder_count / agg.total_ddd_consumption

            # 判断降频紧急程度
            if agg.effectiveness_score < 20 or density > 1.0:
                suggested_freq = "立即降频"
            elif agg.effectiveness_score < 35:
                suggested_freq = "观察一周"
            else:
                suggested_freq = "维持现状"

            # 生成理由
            if density > 0.5:
                reason = f"提醒密度过高（{density:.2f}次/DDD），提醒效果差"
            elif agg.correlation is None:
                reason = "数据不足，无法判断相关性，建议减少提醒频率"
            elif agg.correlation < 0:
                reason = f"提醒频率与DDD消耗呈负相关（r={agg.correlation:.2f}），提醒可能无意义"
            else:
                reason = f"有效性评分低（{agg.effectiveness_score:.1f}分），需要优化提醒策略"

            # 预期影响
            if suggested_freq == "立即降频":
                expected = f"预计可减少 {int(agg.total_reminder_count * 0.3)}-{int(agg.total_reminder_count * 0.5)} 次无效提醒"
            elif suggested_freq == "观察一周":
                expected = f"观察7天后重新评估，预计可减少 {int(agg.total_reminder_count * 0.1)}-{int(agg.total_reminder_count * 0.2)} 次提醒"
            else:
                expected = "暂时维持现状，下月重新评估"

            self.recommendations.append(InefficiencyRecommendation(
                department=agg.department,
                drug_code=agg.drug_code,
                drug_name=agg.drug_name,
                current_reminder_count=agg.total_reminder_count,
                suggested_frequency=suggested_freq,
                reason=reason,
                expected_impact=expected
            ))

        return self.recommendations

    def get_priority_list(self) -> List[Dict]:
        """获取优先级列表（用于CLI输出）

        Returns:
            按优先级排序的低效组合列表
        """
        if not self.inefficient_items:
            return []

        priority_list = []
        for i, agg in enumerate(self.inefficient_items, 1):
            priority_list.append({
                'rank': i,
                'department': agg.department,
                'drug_name': agg.drug_name,
                'current_reminders': agg.total_reminder_count,
                'effectiveness_score': agg.effectiveness_score,
                'correlation': agg.correlation,
                'suggested_action': self._get_suggested_action(agg)
            })

        return priority_list

    def _get_suggested_action(self, agg: DeptDrugAggregate) -> str:
        """获取建议操作"""
        if agg.effectiveness_score < 20:
            return "立即降频"
        elif agg.effectiveness_score < 35:
            return "观察一周"
        else:
            return "维持现状"

    def get_statistics(self) -> Dict:
        """获取低效检测统计

        Returns:
            统计信息字典
        """
        if not self.inefficient_items:
            return {
                'total_aggregates': 0,
                'inefficient_count': 0,
                'inefficient_rate': '0%',
                'total_reminders_affected': 0
            }

        total_reminders = sum(a.total_reminder_count for a in self.inefficient_items)

        return {
            'inefficient_count': len(self.inefficient_items),
            'total_reminders_affected': total_reminders,
            'avg_score': round(
                sum(a.effectiveness_score for a in self.inefficient_items) / len(self.inefficient_items),
                1
            )
        }