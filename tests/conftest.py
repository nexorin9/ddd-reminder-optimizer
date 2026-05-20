"""Pytest fixtures for DDDReminderOptimizer tests"""
import pytest
import sys
from pathlib import Path
from datetime import date
from decimal import Decimal

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data_adapter.models import (
    DDDRecord, ReminderRecord, DeptDrugAggregate,
    DeptDrugDayAggregate
)
from data_adapter.config import Config, DataPaths, DataFormat, AnalysisParams, LoggingConfig


@pytest.fixture
def sample_ddd_records():
    """Sample DDD records for testing"""
    return [
        DDDRecord(date=date(2026, 5, 18), department="呼吸内科", drug_code="D001",
                  drug_name="阿莫西林胶囊", ddd_value=1.0,
                  consumption=500.0),
        DDDRecord(date=date(2026, 5, 18), department="呼吸内科", drug_code="D001",
                  drug_name="阿莫西林胶囊", ddd_value=1.0,
                  consumption=300.0),
        DDDRecord(date=date(2026, 5, 19), department="呼吸内科", drug_code="D001",
                  drug_name="阿莫西林胶囊", ddd_value=1.0,
                  consumption=400.0),
        DDDRecord(date=date(2026, 5, 18), department="心内科", drug_code="D002",
                  drug_name="头孢氨苄胶囊", ddd_value=1.0,
                  consumption=200.0),
        DDDRecord(date=date(2026, 5, 19), department="心内科", drug_code="D002",
                  drug_name="头孢氨苄胶囊", ddd_value=1.0,
                  consumption=250.0),
    ]


@pytest.fixture
def sample_reminder_records():
    """Sample reminder records for testing"""
    return [
        ReminderRecord(date=date(2026, 5, 18), department="呼吸内科",
                       drug_code="D001", reminder_type="high_dose",
                       reminder_count=10),
        ReminderRecord(date=date(2026, 5, 18), department="呼吸内科",
                       drug_code="D001", reminder_type="interaction",
                       reminder_count=5),
        ReminderRecord(date=date(2026, 5, 19), department="呼吸内科",
                       drug_code="D001", reminder_type="high_dose",
                       reminder_count=8),
        ReminderRecord(date=date(2026, 5, 18), department="心内科",
                       drug_code="D002", reminder_type="high_dose",
                       reminder_count=12),
        ReminderRecord(date=date(2026, 5, 19), department="心内科",
                       drug_code="D002", reminder_type="high_dose",
                       reminder_count=15),
    ]


@pytest.fixture
def sample_dept_drug_aggregates():
    """Sample dept-drug aggregates for testing"""
    return [
        DeptDrugAggregate(
            department="呼吸内科",
            drug_code="D001",
            drug_name="阿莫西林胶囊",
            total_reminder_count=23,
            total_ddd_consumption=1200.0,
            correlation=0.85,
            effectiveness_score=85.0
        ),
        DeptDrugAggregate(
            department="心内科",
            drug_code="D002",
            drug_name="头孢氨苄胶囊",
            total_reminder_count=27,
            total_ddd_consumption=450.0,
            correlation=0.45,
            effectiveness_score=62.0
        ),
    ]


@pytest.fixture
def sample_config():
    """Sample configuration for testing"""
    return Config(
        data_paths=DataPaths(
            ddd_consumption_csv="data/sample_ddd_consumption.csv",
            reminder_log_csv="data/sample_reminder_log.csv",
            department_mapping_csv="data/department_mapping.csv"
        ),
        data_format=DataFormat(
            csv_encoding="utf-8",
            date_formats=["%Y-%m-%d", "%Y/%m/%d", "%Y%m%d"]
        ),
        analysis=AnalysisParams(
            ewma_alpha=0.3,
            min_correlation_samples=5,
            inefficiency_threshold=40
        ),
        logging=LoggingConfig(
            level="INFO",
            log_dir="logs",
            log_file="ddd_reminder_optimizer.log",
            max_bytes=10485760,
            backup_count=3
        )
    )


@pytest.fixture
def temp_csv_file(tmp_path):
    """Create a temporary CSV file for testing"""
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("日期,科室,药品编码,消耗量\n2026-05-18,呼吸内科,D001,500\n", encoding="utf-8")
    return csv_file


@pytest.fixture
def sample_ddd_csv_content():
    """Sample DDD CSV content"""
    return """日期,科室,药品编码,药品名称,DDD值,消耗量
2026-05-18,呼吸内科,D001,阿莫西林胶囊,1.0,500
2026-05-18,心内科,D002,头孢氨苄胶囊,1.0,200
2026-05-19,呼吸内科,D001,阿莫西林胶囊,1.0,300
"""


@pytest.fixture
def sample_reminder_csv_content():
    """Sample reminder CSV content"""
    return """日期,科室,药品编码,提醒类型,提醒次数
2026-05-18,呼吸内科,D001,high_dose,10
2026-05-18,心内科,D002,high_dose,12
2026-05-19,呼吸内科,D001,high_dose,8
"""