"""Tests for suggestion_generator module"""
import pytest
from report_generator.suggestion_generator import SuggestionGenerator, Suggestion
from analysis_engine.inefficiency_detector import InefficiencyRecommendation


class TestSuggestionGenerator:
    """Test suite for SuggestionGenerator"""

    def test_init(self):
        """Test generator initialization"""
        generator = SuggestionGenerator()
        assert generator is not None

    def test_generate_suggestions_empty(self):
        """Test suggestion generation with empty data"""
        generator = SuggestionGenerator()
        result = generator.generate_suggestions([])
        assert result == []

    def test_generate_suggestions_normal(self):
        """Test suggestion generation with data"""
        generator = SuggestionGenerator()
        recommendations = [
            InefficiencyRecommendation(
                department="呼吸内科",
                drug_code="D001",
                drug_name="阿莫西林胶囊",
                current_reminder_count=100,
                suggested_frequency="立即降频",
                reason="提醒密度过高",
                expected_impact="预计减少30-50次"
            ),
        ]
        result = generator.generate_suggestions(recommendations)
        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], Suggestion)

    def test_suggestion_dataclass(self):
        """Test Suggestion dataclass fields"""
        suggestion = Suggestion(
            department="呼吸内科",
            drug_code="D001",
            drug_name="药A",
            current_frequency="频繁",
            suggested_frequency="立即降频",
            priority="高",
            reason="提醒密度过高",
            expected_effect="预计减少30-50次"
        )
        assert suggestion.department == "呼吸内科"
        assert suggestion.priority == "高"

    def test_priority_calculation_high(self):
        """Test priority calculation for immediate action"""
        generator = SuggestionGenerator()
        rec = InefficiencyRecommendation(
            department="呼吸内科",
            drug_code="D001",
            drug_name="药A",
            current_reminder_count=100,
            suggested_frequency="立即降频",
            reason="test",
            expected_impact="test"
        )
        priority = generator._calculate_priority(rec)
        assert priority == "高"

    def test_priority_calculation_medium(self):
        """Test priority calculation for observation"""
        generator = SuggestionGenerator()
        rec = InefficiencyRecommendation(
            department="呼吸内科",
            drug_code="D001",
            drug_name="药A",
            current_reminder_count=100,
            suggested_frequency="观察一周",
            reason="test",
            expected_impact="test"
        )
        priority = generator._calculate_priority(rec)
        assert priority == "中"

    def test_priority_calculation_low(self):
        """Test priority calculation for maintain"""
        generator = SuggestionGenerator()
        rec = InefficiencyRecommendation(
            department="呼吸内科",
            drug_code="D001",
            drug_name="药A",
            current_reminder_count=100,
            suggested_frequency="维持现状",
            reason="test",
            expected_impact="test"
        )
        priority = generator._calculate_priority(rec)
        assert priority == "低"

    def test_get_suggestions_by_dept(self):
        """Test grouping suggestions by department"""
        generator = SuggestionGenerator()
        recommendations = [
            InefficiencyRecommendation(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                current_reminder_count=100,
                suggested_frequency="立即降频",
                reason="test",
                expected_impact="test"
            ),
            InefficiencyRecommendation(
                department="心内科",
                drug_code="D002",
                drug_name="药B",
                current_reminder_count=50,
                suggested_frequency="观察一周",
                reason="test",
                expected_impact="test"
            ),
        ]
        generator.generate_suggestions(recommendations)
        grouped = generator.get_suggestions_by_dept()
        assert "呼吸内科" in grouped
        assert "心内科" in grouped

    def test_format_suggestion_report(self):
        """Test formatting suggestion report"""
        generator = SuggestionGenerator()
        recommendations = [
            InefficiencyRecommendation(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                current_reminder_count=100,
                suggested_frequency="立即降频",
                reason="提醒密度过高",
                expected_impact="预计减少30-50次"
            ),
        ]
        generator.generate_suggestions(recommendations)
        report = generator.format_suggestion_report()
        assert isinstance(report, str)
        assert "降频优化建议报告" in report