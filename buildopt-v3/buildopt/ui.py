# buildopt/ui.py  –  v3
from __future__ import annotations
import streamlit as st
from buildopt.config import (
    REGION_FACTORS, DEFAULT_DAILY_LABOR_TL,
    DEFAULT_CONCRETE_PRICE, DEFAULT_REBAR_PRICE, DEFAULT_STOREYS,
    DEFAULT_MONTHLY_INFLATION,
)


def _tr(x: float, decimals: int = 0) -> str:
    return f"{x:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def render_sidebar(estimate_quantities_from_area, estimate_quantities_detail_from_area) -> dict:
    with st.sidebar:
        st.header("⚙️ Mod & Bölge")
        mode = st.radio(
            "Hesap modu",
            ["🚀 Hızlı Mod (m² bazlı)", "🔧 Detaylı Mod (Beton & Donatı)"],
            index=0,
        )
        region = st.selectbox("Bölge", list(REGION_FACTORS.keys()), index=0)
        region_factor = REGION_FACTORS[region]
        st.caption(f"Bölge katsayısı: **{region_factor:.2f}**")

        st.divider()
        st.header("📐 Proje Girdileri")

        floor_count = None
        area_m2 = None
        building_type = None
        concrete_volume = 0.0
        rebar_weight = 0.0

        if mode.startswith("🚀"):
            st.caption("📌 Toplam inşaat alanı üzerinden hesaplanır.")
            area_kind = st.radio(
                "Alan türü",
                ["Toplam inşaat alanı", "Oturum alanı (tek kat)"],
                index=0,
            )
            if area_kind.startswith("Toplam"):
                total_area_m2 = st.number_input("Toplam inşaat alanı (m²)", min_value=1.0, value=2000.0, step=50.0)
                with st.expander("İsteğe bağlı: Kat sayısı", expanded=False):
                    floor_count = st.number_input("Kat sayısı", min_value=1, value=DEFAULT_STOREYS, step=1)
            else:
                floor_count = st.number_input("Kat sayısı", min_value=1, value=DEFAULT_STOREYS, step=1)
                footprint   = st.number_input("Oturum alanı (m²)", min_value=1.0, value=250.0, step=10.0)
                total_area_m2 = footprint * floor_count
                st.caption(f"➡️ Toplam: **{_tr(total_area_m2)} m²**")

            area_m2       = float(total_area_m2)
            building_type = st.selectbox("Bina tipi", ["Konut", "Ofis", "Endüstriyel"], index=0)
            seismic       = st.selectbox("Deprem bölgesi", ["Düşük", "Orta", "Yüksek"], index=2)

            concrete_volume, rebar_weight = estimate_quantities_from_area(
                area_m2, floor_count or DEFAULT_STOREYS, building_type, seismic
            )
            st.info(f"Tahmini:\n\n• Beton ≈ **{_tr(concrete_volume, 1)} m³**\n• Donatı ≈ **{_tr(rebar_weight, 2)} ton**")

            if st.checkbox("📊 Güven bandı göster", value=False):
                qd = estimate_quantities_detail_from_area(
                    area_m2, floor_count or DEFAULT_STOREYS, building_type, seismic
                )
                with st.expander("Detaylı Tahmin", expanded=True):
                    st.write(f"Beton: {qd.concrete_m3_low:.1f} – {qd.concrete_m3_high:.1f} m³")
                    st.write(f"Donatı: {qd.rebar_ton_low:.2f} – {qd.rebar_ton_high:.2f} ton")
                    st.caption(f"CUI: {qd.cui_used:.2f}  |  Çelik: {qd.steel_kg_m2_used:.1f} kg/m²")
        else:
            floor_count     = st.number_input("Kat sayısı", min_value=1, value=DEFAULT_STOREYS, step=1)
            concrete_volume = st.number_input("Beton (m³)", min_value=0.0, value=500.0, step=10.0)
            rebar_weight    = st.number_input("Donatı (ton)", min_value=0.0, value=40.0, step=1.0)

        # ── Düzeltme 5: Arsa ──────────────────────────────────────────────
        st.divider()
        st.header("🏘️ Arsa")
        include_land = st.checkbox("Arsa maliyeti dahil et", value=False)
        land_cost = 0.0
        if include_land:
            land_area  = st.number_input("Arsa alanı (m²)",        min_value=1.0,   value=500.0,    step=10.0)
            land_price = st.number_input("Arsa birim fiyatı (TL/m²)", min_value=0.0, value=15000.0, step=500.0)
            land_cost  = land_area * land_price
            st.caption(f"Arsa bedeli: **{_tr(land_cost)} TL**")

        st.divider()
        st.header("💰 Birim Fiyatlar")
        concrete_unit_price = st.number_input("Beton (TL/m³)",   min_value=0.0, value=DEFAULT_CONCRETE_PRICE, step=100.0)
        rebar_unit_price    = st.number_input("Donatı (TL/ton)", min_value=0.0, value=DEFAULT_REBAR_PRICE,    step=500.0)

        st.divider()
        sale_price = st.number_input("Toplam satış geliri (TL)", min_value=0.0, value=20_000_000.0, step=100_000.0)

        st.divider()
        st.header("👷 İşçilik")
        labor_mode = st.radio("İşçilik maliyeti", ["Varsayılan", "Manuel giriş"], index=0)
        daily_labor_tl = None
        if labor_mode == "Varsayılan":
            st.caption(f"Varsayılan: {_tr(DEFAULT_DAILY_LABOR_TL)} TL/adam-gün")
        else:
            daily_labor_tl = st.number_input("Günlük işçilik (TL/adam-gün)", min_value=0.0, value=DEFAULT_DAILY_LABOR_TL, step=50.0)

        st.divider()
        st.header("🏗️ Ek Maliyetler")
        include_infra    = st.checkbox("Altyapı (%10)", value=True)
        include_overhead = st.checkbox("Genel giderler (ölçekli)", value=True)
        include_vat      = st.checkbox("KDV (%20)", value=False)

        # ── Düzeltme 4: Enflasyon ─────────────────────────────────────────
        st.divider()
        st.header("📈 Enflasyon")
        include_inflation = st.checkbox("Enflasyon etkisini hesapla", value=False)
        monthly_inflation_pct = DEFAULT_MONTHLY_INFLATION * 100
        if include_inflation:
            monthly_inflation_pct = st.slider(
                "Aylık enflasyon (%)", min_value=0.5, max_value=8.0,
                value=float(DEFAULT_MONTHLY_INFLATION * 100), step=0.5,
            )
            st.caption(f"Yıllık etki ≈ %{((1 + monthly_inflation_pct/100)**12 - 1)*100:.1f}")

        st.divider()
        st.header("⚠️ Risk / Senaryo")
        mat_increase_pct = st.slider("Malzeme fiyat artışı (%)", 0, 30, 5)
        delay_months     = st.slider("Gecikme (ay)", 0, 6, 1)
        sale_drop_pct    = st.slider("Satış fiyat düşüşü (%)", 0, 20, 3)

        st.divider()
        calc_btn = st.button("✅ Analizi Hesapla", use_container_width=True)

    return {
        "mode":               mode,
        "region":             region,
        "region_factor":      region_factor,
        "floor_count":        floor_count,
        "area_m2":            area_m2,
        "building_type":      building_type,
        "concrete_volume":    float(concrete_volume),
        "rebar_weight":       float(rebar_weight),
        "concrete_unit_price":float(concrete_unit_price),
        "rebar_unit_price":   float(rebar_unit_price),
        "sale_price":         float(sale_price),
        "labor_mode":         labor_mode,
        "daily_labor_tl":     daily_labor_tl,
        "include_infra":      include_infra,
        "include_overhead":   include_overhead,
        "include_vat":        include_vat,
        "include_inflation":  include_inflation,
        "monthly_inflation":  monthly_inflation_pct / 100,
        "land_cost":          land_cost,
        "mat_increase_pct":   int(mat_increase_pct),
        "delay_months":       int(delay_months),
        "sale_drop_pct":      int(sale_drop_pct),
        "calc_btn":           bool(calc_btn),
    }


