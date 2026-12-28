"""Plotly figures (phasors, power triangles, waveforms, spectra, frequency scan)."""
from __future__ import annotations

import cmath
import math

import numpy as np
import plotly.graph_objects as go

from core import data as D
from core.model import frequency_scan
from i18n import tr

# Categorical palette (validated default order), status red for limits
C1, C2, C3, C4, C5 = "#257de0", "#f47230", "#00b894", "#6a4ce2", "#ee7fac"
GRAY = "#8a8a8a"
LIMIT = "#ec4647"
SQ3 = math.sqrt(3)


def _layout(fig: go.Figure, title: str, height: int = 360, **kw) -> go.Figure:
    opts = dict(
        title=dict(text=title, font=dict(size=15)), height=height,
        margin=dict(l=10, r=10, t=48, b=10), hovermode="closest",
        legend=dict(orientation="h", yanchor="top", y=-0.18, x=0),
    )
    opts.update(kw)
    fig.update_layout(**opts)
    return fig


def _arrow(fig, z0: complex, z1: complex, color: str, label: str, width: float = 2.5,
           label_shift: complex = 0j):
    fig.add_annotation(x=z1.real, y=z1.imag, ax=z0.real, ay=z0.imag,
                       xref="x", yref="y", axref="x", ayref="y",
                       showarrow=True, arrowhead=2, arrowsize=1.1, arrowwidth=width,
                       arrowcolor=color, text="")
    if label:
        zl = z1 + label_shift
        fig.add_annotation(x=zl.real, y=zl.imag, text=label, showarrow=False,
                           font=dict(color=color, size=13), xanchor="left", yanchor="bottom")
    # invisible hover point at the tip
    fig.add_trace(go.Scatter(x=[z1.real], y=[z1.imag], mode="markers",
                             marker=dict(size=14, color="rgba(0,0,0,0)"),
                             hovertemplate=f"{label}<br>|{abs(z1 - z0):.1f}| ∠ "
                                           f"{math.degrees(cmath.phase(z1 - z0)):.1f}°<extra></extra>",
                             showlegend=False))


def polar_vector(fig, z0: complex, z1: complex, color: str, name: str, width: float = 2.5,
                 dash: str = "solid", legend: bool = False, group: str | None = None,
                 hover: str | None = None):
    """Phasor from z0 to z1 in a polar plot, with an arrowhead at z1."""
    mag, ang = abs(z1 - z0), math.degrees(cmath.phase(z1 - z0))
    fig.add_trace(go.Scatterpolar(
        r=[abs(z0), abs(z1)], theta=[math.degrees(cmath.phase(z0)), math.degrees(cmath.phase(z1))],
        mode="lines+markers", name=name, legendgroup=group or name, showlegend=legend,
        line=dict(color=color, width=width, dash=dash),
        marker=dict(symbol=["circle", "arrow"], size=[0, 13], angleref="previous", color=color),
        hovertemplate=(hover or f"{name}: {mag:.2f} ∠ {ang:.1f}°") + "<extra></extra>"))


def polar_axes(fig: go.Figure, r_max: float, suffix: str, label_angle: float = -15) -> None:
    fig.update_layout(polar=dict(
        radialaxis=dict(range=[0, r_max], ticksuffix=suffix, angle=label_angle, tickangle=label_angle,
                        tickfont=dict(size=10)),
        angularaxis=dict(direction="counterclockwise", rotation=0, dtick=30, ticksuffix="°")))


