"""Circuit diagram of the Petersen coil model as inline SVG with live values."""
from __future__ import annotations

from core.petersen import PetersenResult
from i18n import tr
from ui.sld import ACCENT, BAD, OK, _text

GRAY = "#8a8a8a"
ROWS = (60, 110, 160)            # y of L1, L2, L3
X_N = 60                         # star point
X_SRC = 115                      # sources
X_Z = (205, 265)                 # line impedance box
X_C = (430, 540, 650)            # earth capacitance branches L1..L3
X_F = 780                        # fault branch
X_END = 900
Y_SPLIT, Y_JOIN, Y_EARTH = 205, 265, 285
HOP = 6


def _vline_hops(x, y0, y1, color=OK, dash="") -> str:
    """Vertical line from y0 down to y1 with a small hop over every phase it crosses."""
    d = f"M{x} {y0}"
    for yc in ROWS:
        if y0 < yc < y1:
            d += f" V{yc - HOP} A{HOP} {HOP} 0 0 1 {x} {yc + HOP}"
    d += f" V{y1}"
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" stroke="{color}"{extra}/>'


def _earth(x, y, color=OK) -> str:
    return (f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 6}" stroke="{color}"/>'
            f'<line x1="{x - 12}" y1="{y + 6}" x2="{x + 12}" y2="{y + 6}" stroke="{color}"/>'
            f'<line x1="{x - 8}" y1="{y + 11}" x2="{x + 8}" y2="{y + 11}" stroke="{color}"/>'
            f'<line x1="{x - 4}" y1="{y + 16}" x2="{x + 4}" y2="{y + 16}" stroke="{color}"/>')


def _resistor_v(x, yc, h=30, w=12, color=OK) -> str:
    # filled so the wire does not show through (otherwise it reads as a fuse)
    return f'<rect x="{x - w / 2}" y="{yc - h / 2}" width="{w}" height="{h}" stroke="{color}" fill="white"/>'


def _capacitor_v(x, yc, color=OK) -> str:
    return (f'<line x1="{x}" y1="{Y_SPLIT}" x2="{x}" y2="{yc - 4}" stroke="{color}"/>'
            f'<line x1="{x - 13}" y1="{yc - 4}" x2="{x + 13}" y2="{yc - 4}" stroke="{color}" stroke-width="3"/>'
            f'<line x1="{x - 13}" y1="{yc + 4}" x2="{x + 13}" y2="{yc + 4}" stroke="{color}" stroke-width="3"/>'
            f'<line x1="{x}" y1="{yc + 4}" x2="{x}" y2="{Y_JOIN}" stroke="{color}"/>')


