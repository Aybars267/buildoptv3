import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from buildopt.inflation import inflate_cost, real_material_cost, real_labor_cost

def test_inflate_zero_months():
    assert inflate_cost(1_000_000, 0) == 1_000_000.0

def test_inflate_increases():
    assert inflate_cost(1_000_000, 6, 0.025) > 1_000_000.0

def test_material_midpoint():
    # 12 ay sürede malzeme orta noktada → 6 ay enflasyon
    base   = real_material_cost(1_000_000, 12, 0.025)
    manual = inflate_cost(1_000_000, 6, 0.025)
    assert abs(base - manual) < 0.001

def test_labor_60pct():
    base   = real_labor_cost(1_000_000, 10, 0.025)
    manual = inflate_cost(1_000_000, 6, 0.025)
    assert abs(base - manual) < 0.001
