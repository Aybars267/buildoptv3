# tests/test_utils.py
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# utils.py Streamlit import içeriyor, mock edelim
import unittest.mock as mock
import sys
sys.modules['streamlit'] = mock.MagicMock()

from buildopt.utils import fmt_try, fmt_pct, validate_inputs

def test_fmt_try_basic():
    result = fmt_try(1_234_567)
    assert "1.234.567" in result
    assert "TL" in result

def test_fmt_try_zero():
    assert "0" in fmt_try(0)

def test_fmt_pct():
    assert "%" in fmt_pct(15.5)
    assert "15.5" in fmt_pct(15.5)

def test_validate_no_errors():
    inp = {
        "concrete_volume": 100.0,
        "rebar_weight": 10.0,
        "concrete_unit_price": 3000.0,
        "rebar_unit_price": 25000.0,
        "sale_price": 5_000_000.0,
    }
    assert validate_inputs(inp) == []

def test_validate_zero_volume():
    inp = {
        "concrete_volume": 0.0,
        "rebar_weight": 10.0,
        "concrete_unit_price": 3000.0,
        "rebar_unit_price": 25000.0,
        "sale_price": 5_000_000.0,
    }
    errors = validate_inputs(inp)
    assert len(errors) == 1

def test_validate_multiple_errors():
    inp = {
        "concrete_volume": 0,
        "rebar_weight": 0,
        "concrete_unit_price": 0,
        "rebar_unit_price": 0,
        "sale_price": 0,
    }
    errors = validate_inputs(inp)
    assert len(errors) == 5