def phasor_overview(r, lang: str) -> go.Figure:
    """Polar phasor diagram at the load, U_L at 0°. Currents are scaled onto the voltage axis."""
    f = r.f
    rot = cmath.exp(-1j * cmath.phase(f.vl))
    vl, vb, e = f.vl * rot, f.vb * rot, f.e * rot
    i_line, i_s = f.i_line * rot, f.i_s * rot
    i_max = max(abs(i_line), abs(i_s), 1e-9)
    k = 0.7 * abs(vl) / i_max
    deg = lambda z: math.degrees(cmath.phase(z))  # noqa: E731
    fig = go.Figure()
    polar_vector(fig, 0j, e, GRAY, "E", 2, legend=True, hover=f"E: {abs(e):.1f} V ∠ {deg(e):.1f}°")
    polar_vector(fig, 0j, vl, C1, "Uₗ", 3, legend=True, hover=f"Uₗ: {abs(vl):.1f} V ∠ 0°")
    polar_vector(fig, 0j, i_line * k, C2, f"Iₗ ({tr('scaled', lang)})", 3, legend=True,
                 hover=f"Iₗ: {abs(i_line):.1f} A ∠ {deg(i_line):.1f}°")
    if abs(i_s - i_line) > 0.01 * i_max:
        polar_vector(fig, 0j, i_s * k, C4, f"Iᴛ ({tr('scaled', lang)})", 2, legend=True,
                     hover=f"Iᴛ: {abs(i_s):.1f} A ∠ {deg(i_s):.1f}°")
    r_max = 1.1 * max(abs(e), abs(vl), abs(i_line * k), abs(i_s * k))
    polar_axes(fig, r_max, " V", label_angle=135)
    phi = math.degrees(cmath.phase(f.vl) - cmath.phase(f.i_line)) if abs(f.i_line) > 0 else 0
    return _layout(fig, f"{tr('phasor_title', lang)} · φ = {phi:.1f}°", 400, showlegend=True)


def phasor_drop_chain(r, lang: str) -> go.Figure:
    """Zoomed Kapp diagram: U_L + I_L·R_L + j·I_L·X_L = U_B; U_B + I_T·R_S + j·I_T·X_S = E."""
    f, z = r.f, r.z
    rot = cmath.exp(-1j * cmath.phase(f.vl))
    vl, il, it = f.vl * rot, f.i_line * rot, f.i_s * rot
    p0 = vl
    p1 = p0 + il * z.zl.real
    p2 = p1 + 1j * il * z.zl.imag            # = U_B
    p3 = p2 + it * z.zs.real
    p4 = p3 + 1j * it * z.zs.imag            # = E
    fig = go.Figure()
    pts = [p0, p1, p2, p3, p4]
    xs = [q.real for q in pts] + [0]
    ys = [q.imag for q in pts] + [0]
    # long phasors from origin (clipped by axis range)
    for target, color, name in ((p0, C1, "Uₗ"), (p2, C3, "Uʙ"), (p4, GRAY, "E")):
        fig.add_trace(go.Scatter(x=[0, target.real], y=[0, target.imag], mode="lines+markers",
                                 line=dict(color=color, width=2), marker=dict(size=[0, 8], color=color),
                                 name=name, hovertemplate=f"{name}: %{{x:.1f}} + j%{{y:.1f}} V<extra></extra>"))
    _arrow(fig, p0, p1, C2, "Iₗ·Rₗ", 2.5)
    _arrow(fig, p1, p2, C2, "j·Iₗ·Xₗ", 2.5)
    _arrow(fig, p2, p3, C4, "Iᴛ·R(Q+T)", 2.5)
    _arrow(fig, p3, p4, C4, "j·Iᴛ·X(Q+T)", 2.5)
    x0, x1 = min(xs[:-1]), max(xs[:-1])
    y0, y1 = min(ys[:-1]), max(ys[:-1])
    span = max(x1 - x0, y1 - y0, 2.0) * 0.65
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fig.update_xaxes(range=[cx - span, cx + span], title="Re [V]")
    fig.update_yaxes(range=[cy - span * 0.75, cy + span * 0.75], scaleanchor="x", scaleratio=1,
                     title="Im [V]")
    return _layout(fig, tr("phasor_zoom", lang), 360, showlegend=True)


