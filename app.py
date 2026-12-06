"""Streamlit UI – run with:  streamlit run app.py"""
from __future__ import annotations

import inspect
import math

import pandas as pd
import streamlit as st

from core import calculate, parallel_resonance_peak, series_resonance_order
from core import data as D
from i18n import tr
from ui import charts
from ui.sld import single_line_svg

SQ3 = math.sqrt(3)
st.set_page_config(page_title="Grid & Power Quality Lab", page_icon="⚡", layout="wide")

# ---------------------------------------------------------------- state
if "initialised" not in st.session_state:
    st.session_state.update(D.scenario_values("strong_urban"))
    st.session_state.scenario = "strong_urban"
    st.session_state.lang = "de"
    st.session_state.initialised = True

# Widgets that are not rendered in a run lose their state – restore missing keys
for _k, _v in D.DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v
if "line_r" not in st.session_state or "line_x" not in st.session_state:
    _lt = D.LINES[st.session_state.line_type]
    st.session_state.line_r, st.session_state.line_x = _lt.r_ohm_km, _lt.x_ohm_km

lang = st.session_state.lang


def t(key: str, **kw) -> str:
    return tr(key, st.session_state.lang, **kw)


# ---------------------------------------------------------------- callbacks
def apply_scenario():
    st.session_state.update(D.scenario_values(st.session_state.scenario))


def on_trafo_change():
    tt = D.TRANSFORMERS[st.session_state.tr_sr]
    st.session_state.tr_uk = tt.uk_pct
    st.session_state.tr_ur = round(tt.ur_pct, 2)


def on_line_kind_change():
    first = next(k for k, lt in D.LINES.items() if lt.kind == st.session_state.line_kind)
    st.session_state.line_type = first
    on_line_type_change()


def on_line_type_change():
    lt = D.LINES[st.session_state.line_type]
    st.session_state.line_r, st.session_state.line_x = lt.r_ohm_km, lt.x_ohm_km


# ---------------------------------------------------------------- sidebar inputs
sb = st.sidebar
sb.radio(t("language"), ["de", "en"], key="lang", horizontal=True,
         format_func=lambda x: {"de": "Deutsch", "en": "English"}[x])
sb.selectbox(t("scenario"), list(D.SCENARIOS), key="scenario", on_change=apply_scenario,
             format_func=lambda k: t("sc_" + k))
sb.caption(t("scd_" + st.session_state.scenario))

with sb.expander(t("sec_grid"), expanded=True):
    st.number_input(t("u_mv"), min_value=1.0, max_value=60.0, step=0.5, key="u_mv_kv")
    st.select_slider(t("sk"), options=[5.0, 10.0, 15.0, 20.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0,
                                       150.0, 200.0, 250.0, 300.0, 400.0, 500.0, 750.0, 1000.0],
                     key="sk_mva")
    st.slider(t("rx"), 0.0, 1.0, step=0.05, key="rx_grid")

with sb.expander(t("sec_trafo"), expanded=True):
    st.selectbox(t("tr_sr"), list(D.TRANSFORMERS), key="tr_sr", on_change=on_trafo_change,
                 format_func=lambda k: f"{k} kVA")
    tt = D.TRANSFORMERS[st.session_state.tr_sr]
    st.caption(t("trafo_info", uk=tt.uk_pct, pk=tt.pk_kw))
    st.slider(t("tr_uk"), 3.0, 8.0, step=0.5, key="tr_uk")
    st.number_input(t("tr_ur"), min_value=0.0, max_value=3.0, step=0.05, format="%.2f", key="tr_ur")
    st.slider(t("u0"), 380.0, 440.0, step=1.0, key="u0_v", help=t("u0_help"))

with sb.expander(t("sec_line"), expanded=True):
    st.radio(t("line_kind"), ["cable", "ohl"], key="line_kind", horizontal=True,
             on_change=on_line_kind_change, format_func=t)
    opts = [k for k, lt in D.LINES.items() if lt.kind == st.session_state.line_kind]
    if st.session_state.line_type not in opts:
        st.session_state.line_type = opts[0]
    st.selectbox(t("line_type"), opts, key="line_type", on_change=on_line_type_change,
                 format_func=lambda k: D.LINES[k].label)
    st.slider(t("line_len"), 5, 2000, step=5, key="line_len_m")
    st.checkbox(t("line_manual"), key="line_manual")
    if st.session_state.line_manual:
        c1, c2 = st.columns(2)
        c1.number_input(t("line_r"), min_value=0.001, max_value=5.0, step=0.01, format="%.3f", key="line_r")
        c2.number_input(t("line_x"), min_value=0.0, max_value=1.0, step=0.01, format="%.3f", key="line_x")
    lt = D.LINES[st.session_state.line_type]
    r_, x_ = ((st.session_state.line_r, st.session_state.line_x) if st.session_state.line_manual
              else (lt.r_ohm_km, lt.x_ohm_km))
    st.caption(t("line_info", r=r_, x=x_, iz=lt.iz_a))

