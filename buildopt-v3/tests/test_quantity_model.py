# tests/test_quantity_model.py
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from buildopt.quantity_model import estimate_quantities, QuantityResult

def test_konut_basic():
    r = estimate_quantities(2000, 8, "Konut", "Yüksek")
    assert r.concrete_m3 > 0
    assert r.rebar_ton > 0
    assert r.concrete_m3_low < r.concrete_m3 < r.concrete_m3_high
    assert r.rebar_ton_low < r.rebar_ton < r.rebar_ton_high

def test_ofis_lower_than_konut():
    k = estimate_quantities(2000, 8, "Konut", "Orta")
    o = estimate_quantities(2000, 8, "Ofis",  "Orta")
    assert o.concrete_m3 < k.concrete_m3
    assert o.rebar_ton   < k.rebar_ton

def test_endustriyel_lowest():
    o = estimate_quantities(2000, 8, "Ofis",        "Orta")
    e = estimate_quantities(2000, 8, "Endüstriyel", "Orta")
    assert e.concrete_m3 < o.concrete_m3

def test_seismic_high_more_rebar():
    low  = estimate_quantities(1000, 5, "Konut", "Düşük")
    high = estimate_quantities(1000, 5, "Konut", "Yüksek")
    assert high.rebar_ton > low.rebar_ton

def test_band_increases_with_storeys():
    low_rise  = estimate_quantities(1000, 3,  "Konut", "Orta")
    high_rise = estimate_quantities(1000, 15, "Konut", "Orta")
    assert high_rise.concrete_m3 > low_rise.concrete_m3

def test_negative_area_raises():
    with pytest.raises(ValueError):
        estimate_quantities(-100, 8, "Konut")

def test_zero_storeys_raises():
    with pytest.raises(ValueError):
        estimate_quantities(1000, 0, "Konut")

def test_result_is_dataclass():
    r = estimate_quantities(500, 5, "Konut")
    assert isinstance(r, QuantityResult)
