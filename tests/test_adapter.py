"""测试数据适配器整合模块"""
import pytest
from datetime import date
from data_adapter.adapter import DataAdapter, DataAdapterError
from data_adapter.models import DDDRecord, ReminderRecord, DeptDrugDayAggregate


class TestDataAdapterInit:
    """测试数据适配器初始化"""

    def test_init_default(self):
        adapter = DataAdapter()
        assert adapter.ddd_csv_reader is not None
        assert adapter.reminder_csv_reader is not None
        assert adapter.validator is not None
        assert adapter.normalizer is not None

    def test_init_with_config(self):
        from data_adapter.config import Config
        config = Config()
        adapter = DataAdapter(config)
        assert adapter.config is config


class TestMergeData:
    """测试数据合并"""

    def test_merge_empty(self):
        adapter = DataAdapter()
        result = adapter.merge_data([], [])
        assert len(result) == 0

    def test_merge_only_ddd(self):
        adapter = DataAdapter()
        ddd_records = [
            DDDRecord(date=date(2024, 1, 15), department='心内科', drug_code='A001',
                      drug_name='阿莫西林', ddd_value=3.0, consumption=100.0)
        ]
        result = adapter.merge_data(ddd_records, [])
        assert len(result) == 1
        assert result[0].ddd_consumption == 100.0
        assert result[0].reminder_count == 0

    def test_merge_only_reminder(self):
        adapter = DataAdapter()
        reminder_records = [
            ReminderRecord(date=date(2024, 1, 15), department='心内科',
                          drug_code='A001', reminder_type='剂量提醒', reminder_count=5)
        ]
        result = adapter.merge_data([], reminder_records)
        assert len(result) == 1
        assert result[0].reminder_count == 5
        assert result[0].ddd_consumption == 0.0

    def test_merge_both(self):
        adapter = DataAdapter()
        ddd_records = [
            DDDRecord(date=date(2024, 1, 15), department='心内科', drug_code='A001',
                      drug_name='阿莫西林', ddd_value=3.0, consumption=100.0)
        ]
        reminder_records = [
            ReminderRecord(date=date(2024, 1, 15), department='心内科',
                          drug_code='A001', reminder_type='剂量提醒', reminder_count=5)
        ]
        result = adapter.merge_data(ddd_records, reminder_records)
        assert len(result) == 1
        assert result[0].ddd_consumption == 100.0
        assert result[0].reminder_count == 5

    def test_merge_multiple_dates(self):
        adapter = DataAdapter()
        ddd_records = [
            DDDRecord(date=date(2024, 1, i), department='心内科', drug_code='A001',
                      drug_name='阿莫西林', ddd_value=3.0, consumption=100.0 * i)
            for i in range(1, 4)
        ]
        reminder_records = [
            ReminderRecord(date=date(2024, 1, i), department='心内科',
                          drug_code='A001', reminder_type='剂量提醒', reminder_count=i * 2)
            for i in range(1, 4)
        ]
        result = adapter.merge_data(ddd_records, reminder_records)
        assert len(result) == 3
        # 检查按日期排序
        assert result[0].date == date(2024, 1, 1)
        assert result[2].date == date(2024, 1, 3)

    def test_merge_aggregates_reminders(self):
        adapter = DataAdapter()
        ddd_records = [
            DDDRecord(date=date(2024, 1, 15), department='心内科', drug_code='A001',
                      drug_name='阿莫西林', ddd_value=3.0, consumption=100.0)
        ]
        # 同一天有多条提醒记录
        reminder_records = [
            ReminderRecord(date=date(2024, 1, 15), department='心内科',
                          drug_code='A001', reminder_type='剂量提醒', reminder_count=5),
            ReminderRecord(date=date(2024, 1, 15), department='心内科',
                          drug_code='A001', reminder_type='频次提醒', reminder_count=3)
        ]
        result = adapter.merge_data(ddd_records, reminder_records)
        assert len(result) == 1
        assert result[0].reminder_count == 8  # 5 + 3


class TestAggregateByDeptDrug:
    """测试按科室药品聚合"""

    def test_aggregate_empty(self):
        adapter = DataAdapter()
        result = adapter.aggregate_by_dept_drug([])
        assert len(result) == 0

    def test_aggregate_single(self):
        adapter = DataAdapter()
        merged_data = [
            DeptDrugDayAggregate(date=date(2024, 1, 15), department='心内科',
                                drug_code='A001', drug_name='阿莫西林',
                                reminder_count=5, ddd_consumption=100.0)
        ]
        result = adapter.aggregate_by_dept_drug(merged_data)
        assert len(result) == 1
        assert result[0].total_reminder_count == 5
        assert result[0].total_ddd_consumption == 100.0

    def test_aggregate_multiple_days(self):
        adapter = DataAdapter()
        merged_data = [
            DeptDrugDayAggregate(date=date(2024, 1, i), department='心内科',
                                drug_code='A001', drug_name='阿莫西林',
                                reminder_count=5, ddd_consumption=100.0)
            for i in range(1, 4)
        ]
        result = adapter.aggregate_by_dept_drug(merged_data)
        assert len(result) == 1
        assert result[0].total_reminder_count == 15  # 5 * 3
        assert result[0].total_ddd_consumption == 300.0  # 100 * 3

    def test_aggregate_multiple_dept_drug(self):
        adapter = DataAdapter()
        merged_data = [
            DeptDrugDayAggregate(date=date(2024, 1, 15), department='心内科',
                                drug_code='A001', drug_name='阿莫西林',
                                reminder_count=5, ddd_consumption=100.0),
            DeptDrugDayAggregate(date=date(2024, 1, 15), department='呼吸科',
                                drug_code='A001', drug_name='阿莫西林',
                                reminder_count=3, ddd_consumption=80.0),
            DeptDrugDayAggregate(date=date(2024, 1, 15), department='心内科',
                                drug_code='B001', drug_name='头孢氨苄',
                                reminder_count=2, ddd_consumption=50.0),
        ]
        result = adapter.aggregate_by_dept_drug(merged_data)
        assert len(result) == 3  # (心内,A001), (呼吸科,A001), (心内,B001)


class TestErrorSummary:
    """测试错误汇总"""

    def test_no_errors(self):
        adapter = DataAdapter()
        summary = adapter.get_error_summary()
        assert summary == "无错误"

    def test_with_errors(self):
        adapter = DataAdapter()
        adapter.errors = ["Error 1", "Error 2"]
        summary = adapter.get_error_summary()
        assert "2 个错误" in summary
        assert "Error 1" in summary