with sb.expander(t("sec_load"), expanded=True):
    st.caption(t("load_help"))
    st.slider(t("p_r"), 0.0, 600.0, step=5.0, key="p_r_kw")
    st.slider(t("q_l"), 0.0, 600.0, step=5.0, key="q_l_kvar")
    st.slider(t("q_c"), 0.0, 300.0, step=5.0, key="q_c_kvar")
    st.selectbox(t("nl_type"), list(D.NONLINEAR), key="nl_type", format_func=lambda k: t("nl_" + k))
    st.slider(t("p_nl"), 0.0, 600.0, step=5.0, key="p_nl_kw")
    if st.session_state.nl_type == "inverter":
        st.checkbox(t("feed_in"), key="nl_feed_in")

with sb.expander(t("sec_pfc"), expanded=True):
    st.select_slider(t("pfc_q"), options=list(range(0, 625, 25)), key="pfc_kvar")
    st.selectbox(t("pfc_p"), [0.0, 5.67, 7.0, 14.0], key="pfc_p_pct",
                 format_func=lambda p: t("pfc_none") if p == 0 else
                 f"p = {p:g} % (fᵣ = {D.F_NOM / math.sqrt(p / 100):.0f} Hz)")

# ---------------------------------------------------------------- calculation
inputs = {k: st.session_state[k] for k in D.DEFAULTS}
r = calculate(inputs)
p, f, h = r.params, r.f, r.h
u_l = abs(f.vl) * SQ3
u_b = abs(f.vb) * SQ3
dev_l = (u_l / D.U_LV_NOM - 1) * 100
cos_mv = abs(f.s_mv.real) / abs(f.s_mv) if abs(f.s_mv) > 0 else 1.0
node_name = {"q": t("node_q"), "b": t("node_b"), "l": t("node_l")}

# ---------------------------------------------------------------- header + KPIs
st.title(t("title"))
st.caption(t("subtitle"))

k = st.columns(6)
k[0].metric(t("k_u_load"), f"{u_l:.1f} V", f"{dev_l:+.1f} %", delta_color="off")
k[1].metric(t("k_du"), f"{p.u0_v - u_l:.1f} V", f"{(p.u0_v - u_l) / D.U_LV_NOM * 100:.1f} % Un",
            delta_color="off")
_lag = f.s_mv.imag >= 0
k[2].metric(t("k_cos_mv"), f"{cos_mv:.3f}",
            ("ind." if _lag else "kap.") if lang == "de" else ("lag." if _lag else "lead."), delta_color="off")
k[3].metric(t("k_thd_b"), f"{r.thd['b']:.2f} %")
k[4].metric(t("k_thd_l"), f"{r.thd['l']:.2f} %")
k[5].metric(t("k_sk_b"), f"{r.sk_b_mva:.1f} MVA", f"Sₖ/S = {r.sk_b_mva * 1e3 / max(abs(f.s_load) / 1e3, 1e-3):.0f}",
            delta_color="off")

# ---------------------------------------------------------------- warnings
warnings = []
if dev_l < -D.VOLTAGE_BAND_PCT:
    warnings.append(t("w_u_low"))
if dev_l > D.VOLTAGE_BAND_PCT:
    warnings.append(t("w_u_high"))
if r.i_rms_line > p.line_iz:
    warnings.append(t("w_line", i=r.i_rms_line, iz=p.line_iz))
trafo_pct = 3 * abs(f.vb) * r.i_rms_trafo / (p.tr_sr * 1e3) * 100
if trafo_pct > 100:
    warnings.append(t("w_trafo", pct=trafo_pct))
for node in ("b", "l"):
    if r.thd[node] > D.THDU_LIMIT:
        warnings.append(t("w_thd", node=node_name[node], v=r.thd[node]))
    over = [int(hh) for hh, v in zip(h.orders, r.hd[node]) if v > D.HARMONIC_LIMITS.get(int(hh), 99)]
    if over:
        warnings.append(t("w_hd", node=node_name[node], orders=", ".join(map(str, over))))
cap_ratio = r.i_rms_pfc / abs(f.i_pfc) if abs(f.i_pfc) > 1e-9 else 0.0
if p.pfc_kvar > 0 and cap_ratio > 1.3:
    warnings.append(t("w_cap", r=cap_ratio))
