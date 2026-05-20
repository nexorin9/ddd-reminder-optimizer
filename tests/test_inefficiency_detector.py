"""Tests for inefficiency_detector module"""
import pytest
from decimal import Decimal
from analysis_engine.inefficiency_detector import InefficiencyDetector
from data_adapter.models import DeptDrugAggregate


class TestInefficiencyDetector:
    """Test suite for InefficiencyDetector"""

    def test_init(self):
        """Test detector initialization"""
        detector = InefficiencyDetector()
        assert detector is not None

    def test_detect_inefficient_empty(self):
        """Test detection with empty list"""
        detector = InefficiencyDetector()
        result = detector.detect_inefficient_combinations([])
        assert result == []

    def test_detect_inefficient_normal(self):
        """Test detection with normal data"""
        detector = InefficiencyDetector()
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                total_reminder_count=100,
                total_ddd_consumption=Decimal("50.00"),
                correlation=0.2,
                effectiveness_score=25.0
            ),
            DeptDrugAggregate(
                department="心内科",
                drug_code="D002",
                drug_name="药B",
                total_reminder_count=10,
                total_ddd_consumption=Decimal("100.00"),
                correlation=0.9,
                effectiveness_score=85.0
            ),
        ]
        result = detector.detect_inefficient_combinations(aggregates)
        # Should detect the inefficient one (score 25 < 40 threshold)
        assert len(result) >= 1

    def test_generate_recommendations_empty(self):
        """Test recommendation generation with empty data"""
        detector = InefficiencyDetector()
        result = detector.generate_recommendations([])
        assert result == []

    def test_generate_recommendations_normal(self):
        """Test recommendation generation with data"""
        detector = InefficiencyDetector()
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                total_reminder_count=100,
                total_ddd_consumption=Decimal("50.00"),
                correlation=0.2,
                effectiveness_score=25.0
            ),
        ]
        detector.detect_inefficient_combinations(aggregates)
        recommendations = detector.generate_recommendations(aggregates)
        assert isinstance(recommendations, list)

    def test_priority_list(self):
        """Test priority list generation"""
        detector = InefficiencyDetector()
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                total_reminder_count=100,
                total_ddd_consumption=Decimal("50.00"),
                correlation=0.2,
                effectiveness_score=25.0
            ),
            DeptDrugAggregate(
                department="心内科",
                drug_code="D002",
                drug_name="药B",
                total_reminder_count=80,
                total_ddd_consumption=Decimal("40.00"),
                correlation=0.1,
                effectiveness_score=15.0
            ),
        ]
        detector.detect_inefficient_combinations(aggregates)
        priority = detector.get_priority_list()
        assert isinstance(priority, list)

    def test_no_inefficient_when_high_score(self):
        """Test no inefficient detected when all scores are high"""
        detector = InefficiencyDetector()
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                total_reminder_count=10,
                total_ddd_consumption=Decimal("100.00"),
                correlation=0.9,
                effectiveness_score=85.0
            ),
        ]
        result = detector.detect_inefficient_combinations(aggregates)
        assert len(result) == 0