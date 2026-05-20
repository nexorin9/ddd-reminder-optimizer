"""报告生成器 - 结果导出器"""
import json
import csv
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path

from data_adapter.models import DeptDrugAggregate
from analysis_engine.inefficiency_detector import InefficiencyRecommendation
from report_generator.suggestion_generator import Suggestion


class ResultExporter:
    """结果导出器 - 支持JSON/CSV/Excel导出"""

    def __init__(self, output_dir: str = "."):
        """初始化导出器

        Args:
            output_dir: 输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_to_json(
        self,
        data: Dict,
        filename: Optional[str] = None
    ) -> str:
        """导出为JSON格式

        Args:
            data: 要导出的数据
            filename: 文件名（如果为None则自动生成）

        Returns:
            保存的文件路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ddd_analysis_{timestamp}.json"

        output_path = self.output_dir / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

        return str(output_path)

    def export_inefficient_list_to_csv(
        self,
        recommendations: List[InefficiencyRecommendation],
        filename: Optional[str] = None
    ) -> str:
        """导出低效提醒清单为CSV

        Args:
            recommendations: 低效提醒建议列表
            filename: 文件名

        Returns:
            保存的文件路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"inefficient_list_{timestamp}.csv"

        output_path = self.output_dir / filename

        with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            # 写入表头
            writer.writerow([
                '科室', '药品编码', '药品名称', '当前提醒次数',
                '建议频率', '原因', '预期影响'
            ])
            # 写入数据
            for rec in recommendations:
                writer.writerow([
                    rec.department,
                    rec.drug_code,
                    rec.drug_name,
                    rec.current_reminder_count,
                    rec.suggested_frequency,
                    rec.reason,
                    rec.expected_impact
                ])

        return str(output_path)

    def export_effectiveness_to_csv(
        self,
        aggregates: List[DeptDrugAggregate],
        filename: Optional[str] = None
    ) -> str:
        """导出有效性评分表为CSV

        Args:
            aggregates: 聚合数据列表
            filename: 文件名

        Returns:
            保存的文件路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"effectiveness_scores_{timestamp}.csv"

        output_path = self.output_dir / filename

        with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            # 写入表头
            writer.writerow([
                '科室', '药品编码', '药品名称', '总提醒次数',
                '总DDD消耗', '相关系数', '有效性评分', '等级'
            ])
            # 写入数据
            for agg in aggregates:
                level = self._get_level(agg.effectiveness_score)
                correlation_str = f"{agg.correlation:.3f}" if agg.correlation is not None else "N/A"
                writer.writerow([
                    agg.department,
                    agg.drug_code,
                    agg.drug_name,
                    agg.total_reminder_count,
                    f"{agg.total_ddd_consumption:.2f}",
                    correlation_str,
                    f"{agg.effectiveness_score:.1f}",
                    level
                ])

        return str(output_path)

    def export_suggestions_to_csv(
        self,
        suggestions: List[Suggestion],
        filename: Optional[str] = None
    ) -> str:
        """导出降频建议为CSV

        Args:
            suggestions: 降频建议列表
            filename: 文件名

        Returns:
            保存的文件路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"suggestions_{timestamp}.csv"

        output_path = self.output_dir / filename

        with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            # 写入表头
            writer.writerow([
                '科室', '药品编码', '药品名称', '当前频率',
                '建议频率', '优先级', '原因', '预期效果'
            ])
            # 写入数据
            for sug in suggestions:
                writer.writerow([
                    sug.department,
                    sug.drug_code,
                    sug.drug_name,
                    sug.current_frequency,
                    sug.suggested_frequency,
                    sug.priority,
                    sug.reason,
                    sug.expected_effect
                ])

        return str(output_path)

    def export_full_report(
        self,
        analysis_result: Dict,
        recommendations: List[InefficiencyRecommendation],
        aggregates: List[DeptDrugAggregate],
        suggestions: List[Suggestion]
    ) -> Dict[str, str]:
        """导出完整报告（包含所有维度）

        Args:
            analysis_result: 分析结果
            recommendations: 低效建议
            aggregates: 有效性评分
            suggestions: 降频建议

        Returns:
            dict: 各文件的路径
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 导出JSON完整报告
        json_data = {
            'analysis_summary': analysis_result,
            'recommendations': [
                {
                    'department': r.department,
                    'drug_code': r.drug_code,
                    'drug_name': r.drug_name,
                    'current_reminder_count': r.current_reminder_count,
                    'suggested_frequency': r.suggested_frequency,
                    'reason': r.reason,
                    'expected_impact': r.expected_impact
                }
                for r in recommendations
            ]
        }
        json_path = self.export_to_json(json_data, f"full_report_{timestamp}.json")

        # 导出各CSV
        csv_inefficient = self.export_inefficient_list_to_csv(
            recommendations, f"inefficient_list_{timestamp}.csv"
        )
        csv_effectiveness = self.export_effectiveness_to_csv(
            aggregates, f"effectiveness_{timestamp}.csv"
        )
        csv_suggestions = self.export_suggestions_to_csv(
            suggestions, f"suggestions_{timestamp}.csv"
        )

        return {
            'json': json_path,
            'csv_inefficient': csv_inefficient,
            'csv_effectiveness': csv_effectiveness,
            'csv_suggestions': csv_suggestions
        }

    def _get_level(self, score: float) -> str:
        """获取评分等级"""
        if score >= 80:
            return "高效"
        elif score >= 60:
            return "中等"
        elif score >= 40:
            return "低效"
        else:
            return "极低效"