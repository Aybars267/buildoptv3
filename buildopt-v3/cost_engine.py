# cost_engine.py  –  Temel hesaplama motoru (v3)
from __future__ import annotations

# ── Süre sabitleri ────────────────────────────────────────────────────────
PERMIT_MONTHS     = 3.0   # ruhsat süreci
FOUNDATION_MONTHS = 2.0   # zemin + temel
FINISHING_MONTHS  = 2.5   # ince işler, altyapı bağlantıları
RATE_PER_FLOOR    = 0.8   # kaba inşaat: kat başına ay


def calculate_concrete_cost(volume_m3: float, unit_price: float = 3000.0) -> float:
    """Beton maliyeti = hacim × birim fiyat."""
    if volume_m3 < 0 or unit_price < 0:
        raise ValueError("Negatif değer girilemez.")
    return volume_m3 * unit_price


def calculate_rebar_cost(weight_ton: float, unit_price: float = 25000.0) -> float:
    """Donatı maliyeti = ağırlık × birim fiyat."""
    if weight_ton < 0 or unit_price < 0:
        raise ValueError("Negatif değer girilemez.")
    return weight_ton * unit_price


def calculate_total_cost(concrete_cost: float, rebar_cost: float) -> float:
    """(CLI uyumluluğu) işçilik %20 varsayımlı toplam."""
    labor = (concrete_cost + rebar_cost) * 0.20
    return concrete_cost + rebar_cost + labor


def calculate_duration(floor_count: int, include_permit: bool = True) -> float:
    """
    Faz bazlı inşaat süresi (ay).
    Ruhsat + temel + kaba inşaat + ince işler ayrı modellendi.

    Örnekler:
        8 kat  → 3 + 2 + 6.4 + 2.5 = 13.9 ay  (eski: 12.0)
        20 kat → 3 + 2 + 16.0 + 2.5 = 23.5 ay (eski: 30.0)
    """
    if floor_count <= 0:
        raise ValueError("Kat sayısı pozitif olmalı.")
    construction = floor_count * RATE_PER_FLOOR
    base = FOUNDATION_MONTHS + construction + FINISHING_MONTHS
    return base + (PERMIT_MONTHS if include_permit else 0)


def calculate_profit(total_cost: float, sale_price: float) -> float:
    """Kâr = satış geliri − toplam maliyet."""
    return sale_price - total_cost


def calculate_roi(total_cost: float, profit: float) -> float:
    """ROI (%) = kâr / toplam maliyet × 100."""
    if total_cost <= 0:
        return 0.0
    return (profit / total_cost) * 100.0


def calculate_cost_per_m2(total_cost: float, area_m2: float) -> float:
    """m² başına maliyet."""
    if area_m2 <= 0:
        return 0.0
    return total_cost / area_m2


def calculate_breakeven_price(total_cost: float, area_m2: float) -> float:
    """Başabaş satış fiyatı."""
    return total_cost


def calculate_payback_months(total_cost: float, monthly_revenue: float) -> float:
    """Geri ödeme süresi (ay)."""
    if monthly_revenue <= 0:
        return float("inf")
    return total_cost / monthly_revenue