if p.pfc_kvar > 0 and p.pfc_p_pct == 0 and p.p_nl_kw > 0:
    h_peak, _ = parallel_resonance_peak(p, r.z)
    nt = D.NONLINEAR[p.nl_type]
    if any(abs(h_peak - hh) < 1.0 for hh in nt.spectrum if hh % 3 and nt.spectrum[hh] >= 0.03):
        warnings.append(t("w_resonance", h=h_peak, f=h_peak * D.F_NOM))
if warnings:
    st.warning("\n".join(f"- {w}" for w in warnings))
else:
    st.success(t("all_ok"))

# ---------------------------------------------------------------- single-line diagram
st.subheader(t("sld"))
svg = single_line_svg(r, st.session_state.lang)
if hasattr(st, "html"):
    st.html(f'<div style="overflow-x:auto">{svg}</div>')
else:  # older Streamlit
    st.markdown(svg, unsafe_allow_html=True)

# ---------------------------------------------------------------- tabs
tab_v, tab_p, tab_h, tab_c, tab_t = st.tabs(
    [t("tab_values"), t("tab_phasor"), t("tab_harm"), t("tab_pfc"), t("tab_theory")])

PLOT_CFG = {"displaylogo": False, "responsive": True}
_STRETCH_CHART = "width" in inspect.signature(st.plotly_chart).parameters
_STRETCH_TABLE = "width" in inspect.signature(st.dataframe).parameters


def chart(container, fig):
    if _STRETCH_CHART:
        container.plotly_chart(fig, width="stretch", config=PLOT_CFG)
    else:
        container.plotly_chart(fig, use_container_width=True, config=PLOT_CFG)


def table(df: pd.DataFrame):
    if _STRETCH_TABLE:
        st.dataframe(df, hide_index=True, width="stretch")
    else:
        st.dataframe(df, hide_index=True, use_container_width=True)


with tab_v:
    def node_row(key, v1, s, i_rms):
        u = abs(v1) * SQ3
        if key == "q":
            u_disp = f"{u * p.u_mv_kv / p.u0_v:.3f} kV"
            i_disp = i_rms * p.u0_v / (p.u_mv_kv * 1e3)
        else:
            u_disp, i_disp = f"{u:.1f} V", i_rms
        cos = abs(s.real) / abs(s) if abs(s) > 0 else 1.0
        return {t("col_node"): node_name[key], "U": u_disp,
                "U [% Un]": round((abs(v1) * SQ3 / D.U_LV_NOM - 1) * 100, 2),
                "I [A]": round(i_disp, 1), "P [kW]": round(s.real / 1e3, 2),
                "Q [kvar]": round(s.imag / 1e3, 2), "cos φ": round(cos, 3),
                "THDu [%]": round(r.thd[key], 2)}

    table(pd.DataFrame([
        node_row("q", f.vq, f.s_mv, r.i_rms_trafo),
        node_row("b", f.vb, f.s_bus_out, r.i_rms_trafo),
        node_row("l", f.vl, f.s_load, r.i_rms_line),
    ]))

    def mohm(zc):
        return f"{zc.real * 1e3:.2f} + j{zc.imag * 1e3:.2f}"

    elems = [
        {t("col_elem"): t("el_grid"), t("col_z"): mohm(r.z.zq), t("col_loading"): "–",
         t("col_ploss"): round(3 * abs(f.i_s) ** 2 * r.z.zq.real / 1e3, 3),
         t("col_qcons"): round(3 * abs(f.i_s) ** 2 * r.z.zq.imag / 1e3, 2)},
        {t("col_elem"): f"{t('el_trafo')} {p.tr_sr:g} kVA", t("col_z"): mohm(r.z.zt),
         t("col_loading"): f"{trafo_pct:.0f} %", t("col_ploss"): round(f.p_loss_t / 1e3, 3),
         t("col_qcons"): round(f.q_t / 1e3, 2)},
        {t("col_elem"): f"{t('el_line')} {p.line_len_m:g} m", t("col_z"): mohm(r.z.zl),
         t("col_loading"): f"{r.i_rms_line / p.line_iz * 100:.0f} %", t("col_ploss"): round(f.p_loss_l / 1e3, 3),
         t("col_qcons"): round(f.q_l / 1e3, 2)},
    ]
    if p.pfc_kvar > 0:
        elems.append({t("col_elem"): f"{t('el_pfc')} {p.pfc_kvar:g} kvar", t("col_z"): "–",
                      t("col_loading"): f"Iᵣₘₛ/I₁ = {cap_ratio:.2f}", t("col_ploss"): 0.0,
                      t("col_qcons"): round(f.s_pfc.imag / 1e3, 2)})
    table(pd.DataFrame(elems))

    st.markdown(f"**{t('loads_title')}**")
    table(pd.DataFrame([
        {"": "R + L + C", "P [kW]": round(f.s_lin.real / 1e3, 2), "Q [kvar]": round(f.s_lin.imag / 1e3, 2)},
        {"": t("nl_" + p.nl_type), "P [kW]": round(f.s_nl.real / 1e3, 2), "Q [kvar]": round(f.s_nl.imag / 1e3, 2)},
    ]))
    st.caption(f"{t('harm_losses')}: {r.p_loss_harm / 1e3:.3f} kW")

