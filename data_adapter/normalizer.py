"""数据适配层 - 数据标准化器模块"""
import re
from typing import Dict, List, Optional, Tuple
from datetime import date, datetime

from data_adapter.models import DDDRecord, ReminderRecord


class NormalizationError(Exception):
    """标准化错误"""
    pass


class DepartmentNormalizer:
    """科室名称标准化器"""

    # 常见科室名称后缀
    DEPT_SUFFIXES = ['科', '部', '室', '病区', '病区', '中心', '组', '病区']

    # 常见同义科室映射（人工配置或从文件加载）
    DEPT_ALIAS_MAP = {
        # 心血管相关
        '心内': '心内科',
        '心血管': '心内科',
        '心血管科': '心内科',
        '心脏科': '心内科',
        # 呼吸相关
        '呼吸': '呼吸内科',
        '呼吸科': '呼吸内科',
        '呼吸内': '呼吸内科',
        # 消化相关
        '消化': '消化内科',
        '消化科': '消化内科',
        '消化内': '消化内科',
        # 神经相关
        '神内': '神经内科',
        '神内科': '神经内科',
        '神经科': '神经内科',
        '神经内': '神经内科',
        # 外科
        '普外': '普外科',
        '普外科': '普外科',
        '普通外科': '普外科',
        # 骨科
        '骨外': '骨外科',
        '骨外科': '骨外科',
        '骨科': '骨科',
        # 妇产科
        '妇科': '妇产科',
        '产科': '妇产科',
        '妇产': '妇产科',
        # 儿科
        '小儿': '儿科',
        '小儿女科': '儿科',
        '儿童': '儿科',
        # 急诊
        '急诊': '急诊科',
        '急救': '急诊科',
        # 重症
        'ICU': '重症医学科',
        '重症': '重症医学科',
        '重症科': '重症医学科',
        # 门诊
        '门诊': '门诊部',
        # 药剂科
        '药剂': '药剂科',
        '药学': '药剂科',
    }

    def __init__(self, dept_mapping: Optional[Dict[str, str]] = None):
        """初始化标准化器

        Args:
            dept_mapping: 可选的科室映射字典，用于覆盖默认映射
        """
        self.dept_mapping = {**self.DEPT_ALIAS_MAP, **(dept_mapping or {})}

    def normalize(self, dept_name: str) -> str:
        """标准化科室名称

        Args:
            dept_name: 原始科室名称

        Returns:
            标准化后的科室名称
        """
        if not dept_name:
            return ''

        # 去除空格
        dept_name = dept_name.strip()

        # 直接查找映射
        if dept_name in self.dept_mapping:
            return self.dept_mapping[dept_name]

        # 递归检查简称
        for alias, standard in self.dept_mapping.items():
            if alias in dept_name:
                return standard

        # 去除后缀后再次查找
        base_name = self._remove_suffix(dept_name)
        if base_name in self.dept_mapping:
            return self.dept_mapping[base_name]

        # 无法标准化，返回原名称（首字母大写）
        return self._title_case(dept_name)

    def _remove_suffix(self, dept_name: str) -> str:
        """去除常见后缀"""
        result = dept_name
        for suffix in self.DEPT_SUFFIXES:
            if result.endswith(suffix):
                result = result[:-len(suffix)]
                break
        return result

    def _title_case(self, text: str) -> str:
        """首字母大写"""
        if not text:
            return text
        return text[0].upper() + text[1:] if len(text) > 1 else text.upper()

    def load_mapping_from_csv(self, csv_path: str) -> Dict[str, str]:
        """从CSV文件加载科室映射表

        CSV格式：原科室名称,标准科室名称
        """
        import csv
        mapping = {}

        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 2:
                    mapping[row[0].strip()] = row[1].strip()

        self.dept_mapping.update(mapping)
        return self.dept_mapping


