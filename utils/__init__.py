"""
Utilities package initialization
"""
from .data_loader import (
    load_compare_data,
    load_single_keyword_data,
    load_all_data,
    load_compare_data_cached,
    load_single_keyword_cached,
    load_all_data_cached
)

from .trend_analyzer import (
    calculate_linear_regression,
    calculate_ma_trend,
    calculate_compound_growth_rate,
    calculate_recent_momentum,
    calculate_trend_metrics
)

__all__ = [
    'load_compare_data',
    'load_single_keyword_data',
    'load_all_data',
    'load_compare_data_cached',
    'load_single_keyword_cached',
    'load_all_data_cached',
    'calculate_linear_regression',
    'calculate_ma_trend',
    'calculate_compound_growth_rate',
    'calculate_recent_momentum',
    'calculate_trend_metrics'
]
