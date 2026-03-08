# buildopt/sensitivity.py  –  Duyarlılık analizi (Düzeltme 8)
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class SensitivityResult:
    param_name:   str
    base_profit:  float
    low_profit:   float
    high_profit:  float
    low_delta:    float
    high_delta:   float
    impact_range: float


def run_sensitivity(base_kwargs: dict, pct: float = 10.0) -> list:
    """
    Her parametreyi ±pct% değiştirip kâr etkisini ölçer.
    Sonuçlar impact_range'e göre büyükten küçüğe sıralanır (Tornado).
    """
    # Import burada — döngüsel import önlemek için
    from buildopt.calculator import compute_scenario

    params_to_test = [
        ("concrete_unit_price", "Beton Birim Fiyatı"),
        ("rebar_unit_price",    "Donatı Birim Fiyatı"),
        ("sale_price",          "Satış Geliri"),
        ("daily_labor",         "Günlük İşçilik"),
        ("concrete_volume",     "Beton Miktarı (m³)"),
        ("rebar_weight",        "Donatı Miktarı (ton)"),
    ]

    base_result = compute_scenario(**base_kwargs)
    results = []

    for param, label in params_to_test:
        if param not in base_kwargs:
            continue

        base_val = base_kwargs[param]
        if base_val == 0:
            continue

        factor = pct / 100.0

        low_kwargs  = {**base_kwargs, param: base_val * (1 - factor)}
        high_kwargs = {**base_kwargs, param: base_val * (1 + factor)}

        low_result  = compute_scenario(**low_kwargs)
        high_result = compute_scenario(**high_kwargs)

        results.append(SensitivityResult(
            param_name   = label,
            base_profit  = base_result.profit,
            low_profit   = low_result.profit,
            high_profit  = high_result.profit,
            low_delta    = low_result.profit  - base_result.profit,
            high_delta   = high_result.profit - base_result.profit,
            impact_range = high_result.profit - low_result.profit,
        ))

    return sorted(results, key=lambda r: abs(r.impact_range), reverse=True)
