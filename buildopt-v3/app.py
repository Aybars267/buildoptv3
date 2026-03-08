# app.py  –  BuildOpt MVP v3
from __future__ import annotations
from datetime import datetime
import streamlit as st

from buildopt.config import DEFAULT_DAILY_LABOR_TL, PROJECTS_KEY
from buildopt.utils import fmt_try, fmt_pct, load_css, validate_inputs
from buildopt.pdf_report import make_pdf_report
from buildopt.charts import (
    donut_cost_chart, stacked_base_vs_worst_chart,
    roi_gauge, multi_scenario_bar, tornado_chart,
)
from buildopt.ui import render_sidebar, bo_card, risk_box, metric_card
from buildopt.quantity_service import (
    estimate_quantities_from_area,
    estimate_quantities_detail_from_area,
)
from buildopt.calculator import compute_scenario
from buildopt.projects import save_project, get_projects, delete_project, export_projects_json
from buildopt.sensitivity import run_sensitivity

# ── Sayfa yapılandırması ──────────────────────────────────────────────────
st.set_page_config(page_title="BuildOpt v3", layout="wide", page_icon="🏗️")
load_css("style.css")

if PROJECTS_KEY not in st.session_state:
    st.session_state[PROJECTS_KEY] = []

# ── Sidebar ───────────────────────────────────────────────────────────────
inp = render_sidebar(estimate_quantities_from_area, estimate_quantities_detail_from_area)

st.title("🏗️ BuildOpt v3 – Fizibilite Analizi")
st.caption("İnşaat projeleriniz için maliyet, kâr, risk ve duyarlılık analizi.")

if not inp["calc_btn"]:
    st.info("👈 Soldan değerleri girip **Analizi Hesapla** butonuna bas.")
    projects = get_projects()
    if projects:
        st.divider()
        st.subheader("💾 Kayıtlı Projeler")
        for proj in projects:
            st.write(f"📁 **{proj['name']}** – {proj['timestamp']}")
    st.stop()

# ── Validation ────────────────────────────────────────────────────────────
errors = validate_inputs(inp)
if errors:
    for e in errors:
        st.error(f"⚠️ {e}")
    st.stop()

# ── Ortak parametreler ───────────────────────────────────────────────────
daily_labor = (
    DEFAULT_DAILY_LABOR_TL
    if inp["labor_mode"] == "Varsayılan"
    else float(inp["daily_labor_tl"] or DEFAULT_DAILY_LABOR_TL)
)
storeys = inp["floor_count"] or 8

# Hesap fonksiyonuna gönderilecek ortak kwargs
_common = dict(
    concrete_volume      = inp["concrete_volume"],
    rebar_weight         = inp["rebar_weight"],
    concrete_unit_price  = inp["concrete_unit_price"],
    rebar_unit_price     = inp["rebar_unit_price"],
    floor_count          = storeys,
    daily_labor          = daily_labor,
    region_factor        = inp["region_factor"],   # geriye dönük uyumluluk
    region               = inp["region"],           # Düzeltme 6
    sale_price           = inp["sale_price"],
    area_m2              = inp["area_m2"] or 0.0,
    include_infra        = inp["include_infra"],
    include_overhead     = inp["include_overhead"],
    include_vat          = inp["include_vat"],
    include_inflation    = inp["include_inflation"], # Düzeltme 4
    monthly_inflation    = inp["monthly_inflation"], # Düzeltme 4
    land_cost            = inp["land_cost"],         # Düzeltme 5
)

# ── Hesaplamalar ──────────────────────────────────────────────────────────
with st.spinner("Hesaplanıyor..."):
    base  = compute_scenario(**_common)
    worst = compute_scenario(**_common,
        mat_increase_pct = inp["mat_increase_pct"],
        delay_months     = inp["delay_months"],
        sale_drop_pct    = inp["sale_drop_pct"],
    )

# ── Özet Metrikler ────────────────────────────────────────────────────────
st.subheader("📊 Özet Metrikler")
c1, c2, c3, c4 = st.columns(4)
profit_color = "#16a34a" if base.profit >= 0 else "#dc2626"
roi_color    = "#16a34a" if base.roi >= 10 else "#f59e0b" if base.roi >= 0 else "#dc2626"

with c1:
    metric_card("Toplam Maliyet", fmt_try(base.total_cost), color="#1E3A5F")
with c2:
    metric_card("Tahmini Süre", f"{base.duration:.1f} ay",
                f"Ruhsat + inşaat + ince işler", color="#2563EB")
with c3:
    metric_card("Beklenen Kâr", fmt_try(base.profit), color=profit_color)
with c4:
    metric_card("ROI", fmt_pct(base.roi),
                f"En Kötü: {fmt_pct(worst.roi)}", color=roi_color)

