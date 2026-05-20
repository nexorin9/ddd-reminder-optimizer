"""报告生成器 - CLI彩色表格输出"""
from typing import List, Dict, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from data_adapter.models import DeptDrugAggregate
from analysis_engine.inefficiency_detector import InefficiencyRecommendation


class CliReporter:
    """CLI报告生成器 - 使用Rich库输出彩色表格"""

    def __init__(self, console: Optional[Console] = None):
        """初始化CLI报告生成器

        Args:
            console: Rich控制台对象
        """
        self.console = console or Console()

    def print_effectiveness_table(
        self,
        aggregates: List[DeptDrugAggregate],
        title: str = "提醒有效性评分表"
    ):
        """打印提醒有效性评分表

        Args:
            aggregates: 聚合数据列表
            title: 表格标题
        """
        table = Table(title=title, show_header=True, header_style="bold magenta")

        table.add_column("科室", style="cyan", width=12)
        table.add_column("药品", style="cyan", width=20)
        table.add_column("提醒次数", justify="right", style="yellow")
        table.add_column("DDD消耗", justify="right", style="yellow")
        table.add_column("相关系数", justify="right", style="blue")
        table.add_column("有效性评分", justify="right")
        table.add_column("等级", width=8)

        for agg in sorted(aggregates, key=lambda x: x.effectiveness_score, reverse=True):
            correlation_str = f"{agg.correlation:.3f}" if agg.correlation is not None else "N/A"
            level = self._get_score_level(agg.effectiveness_score)
            level_style = self._get_level_style(level)

            row = [
                agg.department,
                agg.drug_name,
                str(agg.total_reminder_count),
                f"{agg.total_ddd_consumption:.2f}",
                correlation_str,
                f"{agg.effectiveness_score:.1f}",
                level
            ]
            table.add_row(*row)

        self.console.print(table)

    def print_inefficient_list(
        self,
        recommendations: List[InefficiencyRecommendation],
        title: str = "低效提醒清单"
    ):
        """打印低效提醒清单

        Args:
            recommendations: 低效提醒建议列表
            title: 表格标题
        """
        if not recommendations:
            self.console.print("[green]未发现低效提醒组合！[/green]")
            return

        table = Table(title=title, show_header=True, header_style="bold red")

        table.add_column("优先级", justify="center", style="bold white")
        table.add_column("科室", style="cyan", width=12)
        table.add_column("药品", style="cyan", width=20)
        table.add_column("当前提醒", justify="right", style="yellow")
        table.add_column("建议频率", style="magenta")
        table.add_column("原因", style="white")

        for i, rec in enumerate(recommendations, 1):
            action_style = self._get_action_style(rec.suggested_frequency)
            table.add_row(
                str(i),
                rec.department,
                rec.drug_name,
                str(rec.current_reminder_count),
                f"[{action_style}]{rec.suggested_frequency}[/{action_style}]",
                rec.reason[:50] + "..." if len(rec.reason) > 50 else rec.reason
            )

        self.console.print(table)

    def print_summary(
        self,
        total_reminders: int,
        total_ddd_consumption: float,
        avg_effectiveness_score: float,
        inefficient_count: int,
        total_count: int
    ):
        """打印摘要统计

        Args:
            total_reminders: 总提醒次数
            total_ddd_consumption: 总DDD消耗
            avg_effectiveness_score: 平均有效性评分
            inefficient_count: 低效组合数
            total_count: 总组合数
        """
        inefficiency_rate = (inefficient_count / total_count * 100) if total_count > 0 else 0

        summary_text = f"""
[bold]分析摘要[/bold]

总提醒次数: [yellow]{total_reminders:,}[/yellow]
总DDD消耗: [yellow]{total_ddd_consumption:,.2f}[/yellow]
平均有效性评分: [green]{avg_effectiveness_score:.1f}[/green]
低效组合数: [red]{inefficient_count}[/red] / {total_count}
低效率: [red]{inefficiency_rate:.1f}%[/red]
"""

        panel = Panel(
            summary_text.strip(),
            title="[bold]DDD提醒优化分析报告[/bold]",
            border_style="blue",
            padding=(1, 2)
        )
        self.console.print(panel)

    def print_dept_summary(self, dept_summary: List[Dict]):
        """打印科室汇总表

        Args:
            dept_summary: 科室汇总数据
        """
        table = Table(title="科室汇总", show_header=True, header_style="bold cyan")

        table.add_column("科室", style="cyan", width=15)
        table.add_column("药品数", justify="right", style="yellow")
        table.add_column("总提醒", justify="right", style="yellow")
        table.add_column("总DDD", justify="right", style="yellow")
        table.add_column("平均评分", justify="right", style="green")
        table.add_column("低效数", justify="right", style="red")

        for item in dept_summary:
            table.add_row(
                item.get('department', ''),
                str(item.get('drug_count', 0)),
                str(item.get('total_reminders', 0)),
                f"{item.get('total_ddd', 0):.2f}",
                f"{item.get('avg_score', 0):.1f}",
                str(item.get('inefficient_count', 0))
            )

        self.console.print(table)

    def print_header(self, text: str):
        """打印标题

        Args:
            text: 标题文本
        """
        self.console.print(f"\n[bold bright_blue]{'='*60}[/bold bright_blue]")
        self.console.print(f"[bold bright_blue]{text.center(60)}[/bold bright_blue]")
        self.console.print(f"[bold bright_blue]{'='*60}[/bold bright_blue]")

    def print_success(self, text: str):
        """打印成功信息"""
        self.console.print(f"[bold green]✓ {text}[/bold green]")

    def print_warning(self, text: str):
        """打印警告信息"""
        self.console.print(f"[bold yellow]⚠ {text}[/bold yellow]")

    def print_error(self, text: str):
        """打印错误信息"""
        self.console.print(f"[bold red]✗ {text}[/bold red]")

    def _get_score_level(self, score: float) -> str:
        """获取评分等级"""
        if score >= 80:
            return "高效"
        elif score >= 60:
            return "中等"
        elif score >= 40:
            return "低效"
        else:
            return "极低效"

    def _get_level_style(self, level: str) -> str:
        """获取等级样式"""
        styles = {
            "高效": "green",
            "中等": "yellow",
            "低效": "red",
            "极低效": "bold red"
        }
        return styles.get(level, "white")

    def _get_action_style(self, action: str) -> str:
        """获取操作建议样式"""
        if action == "立即降频":
            return "red"
        elif action == "观察一周":
            return "yellow"
        else:
            return "green"