def power_triangle(p_kw: float, q_kvar: float, title: str, extra: str = "") -> go.Figure:
    s = math.hypot(p_kw, q_kvar)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, p_kw], y=[0, 0], mode="lines", line=dict(color=C1, width=4),
                             name=f"P = {p_kw:.1f} kW", hovertemplate=f"P = {p_kw:.1f} kW<extra></extra>"))
    fig.add_trace(go.Scatter(x=[p_kw, p_kw], y=[0, q_kvar], mode="lines", line=dict(color=C2, width=4),
                             name=f"Q = {q_kvar:.1f} kvar", hovertemplate=f"Q = {q_kvar:.1f} kvar<extra></extra>"))
    fig.add_trace(go.Scatter(x=[0, p_kw], y=[0, q_kvar], mode="lines", line=dict(color=C4, width=3, dash="dot"),
                             name=f"S = {s:.1f} kVA", hovertemplate=f"S = {s:.1f} kVA<extra></extra>"))
    m = max(abs(p_kw), abs(q_kvar), 1.0) * 1.15
    fig.update_xaxes(range=[min(0, p_kw) - 0.1 * m, max(0, p_kw) + 0.1 * m], title="P [kW]")
    fig.update_yaxes(range=[min(0, q_kvar) - 0.15 * m, max(0, q_kvar) + 0.15 * m], title="Q [kvar]",
                     scaleanchor="x", scaleratio=1)
    cos = abs(p_kw) / s if s > 0 else 1.0
    return _layout(fig, f"{title} · cos φ = {cos:.3f}{extra}", 340)


def _waveform(v1: complex, vh: np.ndarray, orders: np.ndarray, ref_angle: float, t: np.ndarray):
    w = 2 * math.pi * D.F_NOM
    y = math.sqrt(2) * abs(v1) * np.cos(w * t + cmath.phase(v1) - ref_angle)
    for h, c in zip(orders, vh):
        if abs(c) > 0:
            y += math.sqrt(2) * abs(c) * np.cos(h * w * t + cmath.phase(c) - h * ref_angle)
    return y


def waveforms(r, node: str, lang: str) -> tuple[go.Figure, go.Figure]:
    f, h = r.f, r.h
    t = np.linspace(0, 2 / D.F_NOM, 1200)
    v1 = {"q": f.vq, "b": f.vb, "l": f.vl}[node]
    vh = {"q": h.vq, "b": h.vb, "l": h.vl}[node]
    ref = cmath.phase(v1)
    ms = t * 1e3
    u = _waveform(v1, vh, h.orders, ref, t)
    if node == "q":
        scale = r.params.u_mv_kv * 1e3 / r.params.u0_v / 1e3   # kV on MV side
        unit = "kV"
    else:
        scale, unit = 1.0, "V"
    fig_u = go.Figure()
    fig_u.add_trace(go.Scatter(x=ms, y=math.sqrt(2) * abs(v1) * np.cos(2 * math.pi * D.F_NOM * t) * scale,
                               mode="lines", line=dict(color=GRAY, width=1.5, dash="dash"),
                               name=tr("ideal_sine", lang), hoverinfo="skip"))
    fig_u.add_trace(go.Scatter(x=ms, y=u * scale, mode="lines", line=dict(color=C1, width=2),
                               name=f"u(t) · THDu {r.thd[node]:.2f} %",
                               hovertemplate=f"%{{x:.2f}} ms<br>%{{y:.1f}} {unit}<extra></extra>"))
    fig_u.update_xaxes(title="t [ms]")
    fig_u.update_yaxes(title=f"u [{unit}]")
    _layout(fig_u, f"{tr('wave_u', lang)} – {tr('node_' + node, lang)}", 320, hovermode="x unified")

    ref_l = cmath.phase(f.vl)
    i_load = _waveform(f.i_line, h.i_load, h.orders, ref_l, t)
    fig_i = go.Figure()
    fig_i.add_trace(go.Scatter(x=ms, y=i_load, mode="lines", line=dict(color=C2, width=2),
                               name=f"{tr('i_load_wave', lang)} · THDi {r.thdi_load:.0f} %",
                               hovertemplate="%{x:.2f} ms<br>%{y:.0f} A<extra></extra>"))
    if r.i_neutral > 0.5:
        zero = h.zero_seq
        i_n = _waveform(0j, 3 * h.i_load[zero], h.orders[zero], ref_l, t)
        fig_i.add_trace(go.Scatter(x=ms, y=i_n, mode="lines", line=dict(color=C4, width=2),
                                   name=f"{tr('i_n_wave', lang)} · {r.i_neutral:.0f} A",
                                   hovertemplate="%{x:.2f} ms<br>%{y:.0f} A<extra></extra>"))
    fig_i.update_xaxes(title="t [ms]")
    fig_i.update_yaxes(title="i [A]")
    _layout(fig_i, tr("wave_i", lang), 320, hovermode="x unified")
    return fig_u, fig_i


