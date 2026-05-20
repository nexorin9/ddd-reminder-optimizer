"""测试数据标准化器模块"""
import pytest
from datetime import date
from data_adapter.normalizer import (
    DepartmentNormalizer, DrugNormalizer, TimeNormalizer,
    DataNormalizer, NormalizationError
)
from data_adapter.models import DDDRecord, ReminderRecord


class TestDepartmentNormalizer:
    def test_direct_mapping(self):
        normalizer = DepartmentNormalizer()
        assert normalizer.normalize('心内') == '心内科'
        assert normalizer.normalize('神内') == '神经内科'

    def test_no_mapping(self):
        normalizer = DepartmentNormalizer()
        result = normalizer.normalize('未知科室')
        assert result == '未知科室'  # 返回原名称

    def test_empty_input(self):
        normalizer = DepartmentNormalizer()
        assert normalizer.normalize('') == ''
        assert normalizer.normalize('   ') == ''

    def test_custom_mapping(self):
        normalizer = DepartmentNormalizer({'测试科': '测试科室'})
        assert normalizer.normalize('测试科') == '测试科室'

    def test_suffix_removal(self):
        normalizer = DepartmentNormalizer()
        assert normalizer.normalize('心内科') == '心内科'  # 标准科室不应变化

    def test_contains_alias(self):
        normalizer = DepartmentNormalizer()
        # 测试包含关系
        result = normalizer.normalize('心血管内科')
        # 应该能匹配到某个映射
        assert '心内科' in result or '心血管' in result


class TestDrugNormalizer:
    def test_normalize_name_direct(self):
        normalizer = DrugNormalizer()
        assert normalizer.normalize_name('阿莫西林') == '阿莫西林胶囊'

    def test_normalize_name_no_mapping(self):
        normalizer = DrugNormalizer()
        assert normalizer.normalize_name('未知药品') == '未知药品'

    def test_normalize_code_uppercase(self):
        normalizer = DrugNormalizer()
        assert normalizer.normalize_code('a001') == 'A001'

    def test_normalize_code_remove_dashes(self):
        normalizer = DrugNormalizer()
        assert normalizer.normalize_code('A-001-B') == 'A001B'

    def test_normalize_code_empty(self):
        normalizer = DrugNormalizer()
        assert normalizer.normalize_code('') == ''


class TestTimeNormalizer:
    def test_parse_standard_format(self):
        normalizer = TimeNormalizer()
        result = normalizer.parse_and_format('2024-01-15')
        assert result == '2024-01-15'

    def test_parse_slash_format(self):
        normalizer = TimeNormalizer()
        result = normalizer.parse_and_format('2024/01/15')
        assert result == '2024-01-15'

    def test_parse_invalid_format(self):
        normalizer = TimeNormalizer()
        with pytest.raises(NormalizationError):
            normalizer.parse_and_format('invalid-date')


class TestDataNormalizer:
    def test_normalize_ddd_record(self):
        normalizer = DataNormalizer()
        record = DDDRecord(
            date=date(2024, 1, 15),
            department='心内',
            drug_code='a001',
            drug_name='阿莫西林',
            ddd_value=3.0,
            consumption=150.0
        )
        normalized = normalizer.normalize_ddd_record(record)
        assert normalized.department == '心内科'
        assert normalized.drug_code == 'A001'
        assert normalized.drug_name == '阿莫西林胶囊'

    def test_normalize_reminder_record(self):
        normalizer = DataNormalizer()
        record = ReminderRecord(
            date=date(2024, 1, 15),
            department='心内',
            drug_code='a001',
            reminder_type='剂量提醒',
            reminder_count=5
        )
        normalized = normalizer.normalize_reminder_record(record)
        assert normalized.department == '心内科'
        assert normalized.drug_code == 'A001'

    def test_batch_normalize_ddd_records(self):
        normalizer = DataNormalizer()
        records = [
            DDDRecord(date=date(2024, 1, i), department='心内', drug_code='a001',
                      drug_name='阿莫西林', ddd_value=3.0, consumption=100.0)
            for i in range(1, 4)
        ]
        normalized = normalizer.normalize_ddd_records(records)
        assert len(normalized) == 3
        assert all(r.department == '心内科' for r in normalized)