def bo_card(title: str, rows: list) -> None:
    html_rows = "".join(
        f'<div class="bo-row"><div class="label">{label}</div><div class="value">{value}</div></div>'
        for label, value in rows
    )
    st.markdown(
        f'<div class="bo-card"><div class="bo-card-header"><span>{title}</span></div>'
        f'<div class="bo-metrics">{html_rows}</div></div>',
        unsafe_allow_html=True,
    )


def risk_box(cost_diff: str, duration_diff: float, profit_diff: str, is_bad: bool) -> None:
    color = "#ef4444" if is_bad else "#16a34a"
    st.markdown(
        f"""<div style="background:white;border:2px solid {color};border-radius:16px;
                        padding:18px;margin-top:18px;box-shadow:0 10px 28px rgba(0,0,0,0.08);">
            <div style="font-weight:800;font-size:1.1rem;margin-bottom:10px;">
                📉 Risk Etkisi (Baz → En Kötü Senaryo)
            </div>
            <div style="font-size:1rem;">
                • Maliyet Artışı: <b>+{cost_diff}</b><br>
                • Süre Uzaması: <b>+{duration_diff:.1f} ay</b><br>
                • Kâr Değişimi: <b style="color:{color};">{profit_diff}</b>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, delta: str = "", color: str = "#1E3A5F") -> None:
    delta_html = f'<div style="font-size:0.85rem;color:{color};margin-top:4px;">{delta}</div>' if delta else ""
    html = (
        f'<div style="background:white;border-radius:12px;padding:16px;'
        f'box-shadow:0 4px 16px rgba(0,0,0,0.07);border-left:4px solid {color};">'
        f'<div style="font-size:0.8rem;opacity:0.6;margin-bottom:4px;">{label}</div>'
        f'<div style="font-size:1.5rem;font-weight:800;">{value}</div>'
        f'{delta_html}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)