class DrugNormalizer:
    """药品编码标准化器"""

    # 常见药品名称标准化映射
    DRUG_ALIAS_MAP = {
        # 抗生素
        '阿莫西林': '阿莫西林胶囊',
        '阿莫西林胶囊': '阿莫西林胶囊',
        '阿莫西林分散片': '阿莫西林胶囊',
        '头孢氨苄': '头孢氨苄胶囊',
        '头孢克洛': '头孢克洛胶囊',
        '头孢克肟': '头孢克肟分散片',
        '左氧氟沙星': '左氧氟沙星片',
        '左氧': '左氧氟沙星片',
        '诺氟沙星': '诺氟沙星胶囊',
        '氟哌酸': '诺氟沙星胶囊',
        # 降压药
        '氨氯地平': '氨氯地平片',
        '络活喜': '氨氯地平片',
        '硝苯地平': '硝苯地平缓释片',
        '拜新同': '硝苯地平缓释片',
        # 降糖药
        '二甲双胍': '二甲双胍片',
        '格华止': '二甲双胍片',
        '拜糖平': '阿卡波糖片',
        '阿卡波糖': '阿卡波糖片',
        # 止痛药
        '布洛芬': '布洛芬缓释胶囊',
        '芬必得': '布洛芬缓释胶囊',
    }

    def __init__(self, drug_mapping: Optional[Dict[str, str]] = None):
        """初始化标准化器

        Args:
            drug_mapping: 可选的药品映射字典，用于覆盖默认映射
        """
        self.drug_mapping = {**self.DRUG_ALIAS_MAP, **(drug_mapping or {})}

    def normalize_name(self, drug_name: str) -> str:
        """标准化药品名称

        Args:
            drug_name: 原始药品名称

        Returns:
            标准化后的药品名称
        """
        if not drug_name:
            return ''

        drug_name = drug_name.strip()

        # 直接查找映射
        if drug_name in self.drug_mapping:
            return self.drug_mapping[drug_name]

        # 去除"片"、"胶囊"等剂型后查找
        for alias, standard in self.drug_mapping.items():
            if alias in drug_name:
                return standard

        return drug_name

    def normalize_code(self, drug_code: str) -> str:
        """标准化药品编码

        对于不同系统可能有不同的编码规则，这里做基本标准化

        Args:
            drug_code: 原始药品编码

        Returns:
            标准化后的药品编码
        """
        if not drug_code:
            return ''

        # 去除空格，转大写
        code = drug_code.strip().upper()

        # 移除常见的分隔符
        code = re.sub(r'[-_\s]', '', code)

        return code


class TimeNormalizer:
    """时间格式标准化器"""

    SUPPORTED_FORMATS = [
        '%Y-%m-%d',
        '%Y/%m/%d',
        '%Y%m%d',
        '%Y-%m-%d %H:%M:%S',
        '%Y/%m/%d %H:%M:%S',
    ]

    def __init__(self, output_format: str = '%Y-%m-%d'):
        """初始化时间标准化器

        Args:
            output_format: 输出格式，默认为 '%Y-%m-%d'
        """
        self.output_format = output_format

    def normalize_date(self, date_obj: date) -> date:
        """标准化日期对象（直接返回，因为date对象本身已标准化）"""
        return date_obj

    def normalize_datetime(self, dt: datetime) -> datetime:
        """标准化日期时间对象"""
        return dt

    def parse_and_format(self, date_str: str) -> str:
        """解析日期字符串并格式化为标准格式

        Args:
            date_str: 日期字符串

        Returns:
            格式化后的日期字符串
        """
        parsed_date = self._parse(date_str)
        if parsed_date is None:
            raise NormalizationError(f"无法解析日期: {date_str}")
        return parsed_date.strftime(self.output_format)

    def _parse(self, date_str: str) -> Optional[date]:
        """尝试解析日期字符串"""
        if not date_str:
            return None

        date_str = date_str.strip()

        for fmt in self.SUPPORTED_FORMATS:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.date()
            except ValueError:
                continue

        return None


class DataNormalizer:
    """数据标准化整合器"""

    def __init__(
        self,
        dept_mapping: Optional[Dict[str, str]] = None,
        drug_mapping: Optional[Dict[str, str]] = None
    ):
        self.dept_normalizer = DepartmentNormalizer(dept_mapping)
        self.drug_normalizer = DrugNormalizer(drug_mapping)
        self.time_normalizer = TimeNormalizer()

    def normalize_ddd_record(self, record: DDDRecord) -> DDDRecord:
        """标准化DDD记录"""
        return DDDRecord(
            date=record.date,
            department=self.dept_normalizer.normalize(record.department),
            drug_code=self.drug_normalizer.normalize_code(record.drug_code),
            drug_name=self.drug_normalizer.normalize_name(record.drug_name),
            ddd_value=record.ddd_value,
            consumption=record.consumption
        )

    def normalize_reminder_record(self, record: ReminderRecord) -> ReminderRecord:
        """标准化提醒记录"""
        return ReminderRecord(
            date=record.date,
            department=self.dept_normalizer.normalize(record.department),
            drug_code=self.drug_normalizer.normalize_code(record.drug_code),
            reminder_type=record.reminder_type,
            reminder_count=record.reminder_count
        )

    def normalize_ddd_records(self, records: List[DDDRecord]) -> List[DDDRecord]:
        """批量标准化DDD记录"""
        return [self.normalize_ddd_record(r) for r in records]

    def normalize_reminder_records(self, records: List[ReminderRecord]) -> List[ReminderRecord]:
        """批量标准化提醒记录"""
        return [self.normalize_reminder_record(r) for r in records]