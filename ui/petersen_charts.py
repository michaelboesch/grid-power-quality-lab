"""Plotly figures for the Petersen coil page."""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from core.petersen import PetersenResult, u0_approx
from i18n import tr
from ui.charts import C1, C2, C3, C4, GRAY, LIMIT, _arrow, _layout


def _setting_marker(fig, x, y, lang, unit):
    fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers", name=tr("pc_setting", lang),
                             marker=dict(size=12, color=C2, line=dict(color="white", width=1.5)),
                             hovertemplate=f"I_L = %{{x:.1f}} A<br>%{{y:.2f}} {unit}<extra></extra>"))


def resonance_curve(r: PetersenResult, lang: str) -> go.Figure:
    p, c = r.params, r.curve
    i_l = c["i_l"]
    y = c["u0_healthy"] / p.u_le * 100
    v = (i_l - r.i_c) / r.i_c
    d = (p.d_line_pct / 100 * p.i_c_a + p.d_coil_pct / 100 * i_l) / r.i_c
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=i_l, y=y, mode="lines", name=tr("pc_exact", lang), line=dict(color=C1, width=2.5),
                             hovertemplate="I_L = %{x:.1f} A<br>|U₀| = %{y:.2f} %<extra></extra>"))
    fig.add_trace(go.Scatter(x=i_l, y=u0_approx(r.k, d, v) * 100, mode="lines", name=tr("pc_approx", lang),
                             line=dict(color=C3, width=1.5, dash="dash"), hoverinfo="skip"))
    fig.add_vline(x=r.i_c, line=dict(color=GRAY, width=1, dash="dot"),
                  annotation_text="I_C", annotation_position="top")
    y_now = float(np.interp(p.i_l_a, i_l, y))
    _setting_marker(fig, p.i_l_a, y_now, lang, "%")
    fig.update_xaxes(title="I_L [A]")
    fig.update_yaxes(title="|U₀| [% U_LE]", rangemode="tozero")
    return _layout(fig, tr("pc_ch_res", lang), 380)


def residual_curve(r: PetersenResult, lang: str) -> go.Figure:
    p, c = r.params, r.curve
    i_l = c["i_l"]
    v = (i_l - r.i_c) / r.i_c
    d = (p.d_line_pct / 100 * p.i_c_a + p.d_coil_pct / 100 * i_l) / r.i_c
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=i_l, y=c["i_residual"], mode="lines", name=tr("pc_exact", lang),
                             line=dict(color=C4, width=2.5),
                             hovertemplate="I_L = %{x:.1f} A<br>|I_F| = %{y:.1f} A<extra></extra>"))
    fig.add_trace(go.Scatter(x=i_l, y=r.i_c * np.sqrt(d**2 + v**2), mode="lines",
                             name=tr("pc_ires_approx", lang),
                             line=dict(color=C3, width=1.5, dash="dash"), hoverinfo="skip"))
    fig.add_vline(x=r.i_c, line=dict(color=GRAY, width=1, dash="dot"),
                  annotation_text="I_C", annotation_position="top")
    y_now = float(np.interp(p.i_l_a, i_l, c["i_residual"]))
    _setting_marker(fig, p.i_l_a, y_now, lang, "A")
    fig.update_xaxes(title="I_L [A]")
    fig.update_yaxes(title="|I_F| [A]", rangemode="tozero")
    return _layout(fig, tr("pc_ch_ires", lang, ph=c["fault_phase"]), 380)


def phasors(r: PetersenResult, lang: str) -> go.Figure:
    """Earth E at the origin, neutral N at U0, conductors at N + U_i (values in p.u. of U_LE)."""
    p = r.params
    s = 1 / p.u_le
    n = r.u0 * s
    tips = r.u_earth * s
    fig = go.Figure()
    tri = np.append(tips, tips[0])
    fig.add_trace(go.Scatter(x=tri.real, y=tri.imag, mode="lines", line=dict(color=GRAY, width=1),
                             hoverinfo="skip", showlegend=False))
    colors = (C1, C2, C3)
    for i, (tip, col) in enumerate(zip(tips, colors), start=1):
        _arrow(fig, n, tip, GRAY, "", 1.5)                       # source voltage from N
        _arrow(fig, 0j, tip, col, f"L{i}", 3, 0.04 + 0.04j)      # line-to-earth voltage
    if abs(n) > 1e-4:
        _arrow(fig, 0j, n, LIMIT, "U₀", 3, 0.03 - 0.1j)
    fig.add_trace(go.Scatter(x=[0, n.real], y=[0, n.imag], mode="markers+text", text=["E", "N"],
                             textposition=["bottom left", "top left"],
                             marker=dict(size=7, color=["black", LIMIT]), hoverinfo="skip", showlegend=False))
    # legend stand-ins
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=GRAY, width=1.5),
                             name=tr("pc_src", lang)))
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=C1, width=3),
                             name=tr("pc_le", lang)))
    pts = np.concatenate([tips, [0j, n]])
    pad = 0.3
    x0, x1 = pts.real.min() - pad, pts.real.max() + pad
    y0, y1 = pts.imag.min() - pad, pts.imag.max() + pad
    fig.update_xaxes(range=[x0, x1], zeroline=True, title="Re [p.u. U_LE]")
    fig.update_yaxes(range=[y0, y1], zeroline=True, scaleanchor="x", scaleratio=1, title="Im [p.u. U_LE]")
    return _layout(fig, tr("pc_ch_ph", lang), 440, showlegend=True)