st.markdown("<br>", unsafe_allow_html=True)

# Ekip büyüklüğü bilgisi
st.caption(f"👷 Hesaplanan ekip büyüklüğü: **{base.workers} işçi**")

# m² metrikleri
if inp.get("area_m2") and inp["area_m2"] > 0:
    e1, e2, e3 = st.columns(3)
    with e1:
        metric_card("m² Maliyet", fmt_try(base.cost_per_m2), color="#7C3AED")
    with e2:
        metric_card("m² Başabaş", fmt_try(base.total_cost / inp["area_m2"]), color="#DB2777")
    with e3:
        pm2 = base.profit / inp["area_m2"]
        metric_card("m² Kâr", fmt_try(pm2), color="#16a34a" if pm2 >= 0 else "#dc2626")
    st.markdown("<br>", unsafe_allow_html=True)

# Arsa dahil yatırım metrikleri
if inp["land_cost"] > 0:
    a1, a2 = st.columns(2)
    with a1:
        metric_card("Toplam Yatırım (Arsa+İnşaat)", fmt_try(base.total_investment), color="#0F766E")
    with a2:
        metric_card("ROI (Arsa Dahil)", fmt_pct(base.roi_on_investment), color="#0F766E")
    st.markdown("<br>", unsafe_allow_html=True)

# Uyarılar
if base.profit < 0:
    st.error("🚨 Baz senaryoda zarar var! Satış fiyatını veya maliyetleri gözden geçir.")
elif worst.profit < 0:
    st.warning("⚠️ En kötü senaryoda zarar riski mevcut.")

st.divider()

# ── Sekmeler ─────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Maliyet Analizi",
    "⚖️ Senaryo Karşılaştırması",
    "💾 Projeler",
    "📄 Rapor",
])

# ════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Maliyet Dağılımı")
    cA, cB = st.columns([1.1, 1])
    with cA:
        st.markdown(f"### Toplam: {fmt_try(base.total_cost)}")
        fig_donut = donut_cost_chart(
            base.concrete_cost, base.rebar_cost, base.labor_cost,
            base.infra_cost, base.overhead_cost,
        )
        st.plotly_chart(fig_donut, use_container_width=False)
    with cB:
        st.markdown("### Kalemler")
        st.metric("Beton",        fmt_try(base.concrete_cost))
        st.metric("Donatı",       fmt_try(base.rebar_cost))
        st.metric("İşçilik",      fmt_try(base.labor_cost))
        if base.infra_cost > 0:
            st.metric("Altyapı",      fmt_try(base.infra_cost))
        if base.overhead_cost > 0:
            st.metric("Genel Gider",  fmt_try(base.overhead_cost))
        if base.vat_cost > 0:
            st.metric("KDV",          fmt_try(base.vat_cost))
        if base.land_cost > 0:
            st.metric("Arsa",         fmt_try(base.land_cost))
        st.metric("**TOPLAM**",    fmt_try(base.total_cost))

    st.divider()
    r1, r2 = st.columns([1, 2])
    with r1:
        st.plotly_chart(roi_gauge(base.roi), use_container_width=True)
    with r2:
        st.markdown(f"""
        | Metrik | Baz | En Kötü |
        |---|---|---|
        | Toplam Maliyet | {fmt_try(base.total_cost)} | {fmt_try(worst.total_cost)} |
        | Kâr | {fmt_try(base.profit)} | {fmt_try(worst.profit)} |
        | ROI | {fmt_pct(base.roi)} | {fmt_pct(worst.roi)} |
        | Süre | {base.duration:.1f} ay | {worst.duration:.1f} ay |
        | Ekip | {base.workers} işçi | {worst.workers} işçi |
        """)

    # ── Düzeltme 8: Duyarlılık / Tornado analizi ─────────────────────
    st.divider()
    st.subheader("🌪️ Duyarlılık Analizi")
    st.caption("Her parametrenin ±%10 değişiminin kâra etkisi. En uzun bar = en riskli parametre.")

    sens_kwargs = dict(
        concrete_volume      = inp["concrete_volume"],
        rebar_weight         = inp["rebar_weight"],
        concrete_unit_price  = inp["concrete_unit_price"],
        rebar_unit_price     = inp["rebar_unit_price"],
        floor_count          = storeys,
        daily_labor          = daily_labor,
        region_factor        = inp["region_factor"],
        region               = inp["region"],
        sale_price           = inp["sale_price"],
        area_m2              = inp["area_m2"] or 0.0,
        include_infra        = inp["include_infra"],
        include_overhead     = inp["include_overhead"],
        include_vat          = inp["include_vat"],
        include_inflation    = inp["include_inflation"],
        monthly_inflation    = inp["monthly_inflation"],
        land_cost            = inp["land_cost"],
    )
    sens_results = run_sensitivity(sens_kwargs)
    fig_tornado  = tornado_chart(sens_results)
    if fig_tornado:
        st.plotly_chart(fig_tornado, use_container_width=True)

