import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from cost_engine import (
    calculate_concrete_cost, calculate_rebar_cost,
    calculate_duration, calculate_profit,
    calculate_roi, calculate_cost_per_m2,
    PERMIT_MONTHS, FOUNDATION_MONTHS, FINISHING_MONTHS, RATE_PER_FLOOR,
)

def test_concrete_cost_basic():
    assert calculate_concrete_cost(100, 3000) == 300_000.0

def test_rebar_cost_basic():
    assert calculate_rebar_cost(10, 25000) == 250_000.0

def test_concrete_negative_raises():
    with pytest.raises(ValueError):
        calculate_concrete_cost(-10, 3000)

def test_duration_faz_based():
    # 8 kat: 3 + 2 + 6.4 + 2.5 = 13.9
    d = calculate_duration(8, include_permit=True)
    expected = PERMIT_MONTHS + FOUNDATION_MONTHS + (8 * RATE_PER_FLOOR) + FINISHING_MONTHS
    assert abs(d - expected) < 0.001

def test_duration_no_permit():
    d_with    = calculate_duration(8, include_permit=True)
    d_without = calculate_duration(8, include_permit=False)
    assert abs(d_with - d_without - PERMIT_MONTHS) < 0.001

def test_duration_scales_correctly():
    # 20 kat eskiden 30 ay gelirdi, şimdi ~23.5 olmalı
    d = calculate_duration(20)
    assert d < 25   # eski formüle (30) göre daha gerçekçi

def test_duration_zero_raises():
    with pytest.raises(ValueError):
        calculate_duration(0)

def test_profit_and_roi():
    assert calculate_profit(1_000_000, 1_500_000) == 500_000.0
    assert calculate_roi(1_000_000, 200_000) == pytest.approx(20.0)
