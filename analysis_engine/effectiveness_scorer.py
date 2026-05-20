"""分析引擎 - 提醒有效性评分器"""
from typing import List, Dict, Tuple, Optional

from data_adapter.models import DeptDrugAggregate


class EffectivenessScorer:
    """提醒有效性评分器 - 综合多维度评分"""

    # 评分权重
    CORRELATION_WEIGHT = 0.4
    REMINDER_DENSITY_WEIGHT = 0.3
    DDD_CONSUMPTION_WEIGHT = 0.3

    # 相关系数评分映射
    CORRELATION_THRESHOLDS = {
        'high': 0.7,
        'medium': 0.4
    }

    def __init__(self, inefficiency_threshold: float = 40.0):
        """初始化评分器

        Args:
            inefficiency_threshold: 低效阈值，评分低于此值认为是低效
        """
        self.inefficiency_threshold = inefficiency_threshold

    def score_correlation(self, correlation: Optional[float]) -> float:
        """评分相关系数（0-100）

        Args:
            correlation: Pearson相关系数

        Returns:
            评分（0-100）
        """
        if correlation is None:
            return 50  # 数据不足时给中间分

        if correlation >= self.CORRELATION_THRESHOLDS['high']:
            return 100
        elif correlation >= self.CORRELATION_THRESHOLDS['medium']:
            return 70
        else:
            return 40

    def score_reminder_density(
        self,
        reminder_count: int,
        ddd_consumption: float
    ) -> float:
        """评分提醒密度（0-100）

        提醒密度 = 提醒次数 / DDD消耗
        高密度（提醒多但消耗少）= 低分
        低密度（提醒少但消耗多）= 高分

        Args:
            reminder_count: 总提醒次数
            ddd_consumption: 总DDD消耗

        Returns:
            评分（0-100）
        """
        if ddd_consumption <= 0:
            if reminder_count > 0:
                return 20  # 有提醒但无消耗，低分
            return 50  # 无提醒也无消耗，中间分

        density = reminder_count / ddd_consumption

        # 密度评分：密度越低分数越高
        # 假设合理密度约为 0.1（每10个DDD有1次提醒）
        if density <= 0.05:
            return 100  # 非常高效
        elif density <= 0.1:
            return 80   # 高效
        elif density <= 0.2:
            return 60   # 中等
        elif density <= 0.5:
            return 40   # 偏低效
        else:
            return 20   # 非常低效

    def score_ddd_consumption(self, ddd_consumption: float) -> float:
        """评分DDD消耗量（0-100）

        消耗量越高说明药品使用越广泛，评分参考其相对量

        Args:
            ddd_consumption: 总DDD消耗

        Returns:
            评分（0-100）
        """
        if ddd_consumption <= 0:
            return 0

        # 使用对数刻度，消耗量越大分数越高
        import math
        log_consumption = math.log10(ddd_consumption + 1)

        # 归一化：假设最大消耗为10000DDD，对应100分
        max_log = math.log10(10001)
        normalized = log_consumption / max_log

        return min(normalized * 100, 100)

    def calculate_effectiveness_score(
        self,
        correlation: Optional[float],
        reminder_count: int,
        ddd_consumption: float
    ) -> float:
        """计算综合有效性评分（0-100）

        综合相关系数、提醒密度、DDD消耗三个维度

        Args:
            correlation: 相关系数
            reminder_count: 总提醒次数
            ddd_consumption: 总DDD消耗

        Returns:
            综合评分（0-100）
        """
        corr_score = self.score_correlation(correlation)
        density_score = self.score_reminder_density(reminder_count, ddd_consumption)
        consumption_score = self.score_ddd_consumption(ddd_consumption)

        # 加权平均
        total_score = (
            corr_score * self.CORRELATION_WEIGHT +
            density_score * self.REMINDER_DENSITY_WEIGHT +
            consumption_score * self.DDD_CONSUMPTION_WEIGHT
        )

        return round(total_score, 1)

    def score_aggregates(
        self,
        aggregates: List[DeptDrugAggregate],
        correlations: Dict[Tuple[str, str], Optional[float]]
    ) -> List[DeptDrugAggregate]:
        """为所有聚合数据计算有效性评分

        Args:
            aggregates: 聚合数据列表
            correlations: 相关系数字典

        Returns:
            更新后的聚合数据列表（包含effectiveness_score）
        """
        for agg in aggregates:
            key = (agg.department, agg.drug_code)
            correlation = correlations.get(key)

            agg.effectiveness_score = self.calculate_effectiveness_score(
                correlation=correlation,
                reminder_count=agg.total_reminder_count,
                ddd_consumption=agg.total_ddd_consumption
            )

            # 同时更新相关系数
            agg.correlation = correlation

        return aggregates

    def get_score_level(self, score: float) -> str:
        """获取评分等级

        Args:
            score: 有效性评分

        Returns:
            '高效' (>=80), '中等' (>=60), '低效' (>=40), '极低效' (<40)
        """
        if score >= 80:
            return '高效'
        elif score >= 60:
            return '中等'
        elif score >= 40:
            return '低效'
        else:
            return '极低效'

    def is_inefficient(self, score: float) -> bool:
        """判断是否低效

        Args:
            score: 有效性评分

        Returns:
            True if score < threshold
        """
        return score < self.inefficiency_threshold