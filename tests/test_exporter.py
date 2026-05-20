"""Tests for exporter module"""
import pytest
import json
from pathlib import Path
from report_generator.exporter import ResultExporter


class TestResultExporter:
    """Test suite for ResultExporter"""

    def test_init(self):
        """Test exporter initialization"""
        exporter = ResultExporter(output_dir="output")
        assert exporter is not None

    def test_export_inefficient_list_to_csv_empty(self, tmp_path):
        """Test exporting empty inefficient list to CSV"""
        exporter = ResultExporter(str(tmp_path))
        result = exporter.export_inefficient_list_to_csv([])
        # Empty list should return None or empty path

    def test_export_effectiveness_to_csv_empty(self, tmp_path):
        """Test exporting empty effectiveness data to CSV"""
        exporter = ResultExporter(str(tmp_path))
        result = exporter.export_effectiveness_to_csv([])
        # Empty list should return None or empty path

    def test_export_to_json_normal(self, tmp_path):
        """Test exporting data to JSON"""
        exporter = ResultExporter(str(tmp_path))
        data = {
            'total_reminders': 100,
            'total_ddd_consumption': 500.0,
            'avg_effectiveness_score': 75.0
        }
        result = exporter.export_to_json(data)
        # Should return path or None

    def test_exporter_has_output_dir(self):
        """Test exporter has output_dir attribute"""
        exporter = ResultExporter("output")
        assert hasattr(exporter, 'output_dir')