"""报告生成器 - 降频建议生成器"""
from typing import List, Dict
from dataclasses import dataclass

from data_adapter.models import DeptDrugAggregate
from analysis_engine.inefficiency_detector import InefficiencyRecommendation


@dataclass
class Suggestion:
    """降频建议"""
    department: str
    drug_code: str
    drug_name: str
    current_frequency: str
    suggested_frequency: str
    priority: str  # '高', '中', '低'
    reason: str
    expected_effect: str


class SuggestionGenerator:
    """降频建议生成器"""

    def __init__(self):
        self.suggestions: List[Suggestion] = []

    def generate_suggestions(
        self,
        recommendations: List[InefficiencyRecommendation]
    ) -> List[Suggestion]:
        """从低效检测结果生成降频建议

        Args:
            recommendations: 低效提醒建议列表

        Returns:
            降频建议列表
        """
        self.suggestions = []

        for rec in recommendations:
            priority = self._calculate_priority(rec)

            current_freq = self._describe_frequency(rec.current_reminder_count)

            suggested_freq = rec.suggested_frequency

            expected_effect = self._estimate_effect(rec)

            suggestion = Suggestion(
                department=rec.department,
                drug_code=rec.drug_code,
                drug_name=rec.drug_name,
                current_frequency=current_freq,
                suggested_frequency=suggested_freq,
                priority=priority,
                reason=rec.reason,
                expected_effect=expected_effect
            )

            self.suggestions.append(suggestion)

        # 按优先级排序
        priority_order = {'高': 0, '中': 1, '低': 2}
        self.suggestions.sort(key=lambda x: priority_order.get(x.priority, 1))

        return self.suggestions

    def _calculate_priority(self, rec: InefficiencyRecommendation) -> str:
        """计算优先级"""
        if rec.suggested_frequency == "立即降频":
            return "高"
        elif rec.suggested_frequency == "观察一周":
            return "中"
        else:
            return "低"

    def _describe_frequency(self, reminder_count: int) -> str:
        """描述提醒频率等级"""
        if reminder_count > 500:
            return "频繁"
        elif reminder_count > 200:
            return "较多"
        elif reminder_count > 50:
            return "中等"
        else:
            return "较少"

    def _estimate_effect(self, rec: InefficiencyRecommendation) -> str:
        """估算预期效果"""
        if rec.suggested_frequency == "立即降频":
            reduction = int(rec.current_reminder_count * 0.4)
            return f"预计减少 {reduction} 次/月无效提醒，降低提醒疲劳"
        elif rec.suggested_frequency == "观察一周":
            reduction = int(rec.current_reminder_count * 0.15)
            return f"观察期后预计减少 {reduction} 次/月提醒"
        else:
            return "维持当前频率，下月重新评估"

    def get_suggestions_by_dept(self) -> Dict[str, List[Suggestion]]:
        """按科室分组获取建议

        Returns:
            dict: {科室: [建议列表]}
        """
        grouped = {}
        for sug in self.suggestions:
            if sug.department not in grouped:
                grouped[sug.department] = []
            grouped[sug.department].append(sug)
        return grouped

    def get_high_priority_count(self) -> int:
        """获取高优先级建议数"""
        return len([s for s in self.suggestions if s.priority == '高'])

    def format_suggestion_report(self) -> str:
        """格式化建议报告（用于导出）

        Returns:
            格式化的建议报告文本
        """
        lines = ["=" * 60, "降频优化建议报告", "=" * 60, ""]

        for sug in self.suggestions:
            lines.append(f"[{sug.priority}优先级] {sug.department} - {sug.drug_name}")
            lines.append(f"  当前频率: {sug.current_frequency} ({sug.current_frequency}次)")
            lines.append(f"  建议操作: {sug.suggested_frequency}")
            lines.append(f"  原因: {sug.reason}")
            lines.append(f"  预期效果: {sug.expected_effect}")
            lines.append("-" * 40)

        lines.append(f"\n共 {len(self.suggestions)} 条建议，"
                    f"其中 {self.get_high_priority_count()} 条高优先级")

        return "\n".join(lines)