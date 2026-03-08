# buildopt/projects.py  –  Proje kaydetme / yükleme (session_state tabanlı)
from __future__ import annotations
import json
from datetime import datetime
from typing import Any
import streamlit as st
from buildopt.config import PROJECTS_KEY


def _init():
    if PROJECTS_KEY not in st.session_state:
        st.session_state[PROJECTS_KEY] = []


def save_project(name: str, inputs: dict, base: dict, worst: dict) -> None:
    _init()
    project = {
        "id":        len(st.session_state[PROJECTS_KEY]),
        "name":      name or f"Proje {len(st.session_state[PROJECTS_KEY]) + 1}",
        "timestamp": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "inputs":    inputs,
        "base":      base,
        "worst":     worst,
    }
    st.session_state[PROJECTS_KEY].append(project)


def get_projects() -> list[dict]:
    _init()
    return st.session_state[PROJECTS_KEY]


def delete_project(idx: int) -> None:
    _init()
    projects = st.session_state[PROJECTS_KEY]
    if 0 <= idx < len(projects):
        projects.pop(idx)


def export_projects_json() -> str:
    return json.dumps(get_projects(), ensure_ascii=False, indent=2)
