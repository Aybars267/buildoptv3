# buildopt/utils.py
from __future__ import annotations
import streamlit as st


def fmt_try(amount: float) -> str:
    """Türk rakam formatı: 1.234.567 TL"""
    s = f"{amount:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} TL"


def fmt_pct(value: float, decimals: int = 1) -> str:
    return f"%{value:.{decimals}f}"


def load_css(path: str = "style.css") -> None:
    try:
        with open(path, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass  # CSS olmadan da çalışır


def validate_inputs(inp: dict) -> list[str]:
    """Kullanıcı girdilerini doğrular. Hata mesajlarının listesini döner."""
    errors = []
    if inp.get("concrete_volume", 0) <= 0:
        errors.append("Beton miktarı sıfırdan büyük olmalı.")
    if inp.get("rebar_weight", 0) <= 0:
        errors.append("Donatı miktarı sıfırdan büyük olmalı.")
    if inp.get("concrete_unit_price", 0) <= 0:
        errors.append("Beton birim fiyatı sıfırdan büyük olmalı.")
    if inp.get("rebar_unit_price", 0) <= 0:
        errors.append("Donatı birim fiyatı sıfırdan büyük olmalı.")
    if inp.get("sale_price", 0) <= 0:
        errors.append("Satış geliri sıfırdan büyük olmalı.")
    return errors