def model_svg(r: PetersenResult, lang: str) -> str:
    p = r.params
    t = lambda k, **kw: tr(k, lang, **kw)  # noqa: E731
    g = ['<g stroke="currentColor" stroke-width="2" fill="none">']
    txt = []

    # ---- source star and phases
    g.append(f'<line x1="{X_N}" y1="{ROWS[0]}" x2="{X_N}" y2="{Y_SPLIT - 15}"/>')
    for i, y in enumerate(ROWS, start=1):
        g.append(f'<line x1="{X_N}" y1="{y}" x2="{X_SRC - 16}" y2="{y}"/>')
        g.append(f'<circle cx="{X_SRC}" cy="{y}" r="16"/>')
        g.append(f'<path d="M{X_SRC - 9} {y} q4.5 -8 9 0 t9 0"/>')
        g.append(f'<line x1="{X_SRC + 16}" y1="{y}" x2="{X_Z[0]}" y2="{y}"/>')
        g.append(f'<rect x="{X_Z[0]}" y="{y - 8}" width="{X_Z[1] - X_Z[0]}" height="16" fill="white"/>')
        g.append(f'<line x1="{X_Z[1]}" y1="{y}" x2="{X_END}" y2="{y}"/>')
        u_end = abs(r.u_earth[i - 1])
        txt.append(_text(X_END + 6, y + 4, f"L{i}", 12, OK, "start", "600"))
        txt.append(_text(X_END - 4, y - 6, f"{u_end / 1e3:.2f} kV", 11, ACCENT, "end"))
    txt.append(_text(X_SRC, ROWS[0] - 26, f"U_LE = {p.u_le / 1e3:.2f} kV", 11, OK))
    txt.append(_text((X_Z[0] + X_Z[1]) / 2, ROWS[0] - 16,
                     f"Z_L = {p.r_line_ohm:g} + j{p.x_line_ohm:g} Ω", 11, ACCENT))
    g.append(f'<circle cx="{X_N}" cy="{Y_SPLIT - 15}" r="3.5" fill="currentColor"/>')
    txt.append(_text(X_N - 10, Y_SPLIT - 18, "N", 12, OK, "end", "600"))

    # ---- Petersen coil: L ∥ R_coil from N to earth
    xl, xr = X_N - 16, X_N + 16
    y_top, y_bot = Y_SPLIT - 15, Y_JOIN + 10
    g.append(f'<line x1="{xl}" y1="{y_top + 12}" x2="{xr}" y2="{y_top + 12}"/>')
    g.append(f'<line x1="{xl}" y1="{y_bot - 12}" x2="{xr}" y2="{y_bot - 12}"/>')
    g.append(f'<line x1="{X_N}" y1="{y_top}" x2="{X_N}" y2="{y_top + 12}"/>')
    for x in (xl, xr):
        g.append(f'<line x1="{x}" y1="{y_top + 12}" x2="{x}" y2="{y_bot - 12}"/>')
    yc = (y_top + y_bot) / 2
    g.append(f'<rect x="{xl - 7}" y="{yc - 18}" width="14" height="36" fill="currentColor"/>')
    g.append(f'<line x1="{xl - 14}" y1="{yc + 20}" x2="{xl + 12}" y2="{yc - 20}" stroke-width="1.5"/>')
    g.append(f'<path d="M{xl + 12} {yc - 20} l-7 2 m7 -2 l-1 7" stroke-width="1.5"/>')
    g.append(_resistor_v(xr, yc, 28, 10))
    g.append(f'<line x1="{X_N}" y1="{y_bot - 12}" x2="{X_N}" y2="{y_bot}"/>')
    g.append(_earth(X_N, y_bot))
    txt.append(_text(xr + 12, yc - 4, "L", 12, OK, "start", "600"))
    txt.append(_text(xr + 12, yc + 12, "R", 11, OK, "start"))
    txt.append(_text(X_N + 70, yc - 8, f"I_L = {p.i_l_a:g} A", 11, ACCENT, "start"))
    txt.append(_text(X_N + 70, yc + 8, f"L = {r.l_h:.3f} H" if p.i_l_a > 0 else "L = ∞", 11, ACCENT, "start"))
    txt.append(_text(X_N + 70, yc + 24, f"U₀ = {abs(r.u0) / 1e3:.2f} kV ({abs(r.u0) / p.u_le * 100:.1f} %)",
                     11, BAD, "start", "600"))

    # ---- earth capacitances with leakage G in parallel
    for i, (x, y) in enumerate(zip(X_C, ROWS), start=1):
        g.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="currentColor"/>')
        g.append(_vline_hops(x, y, Y_SPLIT))
        xg = x + 32
        g.append(f'<line x1="{x}" y1="{Y_SPLIT}" x2="{xg}" y2="{Y_SPLIT}"/>')
        g.append(f'<line x1="{x}" y1="{Y_JOIN}" x2="{xg}" y2="{Y_JOIN}"/>')
        g.append(_capacitor_v(x, (Y_SPLIT + Y_JOIN) / 2))
        g.append(f'<line x1="{xg}" y1="{Y_SPLIT}" x2="{xg}" y2="{Y_JOIN}"/>')
        g.append(_resistor_v(xg, (Y_SPLIT + Y_JOIN) / 2, 26, 10))
        g.append(f'<line x1="{x}" y1="{Y_JOIN}" x2="{x}" y2="{Y_EARTH}"/>')
        g.append(_earth(x, Y_EARTH))
        txt.append(_text(x - 18, (Y_SPLIT + Y_JOIN) / 2 - 2, f"C{i}", 12, OK, "end", "600"))
        txt.append(_text(x - 18, (Y_SPLIT + Y_JOIN) / 2 + 13, f"{p.c_phase[i - 1] * 1e6:.2f} µF", 10, ACCENT, "end"))
        txt.append(_text(xg + 9, (Y_SPLIT + Y_JOIN) / 2 + 4, "G", 11, OK, "start"))

    # ---- earth fault branch
    fp = p.fault_phase
    y_ph = ROWS[(fp or 1) - 1]
    col = BAD if fp else GRAY
    dash = "" if fp else "5 4"
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    g.append(_vline_hops(X_F, y_ph, Y_SPLIT, col, dash))
    if fp:
        g.append(f'<circle cx="{X_F}" cy="{y_ph}" r="3.5" fill="{BAD}" stroke="{BAD}"/>')
    # switch (closed when faulted)
    ys = Y_SPLIT
    if fp:
        g.append(f'<line x1="{X_F}" y1="{ys}" x2="{X_F}" y2="{ys + 22}" stroke="{col}"/>')
    else:
        g.append(f'<line x1="{X_F}" y1="{ys}" x2="{X_F + 12}" y2="{ys + 20}" stroke="{col}"/>')
    g.append(f'<line x1="{X_F}" y1="{ys + 22}" x2="{X_F}" y2="{ys + 30}" stroke="{col}"{dash_attr}/>')
    g.append(_resistor_v(X_F, ys + 45, 30, 12, col))
    g.append(f'<line x1="{X_F}" y1="{ys + 60}" x2="{X_F}" y2="{Y_EARTH}" stroke="{col}"/>')
    g.append(_earth(X_F, Y_EARTH, col))
    txt.append(_text(X_F + 14, ys + 49, "R_F", 11, col, "start", "600"))
    if fp:
        txt.append(_text(X_F + 14, ys + 65, f"{p.r_f_ohm:g} Ω", 10, BAD, "start"))
        txt.append(_text(X_F + 14, ys + 81, f"I_F = {abs(r.i_fault):.1f} A", 11, BAD, "start", "600"))
    else:
        txt.append(_text(X_F + 14, ys + 65, t("pc_sld_off"), 10, GRAY, "start"))

    g.append("</g>")
    w, h = X_END + 40, Y_EARTH + 26
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px;font-family:inherit" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{t("pc_sld")}">'
            + "".join(g) + "".join(txt) + "</svg>")
