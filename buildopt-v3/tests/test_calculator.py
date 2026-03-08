import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from buildopt.calculator import compute_scenario, ScenarioResult

BASE = dict(
    concrete_volume=500.0, rebar_weight=40.0,
    concrete_unit_price=3000.0, rebar_unit_price=25000.0,
    floor_count=8, daily_labor=2000.0,
    region_factor=1.0, region="Diğer",
    sale_price=20_000_000.0, area_m2=2000.0,
)

def test_returns_scenario():
    r = compute_scenario(**BASE)
    assert isinstance(r, ScenarioResult)
    assert r.total_cost > 0

def test_donut_consistency():
    """Düzeltme 1: kalem toplamı total_cost'a eşit olmalı."""
    r = compute_scenario(**BASE)
    kalem_toplam = r.concrete_cost + r.rebar_cost + r.labor_cost + r.infra_cost + r.overhead_cost + r.vat_cost
    assert abs(kalem_toplam - r.total_cost) < 1.0   # 1 TL tolerans

def test_workers_calculated():
    """Düzeltme 3: ekip büyüklüğü alan bazlı."""
    r = compute_scenario(**BASE)
    assert r.workers >= 5

def test_workers_scales_with_area():
    small = compute_scenario(**{**BASE, "area_m2": 500.0})
    large = compute_scenario(**{**BASE, "area_m2": 5000.0})
    assert large.workers > small.workers

def test_land_cost_included():
    """Düzeltme 5: arsa total_investment'a eklenmeli."""
    without = compute_scenario(**BASE, land_cost=0)
    with_   = compute_scenario(**BASE, land_cost=1_000_000)
    assert with_.total_investment == without.total_investment + 1_000_000

def test_roi_on_investment_lower():
    """Arsa dahil ROI, inşaat ROI'den düşük olmalı (pay aynı, payda büyük)."""
    r = compute_scenario(**BASE, land_cost=5_000_000)
    assert r.roi_on_investment < r.roi

def test_inflation_increases_cost():
    """Düzeltme 4: enflasyon maliyeti artırmalı."""
    without = compute_scenario(**BASE, include_inflation=False)
    with_   = compute_scenario(**BASE, include_inflation=True, monthly_inflation=0.025)
    assert with_.total_cost > without.total_cost

def test_istanbul_higher_than_other():
    """Düzeltme 6: İstanbul > Diğer olmalı."""
    other    = compute_scenario(**{**BASE, "region": "Diğer"})
    istanbul = compute_scenario(**{**BASE, "region": "İstanbul"})
    assert istanbul.total_cost > other.total_cost

def test_worst_case_more_expensive():
    base  = compute_scenario(**BASE)
    worst = compute_scenario(**BASE, mat_increase_pct=10, delay_months=2, sale_drop_pct=5)
    assert worst.total_cost > base.total_cost
    assert worst.profit < base.profit

def test_profit_equals_sale_minus_cost():
    r = compute_scenario(**BASE)
    assert abs(r.profit - (r.sale_price - r.total_cost)) < 1.0