# ════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Baz vs En Kötü Senaryo")
    fig_stack = stacked_base_vs_worst_chart(
        base.concrete_cost,  base.rebar_cost,  base.labor_cost,
        worst.concrete_cost, worst.rebar_cost, worst.labor_cost,
        base.infra_cost,     worst.infra_cost,
        base.overhead_cost,  worst.overhead_cost,
    )
    st.plotly_chart(fig_stack, use_container_width=True)

    s1, s2 = st.columns(2)
    with s1:
        bo_card("✅ Baz Senaryo", [
            ("Satış",  fmt_try(base.sale_price)),
            ("Maliyet",fmt_try(base.total_cost)),
            ("Süre",   f"{base.duration:.1f} ay"),
            ("Ekip",   f"{base.workers} işçi"),
            ("Kâr",    fmt_try(base.profit)),
            ("ROI",    fmt_pct(base.roi)),
        ])
    with s2:
        bo_card("⚠️ En Kötü Senaryo", [
            ("Satış",  fmt_try(worst.sale_price)),
            ("Maliyet",fmt_try(worst.total_cost)),
            ("Süre",   f"{worst.duration:.1f} ay"),
            ("Ekip",   f"{worst.workers} işçi"),
            ("Kâr",    fmt_try(worst.profit)),
            ("ROI",    fmt_pct(worst.roi)),
        ])

    risk_box(
        cost_diff    = fmt_try(worst.total_cost - base.total_cost).replace(" TL",""),
        duration_diff= worst.duration - base.duration,
        profit_diff  = fmt_try(worst.profit - base.profit),
        is_bad       = (worst.profit < base.profit),
    )

    # Çoklu senaryo
    st.divider()
    st.subheader("🔀 Özel Senaryo Karşılaştırması")
    if "custom_scenarios" not in st.session_state:
        st.session_state["custom_scenarios"] = []

    with st.expander("➕ Yeni Senaryo Ekle", expanded=False):
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            sc_name = st.text_input("Senaryo adı", value=f"Senaryo {len(st.session_state['custom_scenarios'])+1}", key="sc_name")
            sc_sale = st.number_input("Satış geliri (TL)", value=inp["sale_price"], step=500_000.0, key="sc_sale")
        with sc2:
            sc_mat   = st.slider("Malzeme artışı (%)",  0, 30, 0, key="sc_mat")
            sc_delay = st.slider("Gecikme (ay)",         0, 12, 0, key="sc_delay")
        with sc3:
            sc_drop = st.slider("Satış düşüşü (%)", 0, 30, 0, key="sc_drop")
            sc_infl = st.checkbox("Enflasyon dahil", value=False, key="sc_infl")

        if st.button("Senaryoyu Ekle"):
            sc_result = compute_scenario(
                **{**_common,
                   "sale_price":       sc_sale,
                   "mat_increase_pct": sc_mat,
                   "delay_months":     sc_delay,
                   "sale_drop_pct":    sc_drop,
                   "include_inflation":sc_infl,
                }
            )
            st.session_state["custom_scenarios"].append({
                "name":   sc_name,
                "cost":   sc_result.total_cost,
                "profit": sc_result.profit,
                "roi":    sc_result.roi,
            })
            st.success(f"'{sc_name}' eklendi!")
            st.rerun()

    if st.session_state["custom_scenarios"]:
        all_sc = [
            {"name": "Baz",     "cost": base.total_cost,  "profit": base.profit,  "roi": base.roi},
            {"name": "En Kötü", "cost": worst.total_cost, "profit": worst.profit, "roi": worst.roi},
        ] + st.session_state["custom_scenarios"]

        fig_multi = multi_scenario_bar(all_sc)
        if fig_multi:
            st.plotly_chart(fig_multi, use_container_width=True)

        import pandas as pd
        df_sc = pd.DataFrame(all_sc)
        df_sc.columns = ["Senaryo", "Toplam Maliyet (TL)", "Kâr (TL)", "ROI (%)"]
        st.dataframe(df_sc.style.format({
            "Toplam Maliyet (TL)": "{:,.0f}",
            "Kâr (TL)": "{:,.0f}",
            "ROI (%)": "{:.1f}",
        }), use_container_width=True)

        if st.button("🗑️ Tüm senaryoları temizle"):
            st.session_state["custom_scenarios"] = []
            st.rerun()