with tab_p:
    c1, c2 = st.columns(2)
    chart(c1, charts.phasor_overview(r, lang))
    chart(c2, charts.phasor_drop_chain(r, lang))
    st.caption(t("phasor_note"))
    c3, c4 = st.columns(2)
    chart(c3, charts.power_triangle(f.s_load.real / 1e3, f.s_load.imag / 1e3, t("tri_load")))
    chart(c4, charts.power_triangle(f.s_mv.real / 1e3, f.s_mv.imag / 1e3, t("tri_mv")))
    with st.expander("💡 " + t("tab_theory"), expanded=False):
        st.markdown(t("expl_phasor"))

with tab_h:
    node = st.radio(t("node_select"), ["l", "b", "q"], horizontal=True, format_func=lambda n: node_name[n],
                    key="harm_node")
    m = st.columns(4)
    cos1 = abs(f.s_load.real) / abs(f.s_load) if abs(f.s_load) > 0 else 1.0
    m[0].metric(t("m_thdi"), f"{r.thdi_load:.0f} %")
    m[1].metric(t("m_in"), f"{r.i_neutral:.0f} A")
    m[2].metric(t("m_cos"), f"{cos1:.3f}")
    m[3].metric(t("m_lambda"), f"{r.lambda_load:.3f}")
    fu, fi = charts.waveforms(r, node, lang)
    c1, c2 = st.columns(2)
    chart(c1, fu)
    chart(c2, fi)
    c3, c4 = st.columns(2)
    chart(c3, charts.voltage_spectrum(r, node, lang))
    chart(c4, charts.current_spectrum(r, lang))
    with st.expander("💡 " + t("tab_theory"), expanded=False):
        st.markdown(t("expl_harm"))

with tab_c:
    if p.pfc_kvar <= 0:
        st.info(t("no_pfc_info"))
    m = st.columns(4)
    h_peak, z_peak = parallel_resonance_peak(p, r.z)
    if p.pfc_kvar > 0 and p.pfc_p_pct == 0:
        m[0].metric(t("m_hres"), f"h ≈ {r.h_res_approx:.1f}", f"{r.h_res_approx * D.F_NOM:.0f} Hz",
                    delta_color="off")
        m[1].metric(t("m_hpeak"), f"h = {h_peak:.1f}", f"{h_peak * D.F_NOM:.0f} Hz", delta_color="off")
    if p.pfc_p_pct > 0 and p.pfc_kvar > 0:
        hs = series_resonance_order(p)
        m[0].metric(t("m_hseries"), f"h = {hs:.2f}", f"{hs * D.F_NOM:.0f} Hz", delta_color="off")
    if p.pfc_kvar > 0:
        m[2].metric(t("m_icap"), f"{cap_ratio:.2f}", "≤ 1.30" if cap_ratio <= 1.3 else "> 1.30",
                    delta_color="normal" if cap_ratio <= 1.3 else "inverse")
    m[3].metric(t("k_thd_b"), f"{r.thd['b']:.2f} %")
    chart(st, charts.impedance_scan(r, lang))
    with st.expander("💡 " + t("tab_theory"), expanded=True):
        st.markdown(t("expl_pfc"))
        if p.pfc_kvar > 0:
            sk_c1 = D.U_LV_NOM ** 2 / abs(r.z.zs) / 1e6
            st.latex(rf"h_r \approx \sqrt{{\frac{{S_k}}{{Q_C}}}} = \sqrt{{\frac{{{sk_c1 * 1e3:.0f}\,\mathrm{{kVA}}}}"
                     rf"{{{p.pfc_kvar:g}\,\mathrm{{kvar}}}}}} = {math.sqrt(sk_c1 * 1e3 / p.pfc_kvar):.2f}")

