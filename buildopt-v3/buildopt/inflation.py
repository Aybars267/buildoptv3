# buildopt/inflation.py  –  Enflasyon modeli (Düzeltme 4)
from __future__ import annotations
from buildopt.config import DEFAULT_MONTHLY_INFLATION


def inflate_cost(
    base_cost: float,
    months_from_now: float,
    monthly_rate: float = DEFAULT_MONTHLY_INFLATION,
) -> float:
    """Bileşik enflasyon ile belirli ay sonraki maliyet."""
    return base_cost * ((1 + monthly_rate) ** months_from_now)


def real_material_cost(
    base_cost: float,
    duration_months: float,
    monthly_rate: float = DEFAULT_MONTHLY_INFLATION,
) -> float:
    """
    Malzeme inşaatın ortasında alınıyor varsayımı.
    Örnek: 14 ay inşaat, %2.5/ay → 7 ay sonraki fiyat ≈ %19 daha pahalı.
    """
    mid_point = duration_months / 2
    return inflate_cost(base_cost, mid_point, monthly_rate)


def real_labor_cost(
    base_cost: float,
    duration_months: float,
    monthly_rate: float = DEFAULT_MONTHLY_INFLATION,
) -> float:
    """
    İşçilik aylara yayılır — ağırlıklı ortalama %60 noktasında.
    """
    mid_point = duration_months * 0.6
    return inflate_cost(base_cost, mid_point, monthly_rate)
