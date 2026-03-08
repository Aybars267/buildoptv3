# buildopt/charts.py  –  v3 (tornado chart eklendi)
from __future__ import annotations
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def _clip(df: pd.DataFrame, col: str) -> pd.DataFrame:
    df[col] = df[col].clip(lower=0)
    return df


def donut_cost_chart(
    beton_tl: float,
    donati_tl: float,
    iscilik_tl: float,
    altyapi_tl: float = 0.0,
    genel_gider_tl: float = 0.0,
):
    labels = ["Beton", "Donatı", "İşçilik"]
    values = [beton_tl, donati_tl, iscilik_tl]
    if altyapi_tl > 0:
        labels.append("Altyapı")
        values.append(altyapi_tl)
    if genel_gider_tl > 0:
        labels.append("Genel Gider")
        values.append(genel_gider_tl)

    df = pd.DataFrame({"Kalem": labels, "Tutar (TL)": values})
    df = _clip(df, "Tutar (TL)")

    if df["Tutar (TL)"].sum() <= 0:
        fig = px.pie(pd.DataFrame({"Kalem": ["Veri yok"], "Tutar (TL)": [1]}),
                     names="Kalem", values="Tutar (TL)", hole=0.55)
        fig.update_layout(height=350, width=350, margin=dict(l=0,r=0,t=0,b=0))
        return fig

    fig = px.pie(df, names="Kalem", values="Tutar (TL)", hole=0.55)
    fig.update_traces(
        textposition="inside",
        texttemplate="%{label}<br>%{percent:.1%}",
        hovertemplate="%{label}<br>%{value:,.0f} TL<extra></extra>",
    )
    fig.update_layout(
        height=350, width=350, margin=dict(l=0,r=0,t=0,b=0),
        showlegend=True, legend_title_text="",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def stacked_base_vs_worst_chart(
    baz_beton: float, baz_donati: float, baz_iscilik: float,
    wc_beton: float,  wc_donati: float,  wc_iscilik: float,
    baz_altyapi: float = 0.0, wc_altyapi: float = 0.0,
    baz_genel: float = 0.0,   wc_genel: float = 0.0,
):
    rows = [
        {"Senaryo": "Baz",     "Kalem": "Beton",    "Tutar": baz_beton},
        {"Senaryo": "Baz",     "Kalem": "Donatı",   "Tutar": baz_donati},
        {"Senaryo": "Baz",     "Kalem": "İşçilik",  "Tutar": baz_iscilik},
        {"Senaryo": "En Kötü", "Kalem": "Beton",    "Tutar": wc_beton},
        {"Senaryo": "En Kötü", "Kalem": "Donatı",   "Tutar": wc_donati},
        {"Senaryo": "En Kötü", "Kalem": "İşçilik",  "Tutar": wc_iscilik},
    ]
    if baz_altyapi > 0 or wc_altyapi > 0:
        rows += [
            {"Senaryo": "Baz",     "Kalem": "Altyapı", "Tutar": baz_altyapi},
            {"Senaryo": "En Kötü", "Kalem": "Altyapı", "Tutar": wc_altyapi},
        ]
    if baz_genel > 0 or wc_genel > 0:
        rows += [
            {"Senaryo": "Baz",     "Kalem": "Genel Gider", "Tutar": baz_genel},
            {"Senaryo": "En Kötü", "Kalem": "Genel Gider", "Tutar": wc_genel},
        ]

    df = pd.DataFrame(rows)
    df["Tutar"] = df["Tutar"].clip(lower=0)
    fig = px.bar(df, x="Tutar", y="Senaryo", color="Kalem", orientation="h", text="Tutar")
    fig.update_traces(
        texttemplate="%{text:,.0f} TL", textposition="inside",
        hovertemplate="%{y} – %{legendgroup}<br>%{x:,.0f} TL<extra></extra>",
    )
    fig.update_layout(
        height=280, margin=dict(l=0,r=0,t=0,b=0),
        legend_title_text="", barmode="stack",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="", yaxis_title="",
        uniformtext_minsize=9, uniformtext_mode="hide",
    )
    return fig


def roi_gauge(roi: float):
    color = "#16a34a" if roi >= 20 else "#f59e0b" if roi >= 5 else "#ef4444"
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=roi,
        number={"suffix": "%", "font": {"size": 28}},
        title={"text": "ROI", "font": {"size": 16}},
        gauge={
            "axis": {"range": [-30, 60]},
            "bar": {"color": color},
            "steps": [
                {"range": [-30, 0],  "color": "#fee2e2"},
                {"range": [0, 10],   "color": "#fef3c7"},
                {"range": [10, 60],  "color": "#dcfce7"},
            ],
        },
    ))
    fig.update_layout(
        height=220, margin=dict(l=10,r=10,t=40,b=10),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def multi_scenario_bar(scenarios: list):
    if not scenarios:
        return None
    df = pd.DataFrame(scenarios)
    fig = px.bar(
        df, x="name", y=["cost", "profit"],
        barmode="group",
        labels={"name": "Senaryo", "value": "TL", "variable": "Kalem"},
        color_discrete_map={"cost": "#3b82f6", "profit": "#16a34a"},
    )
    fig.update_layout(
        height=320, margin=dict(l=0,r=0,t=30,b=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="", xaxis_title="", yaxis_title="TL",
    )
    return fig


def tornado_chart(sensitivity_results: list):
    """Düzeltme 8: Duyarlılık / Tornado chart."""
    if not sensitivity_results:
        return None

    labels     = [r.param_name  for r in sensitivity_results]
    low_deltas = [r.low_delta   for r in sensitivity_results]
    high_deltas= [r.high_delta  for r in sensitivity_results]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="−%10", y=labels, x=low_deltas,
        orientation="h", marker_color="#ef4444",
        hovertemplate="%{y}<br>%{x:,.0f} TL<extra>−%10</extra>",
    ))
    fig.add_trace(go.Bar(
        name="+%10", y=labels, x=high_deltas,
        orientation="h", marker_color="#16a34a",
        hovertemplate="%{y}<br>%{x:,.0f} TL<extra>+%10</extra>",
    ))
    fig.add_vline(x=0, line_width=1.5, line_color="black")
    fig.update_layout(
        barmode="overlay",
        height=360,
        margin=dict(l=0,r=0,t=40,b=0),
        title="Kâra Etkisi — Her parametrenin ±%10 değişimi",
        xaxis_title="Kâr Değişimi (TL)",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig
