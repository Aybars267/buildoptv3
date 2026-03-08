# buildopt/quantity_model.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Literal, Tuple

SeismicLevel  = Literal["Düşük", "Orta", "Yüksek"]
BuildingType  = Literal["Konut", "Ofis", "Endüstriyel"]

# ── Kat bandları: 1-5, 6-10, 11-20, 21+ ──────────────────────────────────
_BAND_LIMITS = (5, 10, 20)

def _band_idx(storeys: int) -> int:
    if storeys <= _BAND_LIMITS[0]: return 0
    if storeys <= _BAND_LIMITS[1]: return 1
    if storeys <= _BAND_LIMITS[2]: return 2
    return 3

# ── CUI tabloları (m³/m²) ─────────────────────────────────────────────────
_CUI: dict = {
    "Konut": (
        (0.36, 0.33, 0.42),
        (0.40, 0.36, 0.46),
        (0.44, 0.40, 0.52),
        (0.48, 0.44, 0.58),
    ),
    "Ofis": (
        (0.32, 0.28, 0.38),
        (0.35, 0.31, 0.42),
        (0.38, 0.34, 0.46),
        (0.42, 0.38, 0.50),
    ),
    "Endüstriyel": (
        (0.22, 0.18, 0.28),
        (0.25, 0.20, 0.30),
        (0.27, 0.22, 0.33),
        (0.30, 0.25, 0.36),
    ),
}

# ── Çelik tabloları (kg/m²) ───────────────────────────────────────────────
_STEEL: dict = {
    "Konut": (
        (40.0, 35.0, 48.0),
        (45.0, 40.0, 52.0),
        (50.0, 45.0, 55.0),
        (55.0, 50.0, 65.0),
    ),
    "Ofis": (
        (38.0, 33.0, 45.0),
        (42.0, 37.0, 49.0),
        (46.0, 41.0, 53.0),
        (50.0, 45.0, 60.0),
    ),
    "Endüstriyel": (
        (28.0, 22.0, 35.0),
        (30.0, 25.0, 37.0),
        (33.0, 27.0, 40.0),
        (36.0, 30.0, 44.0),
    ),
}

_SEISMIC_DELTA: dict = {"Düşük": -2.0, "Orta": 0.0, "Yüksek": 3.0}


@dataclass(frozen=True)
class QuantityResult:
    concrete_m3:      float
    rebar_ton:        float
    concrete_m3_low:  float
    concrete_m3_high: float
    rebar_ton_low:    float
    rebar_ton_high:   float
    cui_used:         float
    steel_kg_m2_used: float


def estimate_quantities(
    area_m2: float,
    storeys: int,
    building_type: BuildingType = "Konut",
    seismic: SeismicLevel = "Yüksek",
) -> QuantityResult:
    """
    Bina tipine göre beton ve donatı miktarı tahmini.
    area_m2: toplam inşaat alanı (tüm katlar).
    """
    area = float(area_m2)
    st   = int(storeys)
    if area <= 0 or st <= 0:
        raise ValueError("Alan ve kat sayısı pozitif olmalı.")

    idx = _band_idx(st)
    bt  = building_type if building_type in _CUI else "Konut"

    cui, cui_low, cui_high = _CUI[bt][idx]
    base_steel, steel_low, steel_high = _STEEL[bt][idx]
    d = _SEISMIC_DELTA.get(seismic, 0.0)

    steel       = base_steel + d
    steel_low   = max(20.0, steel_low  + d)
    steel_high  = min(85.0, steel_high + d)
    cui_low     = max(0.15, cui_low)
    cui_high    = min(0.75, cui_high)

    return QuantityResult(
        concrete_m3      = area * cui,
        rebar_ton        = (area * steel) / 1000.0,
        concrete_m3_low  = area * cui_low,
        concrete_m3_high = area * cui_high,
        rebar_ton_low    = (area * steel_low)  / 1000.0,
        rebar_ton_high   = (area * steel_high) / 1000.0,
        cui_used         = cui,
        steel_kg_m2_used = steel,
    )


# Geriye dönük uyumluluk için eski fonksiyon adı
def estimate_quantities_residential(
    area_m2: float,
    storeys: int,
    seismic: SeismicLevel = "Yüksek",
) -> QuantityResult:
    return estimate_quantities(area_m2, storeys, "Konut", seismic)
