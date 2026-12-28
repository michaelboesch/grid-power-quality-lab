"""Streamlit page: resonant earthing with a Petersen coil."""
from __future__ import annotations

import inspect
import math

import numpy as np
import streamlit as st

from core import petersen as PC
from i18n import tr
from ui import petersen_charts as charts
from ui.petersen_sld import model_svg

lang = st.session_state.lang
KEYS = ("u_n_kv", "i_c_a", "d_line_pct", "d_coil_pct", "i_l_a", "fault_phase", "r_f_ohm",
        "r_line_ohm", "x_line_ohm")
RF_OPTIONS = [0.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, 2000.0, 5000.0, 10000.0, 20000.0]


def t(key: str, **kw) -> str:
    return tr(key, st.session_state.lang, **kw)


# ---------------------------------------------------------------- state
def apply_preset():
    v = PC.PRESETS[st.session_state.pc_preset]
    for k in KEYS:
        st.session_state["pc_" + k] = v[k]
    for i, dc in enumerate(v["dc_pct"], start=1):
        st.session_state[f"pc_dc{i}"] = dc


def params_from_state() -> PC.PetersenParams:
    return PC.PetersenParams(**{k: st.session_state["pc_" + k] for k in KEYS},
                             dc_pct=tuple(st.session_state[f"pc_dc{i}"] for i in (1, 2, 3)))


def tune():
    """Set I_L to the effective capacitive current (includes the line reactance)."""
    st.session_state.pc_i_l_a = round(PC.calculate(params_from_state(), n_points=3).i_c * 2) / 2


if "pc_preset" not in st.session_state:
    st.session_state.pc_preset = "mixed"
    apply_preset()
for _k in ("pc_r_line_ohm", "pc_x_line_ohm"):        # sessions started before this setting existed
    st.session_state.setdefault(_k, PC.PRESETS[st.session_state.pc_preset][_k[3:]])

# ---------------------------------------------------------------- sidebar
sb = st.sidebar
sb.selectbox(t("pc_preset"), list(PC.PRESETS), key="pc_preset", on_change=apply_preset,
             format_func=lambda k: t("pc_pr_" + k))
sb.caption(t("pc_prd_" + st.session_state.pc_preset))

with sb.expander(t("pc_sec_net"), expanded=True):
    st.select_slider(t("pc_un"), options=[6.0, 10.0, 16.0, 20.0, 30.0, 45.0, 60.0, 110.0], key="pc_u_n_kv")
    st.slider(t("pc_ic"), 5.0, 600.0, step=5.0, key="pc_i_c_a", help=t("pc_ic_help"))
    for i in (1, 2, 3):
        st.slider(t("pc_dc", i=i), -5.0, 5.0, step=0.1, key=f"pc_dc{i}", help=t("pc_dc_help"))
    st.slider(t("pc_dline"), 0.5, 10.0, step=0.5, key="pc_d_line_pct", help=t("pc_dline_help"))

with sb.expander(t("pc_sec_line"), expanded=False):
    st.slider(t("pc_rl"), 0.0, 20.0, step=0.5, key="pc_r_line_ohm", help=t("pc_zl_help"))
    st.slider(t("pc_xl"), 0.0, 20.0, step=0.5, key="pc_x_line_ohm", help=t("pc_zl_help"))

with sb.expander(t("pc_sec_coil"), expanded=True):
    il_max = float(math.ceil(2 * st.session_state.pc_i_c_a / 10) * 10)
    st.session_state.pc_i_l_a = min(st.session_state.pc_i_l_a, il_max)
    st.slider(t("pc_il"), 0.0, il_max, step=0.5, key="pc_i_l_a", help=t("pc_il_help"))
    st.button(t("pc_tune"), on_click=tune)
    st.slider(t("pc_dcoil"), 0.5, 5.0, step=0.5, key="pc_d_coil_pct")

with sb.expander(t("pc_sec_fault"), expanded=True):
    st.radio(t("pc_fault_phase"), [0, 1, 2, 3], key="pc_fault_phase", horizontal=True,
             format_func=lambda x: t("pc_healthy") if x == 0 else f"L{x}")
    if st.session_state.pc_fault_phase:
        st.select_slider(t("pc_rf"), options=RF_OPTIONS, key="pc_r_f_ohm", help=t("pc_rf_help"),
                         format_func=lambda x: f"{x:g}")

# ---------------------------------------------------------------- calculation
p = params_from_state()
r = PC.calculate(p)
u0_pct = abs(r.u0) / p.u_le * 100
i_res_now = float(np.interp(p.i_l_a, r.curve["i_l"], r.curve["i_residual"]))

# ---------------------------------------------------------------- header + KPIs
st.title(t("pc_title"))
st.caption(t("pc_subtitle"))

k = st.columns(6)
_NO_ARROW = {"delta_arrow": "off"} if "delta_arrow" in inspect.signature(st.metric).parameters else {}
k[0].metric(t("pc_k_u0"), f"{abs(r.u0) / 1e3:.2f} kV", f"{u0_pct:.1f} % U_LE", delta_color="off", **_NO_ARROW)
k[1].metric(t("pc_k_v"), f"{r.v * 100:+.1f} %",
            t("pc_over") if r.v > 0 else t("pc_under") if r.v < 0 else "", delta_color="off", **_NO_ARROW)
