"""测试数据验证器模块"""
import pytest
from datetime import date, timedelta
from data_adapter.validators import (
    DateRangeValidator, RequiredFieldValidator, RangeValidator,
    OutlierDetector, CompositeValidator, ValidationError
)
from data_adapter.models import DDDRecord, ReminderRecord


class TestDateRangeValidator:
    def test_valid_date_in_range(self):
        validator = DateRangeValidator(
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31)
        )
        valid, msg = validator.validate(date(2024, 6, 15))
        assert valid is True
        assert msg == ""

    def test_date_before_start(self):
        validator = DateRangeValidator(
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31)
        )
        valid, msg = validator.validate(date(2023, 12, 31))
        assert valid is False
        assert "早于起始日期" in msg

    def test_date_after_end(self):
        validator = DateRangeValidator(
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31)
        )
        valid, msg = validator.validate(date(2025, 1, 1))
        assert valid is False
        assert "晚于结束日期" in msg

    def test_no_range_limits(self):
        validator = DateRangeValidator()
        valid, msg = validator.validate(date(2020, 1, 1))
        assert valid is True


class TestRequiredFieldValidator:
    def test_validate_valid_ddd_record(self):
        validator = RequiredFieldValidator(['department', 'drug_code'])
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=150.0
        )
        errors = validator.validate_ddd_record(record)
        assert len(errors) == 0

    def test_validate_ddd_record_missing_fields(self):
        validator = RequiredFieldValidator(['department', 'drug_code'])
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="",
            drug_code="",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=150.0
        )
        errors = validator.validate_ddd_record(record)
        assert len(errors) == 2
        assert any("科室名称不能为空" in e for e in errors)
        assert any("药品编码不能为空" in e for e in errors)


class TestRangeValidator:
    def test_validate_ddd_record_valid(self):
        validator = RangeValidator(ddd_min=0.1, ddd_max=100, consumption_max=10000)
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=150.0
        )
        errors = validator.validate_ddd_record(record)
        assert len(errors) == 0

    def test_validate_ddd_record_zero_ddd(self):
        validator = RangeValidator()
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=0,
            consumption=150.0
        )
        errors = validator.validate_ddd_record(record)
        assert any("DDD值必须大于0" in e for e in errors)

    def test_validate_reminder_count_negative(self):
        validator = RangeValidator()
        errors = validator.validate_reminder_count(-1)
        assert len(errors) > 0
        assert any("不能小于" in e for e in errors)


class TestOutlierDetector:
    def test_detect_no_outliers(self):
        records = [
            DDDRecord(date=date(2024, 1, i), department="心内科", drug_code="A001",
                      drug_name="药", ddd_value=3.0, consumption=100.0 + i)
            for i in range(1, 6)
        ]
        detector = OutlierDetector(z_threshold=3.0)
        outliers = detector.detect_ddd_outliers(records)
        assert len(outliers) == 0

    def test_detect_outliers(self):
        records = [
            DDDRecord(date=date(2024,1,i), department="心内科", drug_code="A001",
                      drug_name="药", ddd_value=3.0, consumption=100.0)
            for i in range(1, 6)
        ]
        # Add one extreme outlier
        records.append(
            DDDRecord(date=date(2024,1,7), department="心内科", drug_code="A001",
                      drug_name="药", ddd_value=3.0, consumption=10000.0)
        )
        detector = OutlierDetector(z_threshold=2.0)
        outliers = detector.detect_ddd_outliers(records)
        assert len(outliers) == 1

    def test_detect_future_dates(self):
        records = [
            DDDRecord(date=date.today() + timedelta(days=10), department="心内科",
                      drug_code="A001", drug_name="药", ddd_value=3.0, consumption=100.0)
        ]
        detector = OutlierDetector()
        future = detector.detect_future_dates(records)
        assert len(future) == 1


class TestCompositeValidator:
    def test_validate_valid_record(self):
        validator = CompositeValidator(
            required_field=RequiredFieldValidator(['department', 'drug_code']),
            range_validator=RangeValidator()
        )
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="心内科",
            drug_code="A001",
            drug_name="阿莫西林",
            ddd_value=3.0,
            consumption=150.0
        )
        errors = validator.validate_ddd_record(record)
        assert len(errors) == 0

    def test_validate_invalid_record(self):
        validator = CompositeValidator(
            required_field=RequiredFieldValidator(['department', 'drug_code']),
            range_validator=RangeValidator()
        )
        record = DDDRecord(
            date=date(2024, 1, 15),
            department="",
            drug_code="",
            drug_name="阿莫西林",
            ddd_value=0,  # invalid
            consumption=-10  # invalid
        )
        errors = validator.validate_ddd_record(record)
        assert len(errors) >= 3  # department, drug_code, ddd_value

    def test_batch_validate(self):
        validator = CompositeValidator(
            required_field=RequiredFieldValidator(['department', 'drug_code']),
            range_validator=RangeValidator()
        )
        valid_record = DDDRecord(
            date=date(2024, 1, 15), department="心内科", drug_code="A001",
            drug_name="药", ddd_value=3.0, consumption=100.0
        )
        invalid_record = DDDRecord(
            date=date(2024, 1, 15), department="", drug_code="",
            drug_name="药", ddd_value=3.0, consumption=100.0
        )

        valid, invalid = validator.validate_batch_ddd([valid_record, invalid_record])
        assert len(valid) == 1
        assert len(invalid) == 1