"""Tests for engine module"""
import pytest
from decimal import Decimal
from analysis_engine.engine import AnalysisEngine, AnalysisEngineError, AnalysisResult
from data_adapter.models import DDDRecord, ReminderRecord
from datetime import date


class TestAnalysisEngine:
    """Test suite for AnalysisEngine"""

    def test_init_default(self):
        """Test engine initialization with defaults"""
        engine = AnalysisEngine()
        assert engine is not None
        assert engine.frequency_aggregator is not None
        assert engine.consumption_aggregator is not None
        assert engine.correlation_calculator is not None
        assert engine.effectiveness_scorer is not None
        assert engine.inefficiency_detector is not None

    def test_init_with_config(self):
        """Test engine initialization with config"""
        from data_adapter.config import Config
        config = Config()
        engine = AnalysisEngine(config)
        assert engine.config is config

    def test_analyze_empty_data(self):
        """Test analyzing empty data"""
        engine = AnalysisEngine()
        result = engine.analyze([], [])
        assert isinstance(result, AnalysisResult)
        assert result.total_aggregates == 0

    def test_analyze_with_data(self, sample_ddd_records, sample_reminder_records):
        """Test analyzing with sample data"""
        engine = AnalysisEngine()
        result = engine.analyze(sample_ddd_records, sample_reminder_records)
        assert isinstance(result, AnalysisResult)
        assert result.total_ddd_records == len(sample_ddd_records)
        assert result.total_reminder_records == len(sample_reminder_records)

    def test_get_summary_empty(self):
        """Test get_summary with no data"""
        engine = AnalysisEngine()
        summary = engine.get_summary()
        assert summary == {}

    def test_get_summary_with_data(self, sample_ddd_records, sample_reminder_records):
        """Test get_summary with data"""
        engine = AnalysisEngine()
        engine.analyze(sample_ddd_records, sample_reminder_records)
        summary = engine.get_summary()
        assert 'total_dept_drug_combinations' in summary

    def test_clear_cache(self, sample_ddd_records, sample_reminder_records):
        """Test cache clearing"""
        engine = AnalysisEngine()
        engine.analyze(sample_ddd_records, sample_reminder_records)
        engine.clear_cache()
        assert engine._cached_result is None
        assert engine._cached_ddd_records is None
        assert engine._cached_reminder_records is None

    def test_get_top_inefficient_empty(self):
        """Test get_top_inefficient with no data"""
        engine = AnalysisEngine()
        result = engine.get_top_inefficient()
        assert result == []

    def test_analysis_result_dataclass(self):
        """Test AnalysisResult dataclass"""
        result = AnalysisResult()
        assert result.aggregates == []
        assert result.inefficient_items == []
        assert result.recommendations == []

    def test_analysis_result_with_data(self):
        """Test AnalysisResult with actual data"""
        result = AnalysisResult(
            total_ddd_records=10,
            total_reminder_records=20,
            total_aggregates=5,
            effective_count=3,
            inefficient_count=2,
            avg_effectiveness_score=72.5,
            total_reminders=100,
            total_ddd_consumption=500.0
        )
        assert result.total_ddd_records == 10
        assert result.avg_effectiveness_score == 72.5