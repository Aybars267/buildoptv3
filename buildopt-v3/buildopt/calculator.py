# buildopt/calculator.py  –  v3
# Tüm 8 düzeltme uygulandı.
from __future__ import annotations
from dataclasses import dataclass
from cost_engine import (
    calculate_concrete_cost,
    calculate_rebar_cost,
    calculate_duration,
    calculate_profit,
    calculate_roi,
    calculate_cost_per_m2,
)
from buildopt.config import (
    WORKDAYS_PER_MONTH,
    WORKERS_PER_1000M2,
    INFRA_RATE,
    REGION_LABOR_FACTOR,
    REGION_MATERIAL_FACTOR,
)
from buildopt.inflation import real_material_cost, real_labor_cost


# ── Düzeltme 7: Ölçekli overhead oranı ───────────────────────────────────
def _overhead_rate(area_m2: float) -> float:
    """Proje büyüklüğüne göre genel gider oranı."""
    if area_m2 <= 0:      return 0.08
    if area_m2 < 2_000:   return 0.12
    if area_m2 < 10_000:  return 0.08
    if area_m2 < 50_000:  return 0.06
    return 0.04


@dataclass
class ScenarioResult:
    concrete_cost:      float
    rebar_cost:         float
    labor_cost:         float
    infra_cost:         float
    overhead_cost:      float
    vat_cost:           float
    land_cost:          float   # Düzeltme 5
    total_cost:         float
    total_investment:   float   # Düzeltme 5: arsa + inşaat
    duration:           float
    profit:             float
    roi:                float
    roi_on_investment:  float   # Düzeltme 5: arsa dahil ROI
    cost_per_m2:        float
    sale_price:         float
    workers:            int     # Düzeltme 3


def compute_scenario(
    concrete_volume:      float,
    rebar_weight:         float,
    concrete_unit_price:  float,
    rebar_unit_price:     float,
    floor_count:          int,
    daily_labor:          float,
    region_factor:        float,   # geriye dönük uyumluluk (artık kullanılmıyor)
    sale_price:           float,
    area_m2:              float = 0.0,
    include_infra:        bool  = True,
    include_overhead:     bool  = True,
    include_vat:          bool  = False,
    include_inflation:    bool  = False,   # Düzeltme 4
    monthly_inflation:    float = 0.025,   # Düzeltme 4
    land_cost:            float = 0.0,     # Düzeltme 5
    region:               str   = "Diğer", # Düzeltme 6
    mat_increase_pct:     float = 0.0,
    delay_months:         float = 0.0,
    sale_drop_pct:        float = 0.0,
) -> ScenarioResult:

    # ── Düzeltme 6: Bileşen bazlı bölge katsayısı ────────────────────────
    labor_factor    = REGION_LABOR_FACTOR.get(region, region_factor)
    material_factor = REGION_MATERIAL_FACTOR.get(region, region_factor)

    # ── Malzeme artış faktörü (senaryo) ──────────────────────────────────
    mat_factor = 1 + mat_increase_pct / 100.0

    # ── Ham maliyetler ────────────────────────────────────────────────────
    concrete_cost_raw = calculate_concrete_cost(concrete_volume, concrete_unit_price) * mat_factor
    rebar_cost_raw    = calculate_rebar_cost(rebar_weight, rebar_unit_price) * mat_factor

    # ── Düzeltme 2: Faz bazlı süre ───────────────────────────────────────
    duration = calculate_duration(floor_count) + delay_months

    # ── Düzeltme 3: Ekip büyüklüğü modeli ────────────────────────────────
    if area_m2 and area_m2 > 0:
        workers = max(5, round(area_m2 / 1000 * WORKERS_PER_1000M2))
    else:
        workers = max(5, round(concrete_volume / 100))

    labor_cost_raw = duration * WORKDAYS_PER_MONTH * daily_labor * workers

    # ── Düzeltme 4: Enflasyon modeli ─────────────────────────────────────
    if include_inflation:
        concrete_cost_raw = real_material_cost(concrete_cost_raw, duration, monthly_inflation)
        rebar_cost_raw    = real_material_cost(rebar_cost_raw,    duration, monthly_inflation)
        labor_cost_raw    = real_labor_cost(labor_cost_raw,       duration, monthly_inflation)

    # ── Düzeltme 6: Bölge katsayısını bileşen bazlı uygula ───────────────
    concrete_cost = concrete_cost_raw * material_factor
    rebar_cost    = rebar_cost_raw    * material_factor
    labor_cost    = labor_cost_raw    * labor_factor

    # ── Ek maliyetler ─────────────────────────────────────────────────────
    raw_material  = concrete_cost + rebar_cost + labor_cost

    # Düzeltme 7: ölçekli overhead
    eff_overhead  = _overhead_rate(area_m2) if include_overhead else 0.0
    infra_cost    = raw_material * INFRA_RATE if include_infra else 0.0
    overhead_cost = raw_material * eff_overhead

    subtotal      = raw_material + infra_cost + overhead_cost
    vat_cost      = subtotal * 0.20 if include_vat else 0.0
    total_cost    = subtotal + vat_cost

    # ── Düzeltme 5: Arsa dahil toplam yatırım ─────────────────────────────
    total_investment  = total_cost + land_cost

    # ── Kâr & metrikler ───────────────────────────────────────────────────
    adj_sale          = sale_price * (1 - sale_drop_pct / 100.0)
    profit            = calculate_profit(total_cost, adj_sale)
    roi               = calculate_roi(total_cost, profit)
    roi_on_investment = calculate_roi(total_investment, profit)
    c_per_m2          = calculate_cost_per_m2(total_cost, area_m2) if area_m2 > 0 else 0.0

    # ── Düzeltme 1: Region factor çift uygulama bug'ı düzeltildi ─────────
    # Kalemler zaten kendi katsayılarıyla hesaplandı.
    # Orantılı dağıtım (donut chart tutarlılığı için):
    total_components = concrete_cost + rebar_cost + labor_cost + infra_cost + overhead_cost + vat_cost
    ratio = total_cost / total_components if total_components > 0 else 1.0

    return ScenarioResult(
        concrete_cost     = concrete_cost     * ratio,
        rebar_cost        = rebar_cost        * ratio,
        labor_cost        = labor_cost        * ratio,
        infra_cost        = infra_cost        * ratio,
        overhead_cost     = overhead_cost     * ratio,
        vat_cost          = vat_cost          * ratio,
        land_cost         = land_cost,
        total_cost        = total_cost,
        total_investment  = total_investment,
        duration          = duration,
        profit            = profit,
        roi               = roi,
        roi_on_investment = roi_on_investment,
        cost_per_m2       = c_per_m2,
        sale_price        = adj_sale,
        workers           = workers,
    )