k[2].metric(t("pc_k_d"), f"{r.d * 100:.1f} %", f"I_W = {r.i_w:.1f} A", delta_color="off", **_NO_ARROW)
k[3].metric(t("pc_k_k"), f"{r.k * 100:.2f} %", f"k·U_LE = {r.k * p.u_le:.0f} V", delta_color="off", **_NO_ARROW)
k[4].metric(t("pc_k_l"), f"{r.l_h:.3f} H" if p.i_l_a > 0 else "∞",
            f"X_L = {r.x_l:.0f} Ω" if p.i_l_a > 0 else "", delta_color="off", **_NO_ARROW)
if p.fault_phase:
    k[5].metric(t("pc_k_if"), f"{abs(r.i_fault):.1f} A", f"R_F = {p.r_f_ohm:g} Ω", delta_color="off", **_NO_ARROW)
else:
    k[5].metric(t("pc_k_ires"), f"{i_res_now:.1f} A", delta_color="off", **_NO_ARROW)

if p.fault_phase:
    others = [abs(r.u_earth[i]) / p.u_le for i in range(3) if i != p.fault_phase - 1]
    st.warning(t("pc_w_fault", ph=p.fault_phase, u2=others[0], u3=others[1]))

# ---------------------------------------------------------------- circuit diagram
st.subheader(t("pc_sld"))
_svg = model_svg(r, lang)
# st.html strips inline SVG in current Streamlit versions; markdown keeps it
st.markdown(f'<div style="overflow-x:auto">{_svg}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- charts
PLOT_CFG = {"displaylogo": False, "responsive": True}
_STRETCH = "width" in inspect.signature(st.plotly_chart).parameters


def chart(container, fig):
    if _STRETCH:
        container.plotly_chart(fig, width="stretch", config=PLOT_CFG)
    else:
        container.plotly_chart(fig, use_container_width=True, config=PLOT_CFG)


c1, c2 = st.columns(2)
chart(c1, charts.resonance_curve(r, lang))
chart(c2, charts.residual_curve(r, lang))

c3, c4 = st.columns([5, 6])
chart(c3, charts.phasors(r, lang))
with c4:
    tab_e, tab_f = st.tabs([t("pc_tab_expl"), t("pc_tab_form")])
    with tab_e:
        st.markdown(t("pc_expl"))
    with tab_f:
        st.latex(rf"U_{{LE}} = \frac{{U_n}}{{\sqrt3}} = {p.u_le / 1e3:.2f}\,\mathrm{{kV}}, \quad "
                 rf"I_C = 3\,\omega\,C\,U_{{LE}} = {r.i_c:.1f}\,\mathrm{{A}} \;\Rightarrow\; "
                 rf"C = {p.c_nom * 1e6:.3f}\,\mu\mathrm{{F}}")
        if abs(p.z_line) > 0:
            st.latex(rf"\underline Y_{{0}} = \Big(\frac{{\underline Z_L}}{{3}} + \frac{{1}}{{\textstyle\sum (G + j\omega C_i)}}\Big)^{{-1}}"
                     rf"\;\Rightarrow\; I_C' = U_{{LE}}\,\mathrm{{Im}}\,\underline Y_0 = {r.i_c:.1f}\,\mathrm{{A}}, \quad "
                     rf"I_W' = U_{{LE}}\,\mathrm{{Re}}\,\underline Y_0 = {r.i_w_line:.2f}\,\mathrm{{A}}")
        if p.i_l_a > 0:
            st.latex(rf"L = \frac{{U_{{LE}}}}{{\omega\,I_L}} = \frac{{{p.u_le:.0f}\,\mathrm{{V}}}}"
                     rf"{{{p.w:.1f}\,\mathrm{{s^{{-1}}}} \cdot {p.i_l_a:g}\,\mathrm{{A}}}} = {r.l_h:.3f}\,\mathrm{{H}}")
        st.latex(rf"k = \frac{{|C_1 + a^2 C_2 + a\,C_3|}}{{C_1 + C_2 + C_3}} = {r.k * 100:.3f}\,\%")
        st.latex(rf"v = \frac{{I_L - I_C}}{{I_C}} = {r.v * 100:+.1f}\,\%, \quad "
                 rf"d = \frac{{I_W}}{{I_C}} = {r.d * 100:.1f}\,\%")
        st.latex(rf"\frac{{|U_0|}}{{U_{{LE}}}} \approx \frac{{k}}{{\sqrt{{d^2 + v^2}}}} = "
                 rf"{PC.u0_approx(r.k, r.d, r.v) * 100:.2f}\,\% \quad "
                 rf"(\text{{{'exakt' if lang == 'de' else 'exact'}}}: {abs(PC.solve(p, fault_phase=0)[0]) / p.u_le * 100:.2f}\,\%)")
        st.latex(rf"I_{{Rest}} \approx I_C\sqrt{{d^2 + v^2}} = {r.i_c * math.hypot(r.d, r.v):.1f}\,\mathrm{{A}}")
        st.caption(t("pc_model"))

st.divider()
st.caption(t("footer"))
