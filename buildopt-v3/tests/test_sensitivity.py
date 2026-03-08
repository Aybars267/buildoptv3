import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from buildopt.sensitivity import run_sensitivity, SensitivityResult

BASE = dict(
    concrete_volume=500.0, rebar_weight=40.0,
    concrete_unit_price=3000.0, rebar_unit_price=25000.0,
    floor_count=8, daily_labor=2000.0,
    region_factor=1.0, region="Diğer",
    sale_price=20_000_000.0, area_m2=2000.0,
)

def test_returns_list():
    results = run_sensitivity(BASE)
    assert isinstance(results, list)
    assert len(results) > 0

def test_sorted_by_impact():
    results = run_sensitivity(BASE)
    impacts = [abs(r.impact_range) for r in results]
    assert impacts == sorted(impacts, reverse=True)

def test_result_type():
    results = run_sensitivity(BASE)
    assert isinstance(results[0], SensitivityResult)

def test_sale_price_high_impact():
    """Satış fiyatı genellikle en yüksek etkiye sahip."""
    results = run_sensitivity(BASE)
    top_param = results[0].param_name
    assert "Satış" in top_param or "Fiyat" in top_param or "Beton" in top_param
