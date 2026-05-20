"""Tests for cli_reporter module"""
import pytest
from report_generator.cli_reporter import CliReporter


class TestCliReporter:
    """Test suite for CliReporter"""

    def test_init(self):
        """Test reporter initialization"""
        reporter = CliReporter()
        assert reporter is not None

    def test_print_header(self):
        """Test header printing"""
        reporter = CliReporter()
        # Should not raise exception
        reporter.print_header("测试标题")

    def test_print_summary(self):
        """Test summary printing"""
        reporter = CliReporter()
        # Should not raise exception
        reporter.print_summary(
            total_reminders=100,
            total_ddd_consumption=500.0,
            avg_effectiveness_score=75.0,
            inefficient_count=5,
            total_count=20
        )

    def test_print_effectiveness_table_empty(self):
        """Test printing empty effectiveness table"""
        reporter = CliReporter()
        reporter.print_effectiveness_table([])

    def test_print_effectiveness_table_normal(self):
        """Test printing effectiveness table with data"""
        from decimal import Decimal
        from data_adapter.models import DeptDrugAggregate
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="阿莫西林胶囊",
                total_reminder_count=10,
                total_ddd_consumption=Decimal("100.00"),
                correlation=0.8,
                effectiveness_score=85.0
            ),
        ]
        reporter = CliReporter()
        reporter.print_effectiveness_table(aggregates)

    def test_print_inefficient_list_empty(self):
        """Test printing empty inefficient list"""
        reporter = CliReporter()
        reporter.print_inefficient_list([])

    def test_print_success(self):
        """Test success message printing"""
        reporter = CliReporter()
        reporter.print_success("测试成功")