"""测试数据模型模块"""
import pytest
from datetime import date
from data_adapter.models import (
    DDDRecord, ReminderRecord, DeptDrugAggregate, DeptDrugDayAggregate
)


class TestDDDRecord:
    def test_valid_record(self):
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=150.0
        )
        errors = record.validate()
        assert len(errors) == 0

    def test_empty_department(self):
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=150.0
        )
        errors = record.validate()
        assert "科室名称不能为空" in errors

    def test_invalid_ddd_value(self):
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=0,
            consumption=150.0
        )
        errors = record.validate()
        assert any("DDD值必须大于0" in e for e in errors)

    def test_negative_consumption(self):
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=-10.0
        )
        errors = record.validate()
        assert any("消耗量不能为负数" in e for e in errors)

    def test_repr(self):
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=150.0
        )
        r = repr(record)
        assert "心内科" in r
        assert "阿莫西林" in r


class TestReminderRecord:
    def test_valid_record(self):
        record = ReminderRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            reminder_type="剂量提醒",
            reminder_count=5
        )
        errors = record.validate()
        assert len(errors) == 0

    def test_negative_reminder_count(self):
        record = ReminderRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            reminder_type="剂量提醒",
            reminder_count=-1
        )
        errors = record.validate()
        assert any("提醒次数不能为负数" in e for e in errors)


class TestDeptDrugAggregate:
    def test_default_values(self):
        agg = DeptDrugAggregate(
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林"
        )
        assert agg.total_reminder_count == 0
        assert agg.total_ddd_consumption == 0.0
        assert agg.correlation is None
        assert agg.effectiveness_score == 0.0

    def test_with_values(self):
        agg = DeptDrugAggregate(
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            total_reminder_count=100,
            total_ddd_consumption=300.0,
            correlation=0.75,
            effectiveness_score=85.0
        )
        assert agg.total_reminder_count == 100
        assert agg.correlation == 0.75

    def test_repr(self):
        agg = DeptDrugAggregate(
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            total_reminder_count=100,
            total_ddd_consumption=300.0,
            correlation=0.75,
            effectiveness_score=85.0
        )
        r = repr(agg)
        assert "心内科" in r
        assert "阿莫西林" in r
        assert "100" in r


class TestDeptDrugDayAggregate:
    def test_creation(self):
        agg = DeptDrugDayAggregate(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            reminder_count=5,
            ddd_consumption=15.0
        )
        assert agg.date == date(2024, 1, 15)
        assert agg.reminder_count == 5

    def test_repr(self):
        agg = DeptDrugDayAggregate(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            reminder_count=5,
            ddd_consumption=15.0
        )
        r = repr(agg)
        assert "2024-01-15" in r
        assert "心内科" in r