# ════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("💾 Proje Kaydetme & Yönetimi")
    with st.form("save_form"):
        project_name = st.text_input("Proje adı", placeholder="Örn: Ankara Konut A")
        if st.form_submit_button("💾 Bu Analizi Kaydet"):
            save_project(
                project_name,
                inputs={
                    "Bölge": inp["region"],
                    "Kat":   str(storeys),
                    "Alan":  f"{inp['area_m2'] or 0:,.0f} m²",
                    "Arsa":  fmt_try(inp["land_cost"]) if inp["land_cost"] > 0 else "—",
                    "Enflasyon": "Dahil" if inp["include_inflation"] else "Hariç",
                },
                base={
                    "Maliyet": fmt_try(base.total_cost),
                    "Kâr":     fmt_try(base.profit),
                    "ROI":     fmt_pct(base.roi),
                    "Süre":    f"{base.duration:.1f} ay",
                    "Ekip":    f"{base.workers} işçi",
                },
                worst={
                    "Maliyet": fmt_try(worst.total_cost),
                    "Kâr":     fmt_try(worst.profit),
                    "ROI":     fmt_pct(worst.roi),
                },
            )
            st.success("✅ Kaydedildi!")

    st.divider()
    projects = get_projects()
    if not projects:
        st.info("Henüz kayıtlı proje yok.")
    else:
        st.markdown(f"**{len(projects)} kayıtlı proje**")
        for i, proj in enumerate(projects):
            with st.expander(f"📁 {proj['name']}  –  {proj['timestamp']}"):
                p1, p2 = st.columns(2)
                with p1:
                    st.markdown("**Baz**")
                    for k, v in proj["base"].items():
                        st.write(f"• {k}: **{v}**")
                with p2:
                    st.markdown("**En Kötü**")
                    for k, v in proj["worst"].items():
                        st.write(f"• {k}: **{v}**")
                if st.button("🗑️ Sil", key=f"del_{i}"):
                    delete_project(i)
                    st.rerun()

        st.download_button(
            "📥 JSON İndir",
            data=export_projects_json(),
            file_name="buildopt_projeler.json",
            mime="application/json",
        )

# ════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("📄 PDF Raporu")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    inputs_dict = {
        "Bölge":              f"{inp['region']} (işçilik / malzeme katsayılı)",
        "Kat sayısı":         str(storeys),
        "Beton (m³)":         f"{inp['concrete_volume']:,.1f}",
        "Donatı (ton)":       f"{inp['rebar_weight']:,.2f}",
        "Beton birim fiyatı": fmt_try(inp["concrete_unit_price"]) + " /m³",
        "Donatı birim fiyatı":fmt_try(inp["rebar_unit_price"]) + " /ton",
        "Satış geliri":        fmt_try(inp["sale_price"]),
        "Arsa bedeli":         fmt_try(inp["land_cost"]) if inp["land_cost"] > 0 else "Dahil değil",
        "Enflasyon":           f"{'Dahil (%' + str(round(inp['monthly_inflation']*100,1)) + '/ay)' if inp['include_inflation'] else 'Hariç'}",
        "Altyapı / Genel":     f"{'Dahil' if inp['include_infra'] else 'Hariç'} / {'Dahil' if inp['include_overhead'] else 'Hariç'}",
        "KDV":                 "Dahil" if inp["include_vat"] else "Hariç",
        "Ekip büyüklüğü":     f"{base.workers} işçi (hesaplanan)",
    }
    if inp["area_m2"]:
        inputs_dict["Alan (m²)"]    = f"{inp['area_m2']:,.0f}"
        inputs_dict["Bina tipi"]    = inp.get("building_type") or "—"
        inputs_dict["m² Maliyet"]   = fmt_try(base.cost_per_m2)

    base_dict = {
        "Toplam maliyet":   fmt_try(base.total_cost),
        "Toplam yatırım":   fmt_try(base.total_investment),
        "Tahmini süre":     f"{base.duration:.1f} ay",
        "Kâr":              fmt_try(base.profit),
        "ROI (inşaat)":     fmt_pct(base.roi),
        "ROI (yatırım)":    fmt_pct(base.roi_on_investment),
    }
    worst_dict = {
        "Toplam maliyet": fmt_try(worst.total_cost),
        "Tahmini süre":   f"{worst.duration:.1f} ay",
        "Kâr":            fmt_try(worst.profit),
        "ROI":            fmt_pct(worst.roi),
        "Varsayımlar":    f"malzeme +%{inp['mat_increase_pct']}, gecikme +{inp['delay_months']} ay, satış −%{inp['sale_drop_pct']}",
    }

    pdf_bytes = make_pdf_report({"timestamp": timestamp, "inputs": inputs_dict, "base": base_dict, "worst": worst_dict})
    st.download_button(
        "📄 PDF Raporu İndir",
        data=pdf_bytes,
        file_name=f"buildopt_v3_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
        mime="application/pdf",
        use_container_width=True,
    )
