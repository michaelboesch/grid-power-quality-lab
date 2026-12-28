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
    d = (r.i_w_line + p.d_coil_pct / 100 * i_l) / r.i_c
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
    d = (r.i_w_line + p.d_coil_pct / 100 * i_l) / r.i_c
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


def _polar_vector(fig, z0: complex, z1: complex, color: str, name: str, width: float = 2.5,
                  dash: str = "solid", legend: bool = False, group: str | None = None):
    """Phasor from z0 to z1 (kV) in a polar plot, with an arrowhead at z1."""
    r = [abs(z0), abs(z1)]
    th = [np.degrees(np.angle(z0)), np.degrees(np.angle(z1))]
    mag, ang = abs(z1 - z0), np.degrees(np.angle(z1 - z0))
    fig.add_trace(go.Scatterpolar(
        r=r, theta=th, mode="lines+markers", name=name, legendgroup=group or name, showlegend=legend,
        line=dict(color=color, width=width, dash=dash),
        marker=dict(symbol=["circle", "arrow"], size=[0, 13], angleref="previous", color=color),
        hovertemplate=f"{name}: {mag:.2f} kV ∠ {ang:.1f}°<extra></extra>"))


def phasors(r: PetersenResult, lang: str) -> go.Figure:
    """Polar phasor diagram, earth E at the origin, values in kV.

    Neutral N sits at U0, the conductors at the line end at U_iE. Grey: source voltages from N.
    """
    p = r.params
    k = 1e-3
    n = r.u0 * k
    bus = r.u_bus * k
    tips = r.u_earth * k
    fig = go.Figure()
    tri = np.append(tips, tips[0])
    fig.add_trace(go.Scatterpolar(r=np.abs(tri), theta=np.degrees(np.angle(tri)), mode="lines",
                                  line=dict(color=GRAY, width=1), hoverinfo="skip", showlegend=False))
    for i, (b, tip, col) in enumerate(zip(bus, tips, (C1, C2, C3)), start=1):
        _polar_vector(fig, n, b, GRAY, f"U{i} ({tr('pc_src', lang)})", 1.5, "dot", i == 1, "src")
        _polar_vector(fig, 0j, tip, col, f"U{i}E", 3, legend=True)
    if abs(n) > 1e-3:
        _polar_vector(fig, 0j, n, LIMIT, "U₀", 3, legend=True)
        fig.add_trace(go.Scatterpolar(r=[abs(n)], theta=[np.degrees(np.angle(n))], mode="text", text=["N"],
                                      textposition="top left", textfont=dict(color=LIMIT, size=13),
                                      hoverinfo="skip", showlegend=False))
    r_max = 1.1 * max(float(np.max(np.abs(tips))), float(np.max(np.abs(bus))), abs(n), 1e-3)
    fig.update_layout(polar=dict(
        radialaxis=dict(range=[0, r_max], ticksuffix=" kV", angle=-15, tickangle=-15, tickfont=dict(size=10)),
        angularaxis=dict(direction="counterclockwise", rotation=0, dtick=30, ticksuffix="°")))
    return _layout(fig, tr("pc_ch_ph", lang), 460, showlegend=True)