def voltage_spectrum(r, node: str, lang: str) -> go.Figure:
    h = r.h.orders
    hd = r.hd[node]
    mask = hd > 1e-3
    fig = go.Figure()
    fig.add_trace(go.Bar(x=h[mask], y=hd[mask], marker=dict(color=C1, cornerradius=4),
                         name="Uₕ/U₁ [%]", hovertemplate="h = %{x} (%{customdata} Hz)<br>%{y:.2f} %<extra></extra>",
                         customdata=h[mask] * int(D.F_NOM)))
    lim_h = [k for k in sorted(D.HARMONIC_LIMITS) if k <= 25]
    fig.add_trace(go.Scatter(x=lim_h, y=[D.HARMONIC_LIMITS[k] for k in lim_h], mode="markers",
                             marker=dict(symbol="line-ew", size=16, line=dict(width=2.5, color=LIMIT)),
                             name=tr("limit", lang), hovertemplate="h = %{x}: %{y} %<extra></extra>"))
    fig.update_xaxes(title="h", dtick=2 if mask.sum() and h[mask].max() <= 25 else 5, range=[1, 26 if h[mask].max(initial=0) <= 25 else 50])
    fig.update_yaxes(title="Uₕ / U₁ [%]", rangemode="tozero")
    return _layout(fig, f"{tr('spec_u', lang)} – {tr('node_' + node, lang)} · THDu {r.thd[node]:.2f} %", 320)


def current_spectrum(r, lang: str) -> go.Figure:
    h = r.h.orders
    ih = np.abs(r.h.i_load)
    mask = ih > 1e-3
    x = np.concatenate([[1], h[mask]])
    y = np.concatenate([[abs(r.f.i_line)], ih[mask]])
    fig = go.Figure(go.Bar(x=x, y=y, marker=dict(color=C2, cornerradius=4), name="Iₕ",
                           hovertemplate="h = %{x}<br>%{y:.1f} A<extra></extra>"))
    fig.update_xaxes(title="h", range=[0, (x.max() + 2) if len(x) else 26])
    fig.update_yaxes(title="Iₕ [A]")
    return _layout(fig, tr("spec_i", lang), 300, showlegend=False)


def impedance_scan(r, lang: str) -> go.Figure:
    import dataclasses
    p, z = r.params, r.z
    hv, zv = frequency_scan(p, z, "b")
    p0 = dataclasses.replace(p, pfc_kvar=0)
    _, z0 = frequency_scan(p0, z, "b")
    fx = hv * D.F_NOM
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=fx, y=z0 * 1e3, mode="lines", line=dict(color=GRAY, width=2, dash="dash"),
                             name=tr("without_pfc", lang),
                             hovertemplate="%{x:.0f} Hz<br>%{y:.1f} mΩ<extra></extra>"))
    if p.pfc_kvar > 0:
        fig.add_trace(go.Scatter(x=fx, y=zv * 1e3, mode="lines", line=dict(color=C1, width=2),
                                 name=tr("with_pfc", lang),
                                 hovertemplate="%{x:.0f} Hz<br>%{y:.1f} mΩ<extra></extra>"))
    nt = D.NONLINEAR[p.nl_type]
    harmonics = [h for h in sorted(nt.spectrum) if h <= 25 and nt.spectrum[h] >= 0.02 and
                 not (h % 3 == 0)]
    for h in harmonics:
        fig.add_vline(x=h * D.F_NOM, line=dict(color=C2, width=1, dash="dot"),
                      annotation_text=str(h), annotation_position="top")
    ymax = max(float(np.max(zv)), float(np.max(z0))) * 1e3
    fig.update_xaxes(title="f [Hz]", range=[50, 1300])
    fig.update_yaxes(title="|Z| [mΩ]", type="log", range=[math.log10(max(float(np.min(z0)) * 1e3 * 0.5, 1e-3)),
                                                          math.log10(ymax * 2)])
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=C2, dash="dot"),
                             name=tr("load_harmonics", lang)))
    return _layout(fig, tr("scan_title", lang), 380)
