"""Grid & Power Quality Lab – entry point.  Run with:  streamlit run app.py

Pages:
    views/lv_lab.py     Power & power quality in a low-voltage grid
    views/petersen.py   Resonant earthing with a Petersen coil (MV)
"""
from __future__ import annotations

import streamlit as st

from i18n import tr

st.set_page_config(page_title="Grid & Power Quality Lab", page_icon="⚡", layout="wide")

if "lang" not in st.session_state:
    st.session_state.lang = "de"

# Streamlit drops the state of widgets that are not rendered in a run, so the
# settings of one page would be lost while the other page is open.  Writing
# every key back once per run keeps them.
for _k in list(st.session_state.keys()):
    st.session_state[_k] = st.session_state[_k]

st.sidebar.radio(tr("language", st.session_state.lang), ["de", "en"], key="lang", horizontal=True,
                 format_func=lambda x: {"de": "Deutsch", "en": "English"}[x])
lang = st.session_state.lang

pg = st.navigation([
    st.Page("views/lv_lab.py", title=tr("nav_lv", lang), icon="⚡", default=True),
    st.Page("views/petersen.py", title=tr("nav_pc", lang), icon="🌀", url_path="petersen"),
])
pg.run()