with tab_t:
    zq, zt, zl = r.z.zq * 1e3, r.z.zt * 1e3, r.z.zl * 1e3
    st.markdown(f"#### {t('th_imp')}")
    st.latex(rf"Z_Q = \frac{{c\,U_n^2}}{{S_k''}} = \frac{{1.1 \cdot (400\,\mathrm{{V}})^2}}{{{p.sk_mva:g}\,\mathrm{{MVA}}}}"
             rf"= {abs(zq):.3f}\,\mathrm{{m\Omega}} \quad (R/X = {p.rx_grid:.2f})")
    st.latex(rf"Z_T = \frac{{u_k\,U_n^2}}{{S_r}} = \frac{{{p.tr_uk:g}\% \cdot (400\,\mathrm{{V}})^2}}{{{p.tr_sr:g}\,\mathrm{{kVA}}}}"
             rf"= {abs(zt):.2f}\,\mathrm{{m\Omega}}, \quad R_T = \frac{{u_r\,U_n^2}}{{S_r}} = {zt.real:.2f}\,\mathrm{{m\Omega}}")
    st.latex(rf"Z_L = (R' + jX')\,\ell = ({p.line_r:.3f} + j{p.line_x:.3f})\,\tfrac{{\Omega}}{{\mathrm{{km}}}}"
             rf"\cdot {p.line_len_m / 1e3:.3f}\,\mathrm{{km}} = {zl.real:.2f} + j{zl.imag:.2f}\,\mathrm{{m\Omega}}")
    st.markdown(f"#### {t('th_sk')}")
    st.latex(rf"S_{{k,B}}'' = \frac{{c\,U_n^2}}{{|Z_Q + Z_T|}} = {r.sk_b_mva:.2f}\,\mathrm{{MVA}}, \quad "
             rf"I_k'' = \frac{{c\,U_n}}{{\sqrt3\,|Z|}} = {r.ik_b_ka:.2f}\,\mathrm{{kA}}")
    st.latex(rf"S_{{k,L}}'' = \frac{{c\,U_n^2}}{{|Z_Q + Z_T + Z_L|}} = {r.sk_l_mva:.2f}\,\mathrm{{MVA}}, \quad "
             rf"I_k'' = {r.ik_l_ka:.2f}\,\mathrm{{kA}}")
    st.markdown(f"#### {t('th_du')}")
    ztot = r.z.zs + r.z.zl
    du_approx = (ztot.real * f.s_load.real + ztot.imag * f.s_load.imag) / D.U_LV_NOM
    st.latex(rf"\Delta U \approx \frac{{R\,P + X\,Q}}{{U_n}} = \frac{{{ztot.real * 1e3:.2f}\,\mathrm{{m\Omega}}\cdot"
             rf"{f.s_load.real / 1e3:.1f}\,\mathrm{{kW}} + {ztot.imag * 1e3:.2f}\,\mathrm{{m\Omega}}\cdot"
             rf"{f.s_load.imag / 1e3:.1f}\,\mathrm{{kvar}}}}{{400\,\mathrm{{V}}}} = {du_approx:.1f}\,\mathrm{{V}}")
    st.caption(f"{t('approx')}: {du_approx:.1f} V · {t('exact')}: {p.u0_v - u_l:.1f} V "
               f"(R, X: {t('el_grid')} + {t('el_trafo')} + {t('el_line')})")
    st.markdown(f"#### {t('th_pq')}")
    st.latex(rf"\underline S = 3\,\underline U\,\underline I^* = P + jQ = {f.s_load.real / 1e3:.1f} "
             rf"{'+' if f.s_load.imag >= 0 else '-'} j{abs(f.s_load.imag) / 1e3:.1f}\,\mathrm{{kVA}}, \quad "
             rf"P_v = 3 I^2 R")
    st.latex(rf"\lambda = \frac{{P}}{{S}} = \cos\varphi_1 \cdot \frac{{I_1}}{{I_{{rms}}}} = {r.lambda_load:.3f}")
    st.markdown(f"#### {t('th_harm')}")
    st.latex(r"Z_h = R(h) + j\,h\,X_{50}, \qquad U_h = Z_h\,I_h, \qquad "
             r"THD_u = \frac{\sqrt{\sum_{h=2}^{50} U_h^2}}{U_1}")
    st.latex(rf"THD_{{u,B}} = {r.thd['b']:.2f}\,\%, \quad THD_{{u,L}} = {r.thd['l']:.2f}\,\%, \quad "
             rf"I_N = 3\sqrt{{\textstyle\sum_{{h=3,9,..}} I_h^2}} = {r.i_neutral:.0f}\,\mathrm{{A}}")
    with st.expander(t("th_model")):
        st.markdown(t("th_model_text"))

st.divider()
st.caption(t("footer"))
