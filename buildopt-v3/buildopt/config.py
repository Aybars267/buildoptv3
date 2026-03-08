# buildopt/config.py  –  v3

# ── Bölge katsayıları (geriye dönük uyumluluk için bırakıldı) ─────────────
REGION_FACTORS: dict = {
    "Diğer":    1.00,
    "Ankara":   1.05,
    "İzmir":    1.10,
    "İstanbul": 1.15,
    "Bursa":    1.08,
    "Antalya":  1.07,
    "Adana":    1.03,
    "Konya":    1.02,
}

# ── Bileşen bazlı bölge katsayıları (Düzeltme 6) ─────────────────────────
REGION_LABOR_FACTOR: dict = {
    "Diğer":    1.00,
    "Ankara":   1.08,
    "İzmir":    1.12,
    "İstanbul": 1.22,
    "Bursa":    1.10,
    "Antalya":  1.09,
    "Adana":    1.02,
    "Konya":    1.01,
}

REGION_MATERIAL_FACTOR: dict = {
    "Diğer":    1.00,
    "Ankara":   1.04,
    "İzmir":    1.08,
    "İstanbul": 1.10,
    "Bursa":    1.06,
    "Antalya":  1.05,
    "Adana":    1.02,
    "Konya":    1.01,
}

# ── İşçilik ───────────────────────────────────────────────────────────────
DEFAULT_DAILY_LABOR_TL: float = 2000.0
WORKDAYS_PER_MONTH: int = 26
WORKERS_PER_1000M2: int = 4   # ekip büyüklüğü katsayısı (Düzeltme 3)

# ── Varsayılanlar ─────────────────────────────────────────────────────────
DEFAULT_STOREYS: int = 8
DEFAULT_CONCRETE_PRICE: float = 3_000.0
DEFAULT_REBAR_PRICE: float    = 25_000.0

# ── Gider oranları ────────────────────────────────────────────────────────
INFRA_RATE: float = 0.10
VAT_RATE: float   = 0.20
# Overhead artık ölçekli hesaplanıyor (Düzeltme 7) — sabit kaldırıldı

# ── Enflasyon ─────────────────────────────────────────────────────────────
DEFAULT_MONTHLY_INFLATION: float = 0.025   # %2.5/ay

# ── Proje kaydetme ────────────────────────────────────────────────────────
PROJECTS_KEY: str = "bo_saved_projects"
