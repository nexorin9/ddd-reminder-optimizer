"""Tests for effectiveness_scorer module"""
import pytest
from decimal import Decimal
from analysis_engine.effectiveness_scorer import EffectivenessScorer
from data_adapter.models import DeptDrugAggregate


class TestEffectivenessScorer:
    """Test suite for EffectivenessScorer"""

    def test_init(self):
        """Test scorer initialization"""
        scorer = EffectivenessScorer()
        assert scorer is not None

    def test_score_aggregates_empty(self):
        """Test scoring with empty aggregate list"""
        scorer = EffectivenessScorer()
        result = scorer.score_aggregates([], {})
        assert result == []

    def test_score_aggregates_normal(self):
        """Test scoring with normal data"""
        scorer = EffectivenessScorer()
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="阿莫西林胶囊",
                total_reminder_count=10,
                total_ddd_consumption=Decimal("100.00"),
                correlation=0.8,
                effectiveness_score=None
            ),
        ]
        correlations = {("呼吸内科", "D001"): 0.8}
        result = scorer.score_aggregates(aggregates, correlations)
        assert len(result) == 1
        assert result[0].effectiveness_score is not None

    def test_correlation_weight(self):
        """Test correlation weight is applied"""
        scorer = EffectivenessScorer()
        # Verify correlation weight constant exists
        assert hasattr(scorer, 'CORRELATION_WEIGHT')
        assert scorer.CORRELATION_WEIGHT == 0.4

    def test_reminder_density_weight(self):
        """Test reminder density weight is applied"""
        scorer = EffectivenessScorer()
        assert hasattr(scorer, 'REMINDER_DENSITY_WEIGHT')
        assert scorer.REMINDER_DENSITY_WEIGHT == 0.3

    def test_consumption_weight(self):
        """Test DDD consumption weight is applied"""
        scorer = EffectivenessScorer()
        assert hasattr(scorer, 'DDD_CONSUMPTION_WEIGHT')
        assert scorer.DDD_CONSUMPTION_WEIGHT == 0.3

    def test_score_range(self):
        """Test score is within valid range"""
        scorer = EffectivenessScorer()
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                total_reminder_count=10,
                total_ddd_consumption=Decimal("100.00"),
                correlation=0.9,
                effectiveness_score=None
            ),
        ]
        correlations = {("呼吸内科", "D001"): 0.9}
        result = scorer.score_aggregates(aggregates, correlations)
        assert 0 <= result[0].effectiveness_score <= 100

    def test_score_correlation_high(self):
        """Test scoring high correlation"""
        scorer = EffectivenessScorer()
        score = scorer.score_correlation(0.8)
        assert score == 100

    def test_score_correlation_medium(self):
        """Test scoring medium correlation"""
        scorer = EffectivenessScorer()
        score = scorer.score_correlation(0.5)
        assert score == 70

    def test_score_correlation_low(self):
        """Test scoring low correlation"""
        scorer = EffectivenessScorer()
        score = scorer.score_correlation(0.3)
        assert score == 40

    def test_score_correlation_none(self):
        """Test scoring when correlation is None"""
        scorer = EffectivenessScorer()
        score = scorer.score_correlation(None)
        assert score == 50

    def test_score_reminder_density_high_efficiency(self):
        """Test high efficiency reminder density"""
        scorer = EffectivenessScorer()
        # Low density = high score
        score = scorer.score_reminder_density(5, 100)
        assert score >= 80

    def test_score_reminder_density_low_efficiency(self):
        """Test low efficiency reminder density"""
        scorer = EffectivenessScorer()
        # High density = low score
        score = scorer.score_reminder_density(100, 50)
        assert score == 20

    def test_get_score_level_efficient(self):
        """Test efficient score level"""
        scorer = EffectivenessScorer()
        level = scorer.get_score_level(85)
        assert level == '高效'

    def test_get_score_level_medium(self):
        """Test medium score level"""
        scorer = EffectivenessScorer()
        level = scorer.get_score_level(65)
        assert level == '中等'

    def test_get_score_level_low(self):
        """Test low score level"""
        scorer = EffectivenessScorer()
        level = scorer.get_score_level(45)
        assert level == '低效'

    def test_get_score_level_very_low(self):
        """Test very low score level"""
        scorer = EffectivenessScorer()
        level = scorer.get_score_level(30)
        assert level == '极低效'

    def test_is_inefficient_true(self):
        """Test is_inefficient returns True for low scores"""
        scorer = EffectivenessScorer()
        assert scorer.is_inefficient(35) is True

    def test_is_inefficient_false(self):
        """Test is_inefficient returns False for high scores"""
        scorer = EffectivenessScorer()
        assert scorer.is_inefficient(60) is False