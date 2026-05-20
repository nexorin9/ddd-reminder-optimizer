"""测试CSV读取器模块"""
import os
import tempfile
import pytest
from datetime import date
from data_adapter.csv_reader import (
    DDDCsvReader, ReminderCsvReader, DateParseError, CSVReadError
)


class TestDateParsing:
    """测试日期解析"""

    def test_parse_standard_format(self):
        reader = DDDCsvReader()
        result = reader._parse_date("2024-01-15")
        assert result == date(2024, 1, 15)

    def test_parse_slash_format(self):
        reader = DDDCsvReader()
        result = reader._parse_date("2024/01/15")
        assert result == date(2024, 1, 15)

    def test_parse_compact_format(self):
        reader = DDDCsvReader()
        result = reader._parse_date("20240115")
        assert result == date(2024, 1, 15)

    def test_parse_with_time(self):
        reader = DDDCsvReader()
        result = reader._parse_date("2024-01-15 10:30:00")
        assert result == date(2024, 1, 15)

    def test_parse_invalid_date(self):
        reader = DDDCsvReader()
        with pytest.raises(DateParseError):
            reader._parse_date("invalid-date")

    def test_parse_empty_string(self):
        reader = DDDCsvReader()
        result = reader._parse_date("")
        assert result is None


class TestColumnStandardization:
    """测试列名标准化"""

    def test_standardize_chinese_columns(self):
        reader = DDDCsvReader()
        row = {
            '日期': '2024-01-15',
            '科室': '心内科',
            '药品编码': 'A001',
            '药品名称': '阿莫西林',
            'DDD值': '3.0',
            '消耗量': '150.0'
        }
        standardized = reader._standardize_columns(row)
        assert 'date' in standardized
        assert 'department' in standardized
        assert 'drug_code' in standardized


class TestDDDCsvReader:
    """测试DDD消耗CSV读取器"""

    def test_read_valid_csv(self):
        csv_content = """日期,科室,药品编码,药品名称,DDD值,消耗量
2024-01-15,心内科,A001,阿莫西林,3.0,150.0
2024-01-16,心内科,A001,阿莫西林,3.0,200.0
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            reader = DDDCsvReader()
            records = reader.read(temp_path)
            assert len(records) == 2
            assert records[0].department == "心内科"
            assert records[0].ddd_value == 3.0
        finally:
            os.unlink(temp_path)

    def test_read_with_slash_date_format(self):
        csv_content = """日期,科室,药品编码,药品名称,DDD值,消耗量
2024/01/15,心内科,A001,阿莫西林,3.0,150.0
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            reader = DDDCsvReader()
            records = reader.read(temp_path)
            assert len(records) == 1
            assert records[0].date == date(2024, 1, 15)
        finally:
            os.unlink(temp_path)

    def test_read_file_not_found(self):
        reader = DDDCsvReader()
        with pytest.raises(CSVReadError):
            reader.read("non_existent_file.csv")

    def test_progress_callback(self):
        csv_content = """日期,科室,药品编码,药品名称,DDD值,消耗量
2024-01-15,心内科,A001,阿莫西林,3.0,150.0
2024-01-16,心内科,A001,阿莫西林,3.0,200.0
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            reader = DDDCsvReader()
            progress_calls = []

            def callback(current, total):
                progress_calls.append((current, total))

            records = reader.read(temp_path, progress_callback=callback)
            assert len(progress_calls) > 0
        finally:
            os.unlink(temp_path)


class TestReminderCsvReader:
    """测试提醒日志CSV读取器"""

    def test_read_valid_csv(self):
        csv_content = """日期,科室,药品编码,提醒类型,提醒次数
2024-01-15,心内科,A001,剂量提醒,5
2024-01-15,心内科,A002,频次提醒,3
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            reader = ReminderCsvReader()
            records = reader.read(temp_path)
            assert len(records) == 2
            assert records[0].reminder_type == "剂量提醒"
            assert records[0].reminder_count == 5
        finally:
            os.unlink(temp_path)

    def test_read_with_compact_date_format(self):
        csv_content = """日期,科室,药品编码,提醒类型,提醒次数
20240115,心内科,A001,剂量提醒,5
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            f.write(csv_content)
            temp_path = f.name

        try:
            reader = ReminderCsvReader()
            records = reader.read(temp_path)
            assert len(records) == 1
            assert records[0].date == date(2024, 1, 15)
        finally:
            os.unlink(temp_path)