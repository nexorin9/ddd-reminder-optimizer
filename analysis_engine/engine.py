"""分析引擎 - 分析引擎整合"""
import logging
from typing import List, Dict, Tuple, Optional
from datetime import date
from dataclasses import dataclass

from data_adapter.models import DDDRecord, ReminderRecord, DeptDrugAggregate
from analysis_engine.frequency_aggregator import FrequencyAggregator
from analysis_engine.consumption_aggregator import ConsumptionAggregator
from analysis_engine.correlation_calculator import CorrelationCalculator
from analysis_engine.effectiveness_scorer import EffectivenessScorer
from analysis_engine.inefficiency_detector import InefficiencyDetector


@dataclass
class AnalysisResult:
    """分析结果数据类"""
    total_ddd_records: int = 0
    total_reminder_records: int = 0
    total_aggregates: int = 0
    effective_count: int = 0
    inefficient_count: int = 0
    avg_effectiveness_score: float = 0.0
    total_reminders: int = 0
    total_ddd_consumption: float = 0.0
    aggregates: List[DeptDrugAggregate] = None
    inefficient_items: List[DeptDrugAggregate] = None
    recommendations: List = None

    def __post_init__(self):
        if self.aggregates is None:
            self.aggregates = []
        if self.inefficient_items is None:
            self.inefficient_items = []
        if self.recommendations is None:
            self.recommendations = []


class AnalysisEngineError(Exception):
    """分析引擎错误"""
    pass


class AnalysisEngine:
    """分析引擎 - 整合所有分析组件"""

    def __init__(self, config=None):
        """初始化分析引擎

        Args:
            config: 配置对象
        """
        self.logger = logging.getLogger(__name__)
        self.config = config

        # 初始化各组件
        self.frequency_aggregator = FrequencyAggregator()
        self.consumption_aggregator = ConsumptionAggregator()
        self.correlation_calculator = CorrelationCalculator()
        self.effectiveness_scorer = EffectivenessScorer()
        self.inefficiency_detector = InefficiencyDetector()

        # 缓存
        self._cached_result: Optional[AnalysisResult] = None
        self._cached_ddd_records: Optional[List[DDDRecord]] = None
        self._cached_reminder_records: Optional[List[ReminderRecord]] = None

    def analyze(
        self,
        ddd_records: List[DDDRecord],
        reminder_records: List[ReminderRecord],
        use_cache: bool = True
    ) -> AnalysisResult:
        """执行完整分析

        Args:
            ddd_records: DDD消耗记录列表
            reminder_records: 提醒记录列表
            use_cache: 是否使用缓存

        Returns:
            分析结果
        """
        # 检查缓存
        if use_cache and self._cached_result is not None:
            if (self._cached_ddd_records == ddd_records and
                self._cached_reminder_records == reminder_records):
                self.logger.info("使用缓存的分析结果")
                return self._cached_result

        self.logger.info(f"开始分析: DDD记录={len(ddd_records)}条, 提醒记录={len(reminder_records)}条")

        # 步骤1: 聚合提醒频率
        self.logger.info("步骤1: 聚合提醒频率")
        reminder_agg_by_date = self.frequency_aggregator.aggregate_by_dept_drug_date(reminder_records)

        # 步骤2: 聚合DDD消耗
        self.logger.info("步骤2: 聚合DDD消耗")
        ddd_agg_by_date = self.consumption_aggregator.aggregate_by_dept_drug_date(ddd_records)

        # 步骤3: 合并数据（按科室+药品+日期）
        self.logger.info("步骤3: 合并数据")
        from data_adapter.adapter import DataAdapter
        adapter = DataAdapter(self.config)
        merged_data = adapter.merge_data(ddd_records, reminder_records)

        # 步骤4: 按科室药品汇总
        self.logger.info("步骤4: 按科室药品汇总")
        aggregates = adapter.aggregate_by_dept_drug(merged_data)

        # 步骤5: 计算相关系数
        self.logger.info("步骤5: 计算相关系数")
        correlations = self.correlation_calculator.calculate_correlation_from_aggregates(aggregates)

        # 步骤6: 计算有效性评分
        self.logger.info("步骤6: 计算有效性评分")
        aggregates = self.effectiveness_scorer.score_aggregates(aggregates, correlations)

        # 步骤7: 检测低效提醒
        self.logger.info("步骤7: 检测低效提醒")
        inefficient_items = self.inefficiency_detector.detect_inefficient_combinations(aggregates)
        recommendations = self.inefficiency_detector.generate_recommendations(aggregates)

        # 构建结果
        result = AnalysisResult(
            total_ddd_records=len(ddd_records),
            total_reminder_records=len(reminder_records),
            total_aggregates=len(aggregates),
            effective_count=len([a for a in aggregates if a.effectiveness_score >= 60]),
            inefficient_count=len(inefficient_items),
            avg_effectiveness_score=(
                sum(a.effectiveness_score for a in aggregates) / len(aggregates)
                if aggregates else 0
            ),
            total_reminders=sum(a.total_reminder_count for a in aggregates),
            total_ddd_consumption=sum(a.total_ddd_consumption for a in aggregates),
            aggregates=aggregates,
            inefficient_items=inefficient_items,
            recommendations=recommendations
        )

        # 更新缓存
        self._cached_result = result
        self._cached_ddd_records = ddd_records
        self._cached_reminder_records = reminder_records

        self.logger.info(f"分析完成: {result.total_aggregates}个科室药品组合, "
                        f"{result.inefficient_count}个低效组合")

        return result

    def get_top_inefficient(self, n: int = 10) -> List[Dict]:
        """获取Top N低效组合

        Args:
            n: 返回数量

        Returns:
            低效组合列表
        """
        if not self._cached_result:
            return []

        priority_list = self.inefficiency_detector.get_priority_list()
        return priority_list[:n]

    def get_summary(self) -> Dict:
        """获取分析摘要

        Returns:
            摘要字典
        """
        if not self._cached_result:
            return {}

        r = self._cached_result
        return {
            'total_dept_drug_combinations': r.total_aggregates,
            'effective_combinations': r.effective_count,
            'ineffective_combinations': r.inefficient_count,
            'avg_effectiveness_score': r.avg_effectiveness_score,
            'total_reminders': r.total_reminders,
            'total_ddd_consumption': r.total_ddd_consumption,
            'inefficiency_rate': (
                f"{r.inefficient_count / r.total_aggregates * 100:.1f}%"
                if r.total_aggregates > 0 else "0%"
            )
        }

    def clear_cache(self):
        """清除缓存"""
        self._cached_result = None
        self._cached_ddd_records = None
        self._cached_reminder_records = None
        self.logger.info("缓存已清除")