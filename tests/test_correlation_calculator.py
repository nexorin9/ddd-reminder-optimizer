"""Tests for correlation_calculator module"""
import pytest
from decimal import Decimal
from analysis_engine.correlation_calculator import CorrelationCalculator
from data_adapter.models import DeptDrugAggregate


class TestCorrelationCalculator:
    """Test suite for CorrelationCalculator"""

    def test_init(self):
        """Test calculator initialization"""
        calc = CorrelationCalculator()
        assert calc is not None
        assert calc.min_samples == 5

    def test_init_custom_min_samples(self):
        """Test calculator with custom min_samples"""
        calc = CorrelationCalculator(min_samples=3)
        assert calc.min_samples == 3

    def test_calculate_correlation_normal(self):
        """Test correlation calculation with normal data"""
        calc = CorrelationCalculator()
        # Create sample data with single item
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="阿莫西林胶囊",
                total_reminder_count=10,
                total_ddd_consumption=Decimal("100.00"),
                correlation=None,
                effectiveness_score=None
            ),
        ]

        # Test that calculation doesn't raise errors
        result = calc.calculate_correlation_from_aggregates(aggregates)
        assert isinstance(result, dict)

    def test_calculate_correlation_empty(self):
        """Test correlation calculation with empty data"""
        calc = CorrelationCalculator()
        result = calc.calculate_correlation_from_aggregates([])
        assert isinstance(result, dict)
        assert len(result) == 0

    def test_get_correlation_level_high(self):
        """Test high correlation level"""
        calc = CorrelationCalculator()
        level = calc.get_correlation_level(0.8)
        assert level == '高'

    def test_get_correlation_level_medium(self):
        """Test medium correlation level"""
        calc = CorrelationCalculator()
        level = calc.get_correlation_level(0.5)
        assert level == '中'

    def test_get_correlation_level_low(self):
        """Test low correlation level"""
        calc = CorrelationCalculator()
        level = calc.get_correlation_level(0.3)
        assert level == '低'

    def test_get_correlation_level_none(self):
        """Test correlation level when correlation is None"""
        calc = CorrelationCalculator()
        level = calc.get_correlation_level(None)
        assert level == '数据不足'

    def test_get_all_correlations(self):
        """Test getting all correlations"""
        calc = CorrelationCalculator()
        aggregates = [
            DeptDrugAggregate(
                department="呼吸内科",
                drug_code="D001",
                drug_name="药A",
                total_reminder_count=10,
                total_ddd_consumption=Decimal("100.00"),
                correlation=None,
                effectiveness_score=None
            ),
        ]
        calc.calculate_correlation_from_aggregates(aggregates)
        all_corr = calc.get_all_correlations()
        assert isinstance(all_corr, dict)

    def test_calculate_correlation_direct(self):
        """Test direct correlation calculation"""
        calc = CorrelationCalculator()
        result = calc.calculate_correlation([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
        assert result is not None
        assert 0.9 < result <= 1.0

    def test_calculate_correlation_insufficient_samples(self):
        """Test correlation with insufficient samples"""
        calc = CorrelationCalculator(min_samples=5)
        result = calc.calculate_correlation([1, 2], [2, 4])
        assert result is None

    def test_calculate_correlation_zero_variance(self):
        """Test correlation with zero variance"""
        calc = CorrelationCalculator()
        result = calc.calculate_correlation([1, 1, 1, 1], [1, 2, 3, 4])
        assert result is None