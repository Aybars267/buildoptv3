# buildopt/quantity_service.py
from __future__ import annotations
from typing import Literal, Tuple
from buildopt.quantity_model import estimate_quantities, QuantityResult

BuildingType = Literal["Konut", "Ofis", "Endüstriyel"]
SeismicLevel = Literal["Düşük", "Orta", "Yüksek"]


def estimate_quantities_from_area(
    area_m2: float,
    storeys: int,
    building_type: BuildingType = "Konut",
    seismic: SeismicLevel = "Yüksek",
) -> Tuple[float, float]:
    """Sadece orta değerleri döndürür (concrete_m3, rebar_ton)."""
    q = estimate_quantities(area_m2, storeys, building_type, seismic)
    return q.concrete_m3, q.rebar_ton


def estimate_quantities_detail_from_area(
    area_m2: float,
    storeys: int,
    building_type: BuildingType = "Konut",
    seismic: SeismicLevel = "Yüksek",
) -> QuantityResult:
    """Güven bandı dahil tam sonucu döndürür."""
    return estimate_quantities(area_m2, storeys, building_type, seismic)
