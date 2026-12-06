"""Single-line diagram as inline SVG with live values."""
from __future__ import annotations

import html
import math

from core import data as D
from i18n import tr

SQ3 = math.sqrt(3)
OK, WARN, BAD = "currentColor", "#d28e05", "#ec4647"
ACCENT = "#257de0"


def status_color(value: float, warn: float, bad: float) -> str:
    return BAD if value > bad else WARN if value > warn else OK


def _text(x, y, s, size=12, color=OK, anchor="middle", weight="normal") -> str:
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" stroke="none" '
            f'text-anchor="{anchor}" font-weight="{weight}">{html.escape(s)}</text>')


def _block(x, y, rows, anchor="middle", size=12) -> str:
    """Several text rows; a row is either str or (str, color) or (str, color, weight)."""
    out = []
    for k, row in enumerate(rows):
        if isinstance(row, str):
            row = (row, OK)
        s, color, *w = row
        out.append(_text(x, y + k * (size + 4), s, size, color, anchor, w[0] if w else "normal"))
    return "".join(out)


def single_line_svg(r, lang: str) -> str:
    p, f = r.params, r.f
    t = lambda k, **kw: tr(k, lang, **kw)  # noqa: E731
    y0 = 130                                                   # main axis
    u_q_kv = abs(f.vq) * SQ3 * p.u_mv_kv / p.u0_v
    u_b = abs(f.vb) * SQ3
    u_l = abs(f.vl) * SQ3
    dev_l = (u_l / D.U_LV_NOM - 1) * 100
    s_trafo = 3 * abs(f.vb) * r.i_rms_trafo / (p.tr_sr * 1e3) * 100
    load_line = r.i_rms_line / p.line_iz * 100
    cos_l = abs(f.s_load.real) / abs(f.s_load) if abs(f.s_load) > 0 else 1.0
    lag = f.s_load.imag >= 0
    q_sign = ("ind." if lag else "kap.") if lang == "de" else ("lag." if lag else "lead.")
    is_ohl = p.line_kind == "ohl"
    line_name = (t("ohl") if is_ohl else t("cable")) + (
        "" if p.line_manual else f" {D.LINES[p.line_type].label}")
    bold = "600"

    g = ['<g stroke="currentColor" stroke-width="2" fill="none">']
    # grid source
    g.append(f'<circle cx="50" cy="{y0}" r="24"/>')
    g.append(f'<path d="M36 {y0} q7 -12 14 0 t14 0"/>')
    g.append(f'<line x1="74" y1="{y0}" x2="150" y2="{y0}"/>')
    # PCC node
    g.append(f'<line x1="150" y1="{y0-24}" x2="150" y2="{y0+24}" stroke-width="5"/>')
    g.append(f'<line x1="150" y1="{y0}" x2="212" y2="{y0}"/>')
    # transformer
    g.append(f'<circle cx="234" cy="{y0}" r="22"/><circle cx="262" cy="{y0}" r="22"/>')
    g.append(f'<line x1="284" y1="{y0}" x2="350" y2="{y0}"/>')
    # busbar
    g.append(f'<line x1="350" y1="{y0-45}" x2="350" y2="{y0+75}" stroke-width="7"/>')
    # PFC branch
    if p.pfc_kvar > 0:
        yb = y0 + 62
        g.append(f'<line x1="350" y1="{yb}" x2="400" y2="{yb}"/>')
        yy = yb
        if p.pfc_p_pct > 0:
            g.append(f'<line x1="400" y1="{yy}" x2="400" y2="{yy+8}"/>')
            g.append(f'<path d="M400 {yy+8} q12 5 0 10 q12 5 0 10 q12 5 0 10"/>')
            yy += 38
        g.append(f'<line x1="400" y1="{yy}" x2="400" y2="{yy+14}"/>')
        g.append(f'<line x1="384" y1="{yy+14}" x2="416" y2="{yy+14}" stroke-width="3"/>')
        g.append(f'<line x1="384" y1="{yy+22}" x2="416" y2="{yy+22}" stroke-width="3"/>')
        pfc_label_y = yy + 46
    # line
    if is_ohl:
        g.append(f'<line x1="350" y1="{y0}" x2="660" y2="{y0}" stroke-dasharray="10 6"/>')
        for x in (440, 505, 570):
            g.append(f'<path d="M{x-9} {y0+18} L{x} {y0} L{x+9} {y0+18}" stroke-width="1.5"/>')
    else:
        g.append(f'<line x1="350" y1="{y0}" x2="660" y2="{y0}" stroke-width="4"/>')
    # load node + load
    g.append(f'<line x1="660" y1="{y0-30}" x2="660" y2="{y0+30}" stroke-width="5"/>')
    g.append(f'<line x1="660" y1="{y0}" x2="720" y2="{y0}"/>')
    g.append(f'<rect x="720" y="{y0-34}" width="60" height="68" rx="6"/>')
    if p.nl_feed_in and p.nl_type == "inverter" and p.p_nl_kw > 0:
        g.append(f'<path d="M700 {y0-14} L688 {y0-6} L700 {y0+2}" stroke="{ACCENT}" stroke-width="2.5"/>')
    g.append("</g>")

    txt = [
        _text(750, y0 - 6, "R L C", 12),
        _text(750, y0 + 20, "∿ NL", 13),
        # grid
        _block(50, 28, [(t("node_q"), OK, bold), f'Sₖ" = {p.sk_mva:g} MVA', f"R/X = {p.rx_grid:.2f}"]),
        _block(150, y0 + 46, [f"U = {u_q_kv:.2f} kV",
                              (f"THDu {r.thd['q']:.2f} %", status_color(r.thd["q"], 3, 8))]),
        # transformer
        _block(248, 28, [(f"{p.u_mv_kv:g}/0.4 kV Dyn5", OK, bold),
                         f"Sr {p.tr_sr:g} kVA · uk {p.tr_uk:g} %",
                         (f"{t('col_loading')} {s_trafo:.0f} %", status_color(s_trafo, 80, 100))]),
        _block(248, y0 + 46, [f"Pv = {f.p_loss_t / 1e3:.2f} kW"], size=11),
        # busbar
        _block(362, y0 - 92, [(t("node_b"), OK, bold), f"U = {u_b:.1f} V",
                              (f"THDu {r.thd['b']:.2f} %", status_color(r.thd["b"], 5, 8)),
                              f'Sₖ" = {r.sk_b_mva:.1f} MVA'], anchor="start", size=11),
        # line
        _block(560, y0 - 30, [(line_name, OK, bold), f"{p.line_len_m:g} m"], size=12),
        _block(540, y0 + 36, [(f"I = {r.i_rms_line:.0f} A ({load_line:.0f} % Iz)", status_color(load_line, 80, 100)),
                              f"ΔU = {u_b - u_l:.1f} V · Pv = {f.p_loss_l / 1e3:.2f} kW"], size=11),
        # load
        _block(975, y0 - 70, [(t("node_l"), OK, bold),
                              (f"U = {u_l:.1f} V ({dev_l:+.1f} %)", status_color(abs(dev_l), 7, 10)),
                              f"P = {f.s_load.real / 1e3:.1f} kW",
                              f"Q = {f.s_load.imag / 1e3:.1f} kvar",
                              f"cos φ = {cos_l:.3f} {q_sign}",
                              (f"THDu {r.thd['l']:.2f} %", status_color(r.thd["l"], 5, 8)),
                              f"THDi {r.thdi_load:.0f} %"]
               + ([(f"Iɴ = {r.i_neutral:.0f} A", status_color(r.i_neutral / max(r.i_rms_line, 1e-9) * 100, 80, 100))]
                  if r.i_neutral > 0.5 else []), anchor="end", size=12),
    ]
    if p.pfc_kvar > 0:
        txt.append(_block(426, pfc_label_y - 34, [
            f"Qc = {p.pfc_kvar:g} kvar",
            f"p = {p.pfc_p_pct:g} %" if p.pfc_p_pct > 0 else t("pfc_none")], anchor="start", size=11))
    return ('<svg viewBox="0 0 980 300" width="100%" xmlns="http://www.w3.org/2000/svg" '
            'style="font-family:system-ui,-apple-system,sans-serif;max-width:1100px;display:block">'
            + "".join(g) + "".join(txt) + "</svg>")
