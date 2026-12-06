"""Calculation core: radial LV network, per-phase equivalent, all values on LV side.

    E ──Z_Q──(Q: MV PCC)──Z_T──(B: busbar)──Z_L──(L: load node)
                                   │                 │
                                PFC bank      R ‖ L ‖ C ‖ non-linear load

* Fundamental: linear elements as constant impedance (rated at U_n = 400 V),
  non-linear load as constant power (fixed-point iteration).
* Harmonics: grid voltage is sinusoidal; the non-linear load is a harmonic
  current source.  Each order h is solved separately:  U_h = Z_h · I_h.
  Positive/negative-sequence orders use the full source impedance,
  triplen orders (zero sequence) only see transformer + line (Dyn transformer
  traps them in the delta winding; PFC bank (delta) and 3-wire loads are open).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math

import numpy as np

from . import data as D

SQ3 = math.sqrt(3.0)


# --------------------------------------------------------------------------
# Impedances
# --------------------------------------------------------------------------
def r_skin_line(h: float) -> float:
    """Resistance factor R_h / R_1 for lines and cables (CIGRE-type approximation)."""
    return 1.0 + 0.646 * h * h / (192.0 + 0.518 * h * h)


def r_skin_transformer(h: float) -> float:
    """Resistance factor R_h / R_1 for transformer windings / grid (≈ √h)."""
    return math.sqrt(h)


@dataclass
class Params:
    u_mv_kv: float
    sk_mva: float
    rx_grid: float
    tr_sr: float
    tr_uk: float
    tr_ur: float
    u0_v: float
    line_r: float          # Ω/km
    line_x: float          # Ω/km
    line_len_m: float
    line_iz: float
    line_x0_factor: float
    p_r_kw: float
    q_l_kvar: float
    q_c_kvar: float
    nl_type: str
    p_nl_kw: float
    nl_feed_in: bool
    pfc_kvar: float
    pfc_p_pct: float
    line_kind: str = "cable"
    line_type: str = ""
    line_manual: bool = False

    @classmethod
    def from_inputs(cls, v: dict) -> "Params":
        lt = D.LINES[v["line_type"]]
        r, x = (v["line_r"], v["line_x"]) if v.get("line_manual") else (lt.r_ohm_km, lt.x_ohm_km)
        return cls(
            u_mv_kv=v["u_mv_kv"], sk_mva=v["sk_mva"], rx_grid=v["rx_grid"],
            tr_sr=v["tr_sr"], tr_uk=v["tr_uk"], tr_ur=v["tr_ur"], u0_v=v["u0_v"],
            line_r=r, line_x=x, line_len_m=v["line_len_m"], line_iz=lt.iz_a,
            line_x0_factor=lt.x0_factor,
            p_r_kw=v["p_r_kw"], q_l_kvar=v["q_l_kvar"], q_c_kvar=v["q_c_kvar"],
            nl_type=v["nl_type"], p_nl_kw=v["p_nl_kw"], nl_feed_in=v["nl_feed_in"],
            pfc_kvar=v["pfc_kvar"], pfc_p_pct=v["pfc_p_pct"],
            line_kind=lt.kind, line_type=lt.key, line_manual=bool(v.get("line_manual")),
        )


@dataclass
class Impedances:
    """Fundamental-frequency impedances (Ω per phase, LV side)."""
    zq: complex
    zt: complex
    zl: complex
    zl0: complex           # zero-sequence line impedance (phase + 3·neutral)
    zt0: complex           # zero-sequence transformer impedance (Dyn: ≈ Z_T)

    @property
    def zs(self) -> complex:
        return self.zq + self.zt


def impedances(p: Params) -> Impedances:
    un = D.U_LV_NOM
    # Grid (IEC 60909): Z_Q = c·U_n² / S_k"
    zq_abs = D.C_MAX * un ** 2 / (p.sk_mva * 1e6)
    xq = zq_abs / math.sqrt(1 + p.rx_grid ** 2)
    zq = complex(p.rx_grid * xq, xq)
    # Transformer: Z_T = u_k·U² / S_r ; R_T = u_r·U² / S_r
    zt_abs = p.tr_uk / 100 * un ** 2 / (p.tr_sr * 1e3)
    rt = p.tr_ur / 100 * un ** 2 / (p.tr_sr * 1e3)
    zt = complex(rt, math.sqrt(max(zt_abs ** 2 - rt ** 2, 0.0)))
    # Line
    length_km = max(p.line_len_m, 0.1) / 1000
    zl = complex(p.line_r, p.line_x) * length_km
    zl0 = complex(D.R0_FACTOR * p.line_r, p.line_x0_factor * p.line_x) * length_km
    return Impedances(zq, zt, zl, zl0, zt)


# --------------------------------------------------------------------------
# Shunt admittances (per phase, star-equivalent) as function of harmonic order h
# --------------------------------------------------------------------------
def y_load_linear(p: Params, h: float) -> complex:
    un2 = D.U_LV_NOM ** 2
    y = 0j
    if p.p_r_kw > 0:
        y += p.p_r_kw * 1e3 / un2                         # G = P / U²
    if p.q_l_kvar > 0:
        y += 1 / (1j * h * un2 / (p.q_l_kvar * 1e3))      # X_L = U² / Q_L
    if p.q_c_kvar > 0:
        y += 1j * h * p.q_c_kvar * 1e3 / un2              # B_C = Q_C / U²
    return y


def pfc_reactances(p: Params) -> tuple[float, float]:
    """(X_C, X_L) at 50 Hz of the PFC branch, Q_C = effective 50 Hz output."""
    if p.pfc_kvar <= 0:
        return math.inf, 0.0
    pp = p.pfc_p_pct / 100
    xc = D.U_LV_NOM ** 2 / (p.pfc_kvar * 1e3 * (1 - pp))
    return xc, pp * xc


def y_pfc(p: Params, h: float) -> complex:
    xc, xl = pfc_reactances(p)
    if math.isinf(xc):
        return 0j
    z = 1j * (h * xl - xc / h)
    if abs(z) < 1e-9:
        z = 1e-9 + 0j
    return 1 / z


def zs_h(z: Impedances, h: float) -> complex:
    return complex(z.zq.real * r_skin_transformer(h) + z.zt.real * r_skin_transformer(h),
                   h * (z.zq.imag + z.zt.imag))


def zl_h(z: Impedances, h: float) -> complex:
    return complex(z.zl.real * r_skin_line(h), h * z.zl.imag)


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------
@dataclass
class Fundamental:
    e: complex           # source EMF (phase-to-neutral, LV)
    vq: complex          # MV PCC voltage referred to LV
    vb: complex          # busbar
    vl: complex          # load node
    i_s: complex         # transformer current
    i_line: complex      # line current
    i_pfc: complex
    i_nl: complex        # non-linear load fundamental current (consumed)
    i_lin: complex       # linear load current
    s_load: complex      # 3-phase complex power at load node (VA)
    s_nl: complex
    s_lin: complex
    s_pfc: complex
    s_mv: complex        # power taken from MV grid
    s_bus_out: complex   # power transformer secondary
    p_loss_t: float
    p_loss_l: float
    q_t: float
    q_l: float
    iterations: int


@dataclass
class Harmonics:
    orders: np.ndarray
    i_nl: np.ndarray     # complex, harmonic current of the non-linear load
    vq: np.ndarray       # complex node voltages (phase-to-neutral)
    vb: np.ndarray
    vl: np.ndarray
    i_s: np.ndarray
    i_line: np.ndarray
    i_pfc: np.ndarray
    i_load: np.ndarray   # total load current (linear + non-linear)
    zero_seq: np.ndarray  # bool per order


@dataclass
class Result:
    params: Params
    z: Impedances
    f: Fundamental
    h: Harmonics
    sk_b_mva: float
    sk_l_mva: float
    ik_b_ka: float
    ik_l_ka: float
    thd: dict = field(default_factory=dict)       # node -> THDu %
    hd: dict = field(default_factory=dict)        # node -> array of U_h/U_1 %
    thdi_load: float = 0.0
    thdi_trafo: float = 0.0
    i_neutral: float = 0.0
    i_rms_load: float = 0.0
    i_rms_line: float = 0.0
    i_rms_trafo: float = 0.0
    i_rms_pfc: float = 0.0
    lambda_load: float = 0.0
    h_res_approx: float = math.nan
    p_loss_harm: float = 0.0


def _solve_nodes(zs: complex, zl: complex, yb: complex, yl: complex,
                 i_inj_b: complex, i_inj_l: complex) -> tuple[complex, complex]:
    """2-node nodal analysis. Source impedance zs connects busbar to reference."""
    y = np.array([[1 / zs + yb + 1 / zl, -1 / zl],
                  [-1 / zl, 1 / zl + yl]], dtype=complex)
    v = np.linalg.solve(y, np.array([i_inj_b, i_inj_l], dtype=complex))
    return complex(v[0]), complex(v[1])


def nl_power(p: Params) -> complex:
    """Fundamental complex 3-phase power of the non-linear load (consumer sign)."""
    nt = D.NONLINEAR[p.nl_type]
    pw = p.p_nl_kw * 1e3 * (-1 if (p.nl_feed_in and p.nl_type == "inverter") else 1)
    phi = math.acos(min(max(nt.cos_phi1, -1), 1))
    q = abs(pw) * math.tan(phi) * (-1 if nt.leading else 1)
    return complex(pw, q)


def solve_fundamental(p: Params, z: Impedances) -> Fundamental:
    e = p.u0_v / SQ3 + 0j
    zs = z.zs
    yb = y_pfc(p, 1)
    yl = y_load_linear(p, 1)
    s_nl = nl_power(p)
    i_nl = 0j
    vb = vl = e
    it = 0
    for it in range(1, 101):
        vb, vl = _solve_nodes(zs, z.zl, yb, yl, e / zs, -i_nl)
        i_new = (s_nl / (3 * vl)).conjugate() if abs(vl) > 1e-6 else 0j
        if abs(i_new - i_nl) < 1e-9 * max(1.0, abs(i_new)):
            i_nl = i_new
            break
        i_nl = i_new
    vb, vl = _solve_nodes(zs, z.zl, yb, yl, e / zs, -i_nl)
    i_s = (e - vb) / zs
    i_line = (vb - vl) / z.zl
    i_pfc = vb * yb
    i_lin = vl * yl
    vq = e - i_s * z.zq
    s = lambda v, i: 3 * v * i.conjugate()  # noqa: E731
    return Fundamental(
        e=e, vq=vq, vb=vb, vl=vl, i_s=i_s, i_line=i_line, i_pfc=i_pfc, i_nl=i_nl,
        i_lin=i_lin, s_load=s(vl, i_line), s_nl=s(vl, i_nl), s_lin=s(vl, i_lin),
        s_pfc=s(vb, i_pfc), s_mv=s(vq, i_s), s_bus_out=s(vb, i_s),
        p_loss_t=3 * abs(i_s) ** 2 * z.zt.real, p_loss_l=3 * abs(i_line) ** 2 * z.zl.real,
        q_t=3 * abs(i_s) ** 2 * z.zt.imag, q_l=3 * abs(i_line) ** 2 * z.zl.imag,
        iterations=it,
    )


def solve_harmonics(p: Params, z: Impedances, f: Fundamental) -> Harmonics:
    nt = D.NONLINEAR[p.nl_type]
    orders = np.arange(2, D.H_MAX + 1)
    n = len(orders)
    arr = lambda: np.zeros(n, dtype=complex)  # noqa: E731
    i_nl, vq, vb, vl, i_s, i_line, i_pfc, i_load = (arr() for _ in range(8))
    zero = np.array([h % 3 == 0 for h in orders])
    i1 = abs(f.i_nl)
    # current phase reference: angle of the fundamental NL current
    ang1 = math.atan2(f.i_nl.imag, f.i_nl.real) if i1 > 0 else 0.0
    for k, h in enumerate(orders):
        ratio = nt.spectrum.get(int(h), 0.0)
        ih = i1 * ratio * nt.signs.get(int(h), 1) * np.exp(1j * h * ang1)
        i_nl[k] = ih
        if ih == 0:
            continue
        if zero[k]:
            if not nt.single_phase:
                continue
            # Zero sequence: trafo (delta closes loop) + line incl. neutral return
            zt0 = complex(z.zt0.real * r_skin_transformer(h), h * z.zt0.imag)
            zl0 = complex(z.zl0.real * r_skin_line(h), h * z.zl0.imag)
            vb[k] = -ih * zt0
            vl[k] = -ih * (zt0 + zl0)
            i_s[k] = 0  # does not reach the MV side
            i_line[k] = ih
            i_load[k] = ih
            continue
        zsh, zlh = zs_h(z, h), zl_h(z, h)
        ybh, ylh = y_pfc(p, h), y_load_linear(p, h)
        vbh, vlh = _solve_nodes(zsh, zlh, ybh, ylh, 0j, -ih)
        vb[k], vl[k] = vbh, vlh
        i_s[k] = -vbh / zsh
        i_line[k] = (vbh - vlh) / zlh
        i_pfc[k] = vbh * ybh
        i_load[k] = vlh * ylh + ih
        zqh = complex(z.zq.real * r_skin_transformer(h), h * z.zq.imag)
        vq[k] = -i_s[k] * zqh
    return Harmonics(orders, i_nl, vq, vb, vl, i_s, i_line, i_pfc, i_load, zero)


def _rms(i1: complex, ih: np.ndarray) -> float:
    return float(math.sqrt(abs(i1) ** 2 + float(np.sum(np.abs(ih) ** 2))))


def frequency_scan(p: Params, z: Impedances, node: str = "b",
                   h_values: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Driving-point impedance |Z(h)| seen from busbar ('b') or load node ('l')."""
    if h_values is None:
        h_values = np.linspace(1, D.H_MAX, 2000)
    out = np.zeros(len(h_values))
    for k, h in enumerate(h_values):
        zsh, zlh = zs_h(z, h), zl_h(z, h)
        ybh, ylh = y_pfc(p, h), y_load_linear(p, h)
        y = np.array([[1 / zsh + ybh + 1 / zlh, -1 / zlh], [-1 / zlh, 1 / zlh + ylh]])
        zbus = np.linalg.inv(y)
        out[k] = abs(zbus[0, 0] if node == "b" else zbus[1, 1])
    return h_values, out


def calculate(inputs: dict) -> Result:
    p = Params.from_inputs(inputs)
    z = impedances(p)
    f = solve_fundamental(p, z)
    h = solve_harmonics(p, z, f)
    un = D.U_LV_NOM
    zb, zl_tot = abs(z.zs), abs(z.zs + z.zl)
    res = Result(
        params=p, z=z, f=f, h=h,
        sk_b_mva=D.C_MAX * un ** 2 / zb / 1e6,
        sk_l_mva=D.C_MAX * un ** 2 / zl_tot / 1e6,
        ik_b_ka=D.C_MAX * un / (SQ3 * zb) / 1e3,
        ik_l_ka=D.C_MAX * un / (SQ3 * zl_tot) / 1e3,
    )
    for node, v1, vh in (("q", f.vq, h.vq), ("b", f.vb, h.vb), ("l", f.vl, h.vl)):
        hd = 100 * np.abs(vh) / abs(v1)
        res.hd[node] = hd
        res.thd[node] = float(math.sqrt(np.sum(hd ** 2)))
    i_load1 = abs(f.i_line)
    res.thdi_load = 100 * float(math.sqrt(np.sum(np.abs(h.i_load) ** 2))) / i_load1 if i_load1 > 1e-9 else 0.0
    res.thdi_trafo = 100 * float(math.sqrt(np.sum(np.abs(h.i_s) ** 2))) / abs(f.i_s) if abs(f.i_s) > 1e-9 else 0.0
    res.i_rms_load = _rms(f.i_line, h.i_load)
    res.i_rms_line = _rms(f.i_line, h.i_line)
    res.i_rms_trafo = _rms(f.i_s, h.i_s)
    res.i_rms_pfc = _rms(f.i_pfc, h.i_pfc)
    triplen = np.abs(h.i_line[h.zero_seq])
    res.i_neutral = 3 * float(math.sqrt(np.sum(triplen ** 2)))
    # True power factor λ = P / S  with S = 3·U_rms·I_rms
    u_rms = _rms(f.vl, h.vl)
    s_app = 3 * u_rms * res.i_rms_load
    res.lambda_load = abs(f.s_load.real) / s_app if s_app > 1e-9 else 1.0
    if p.pfc_kvar > 0:
        sk_b_c1 = un ** 2 / abs(z.zs)  # c = 1 for the resonance estimate
        res.h_res_approx = math.sqrt(sk_b_c1 / (p.pfc_kvar * 1e3))
        if p.pfc_p_pct > 0:
            # with detuning reactor the series resonance is at 1/√p
            res.h_res_approx = math.nan
    # Additional losses caused by harmonics (trafo + line)
    pl = 0.0
    for k, hh in enumerate(h.orders):
        # zero sequence: current circulates in the LV winding / delta; the neutral
        # carries 3·I, so line losses use R0 = R + 3·R_N = 4·R
        i_t = h.i_line[k] if h.zero_seq[k] else h.i_s[k]
        pl += 3 * abs(i_t) ** 2 * z.zt.real * r_skin_transformer(hh)
        rl = (D.R0_FACTOR if h.zero_seq[k] else 1.0) * z.zl.real * r_skin_line(hh)
        pl += 3 * abs(h.i_line[k]) ** 2 * rl
    res.p_loss_harm = pl
    return res


def series_resonance_order(p: Params) -> float:
    """Tuning order of a detuned PFC branch: h = 1/√p."""
    return 1 / math.sqrt(p.pfc_p_pct / 100) if p.pfc_p_pct > 0 else math.nan


def parallel_resonance_peak(p: Params, z: Impedances) -> tuple[float, float]:
    """(h, |Z|) of the highest impedance peak seen from the busbar."""
    hv, zv = frequency_scan(p, z, "b")
    k = int(np.argmax(zv))
    return float(hv[k]), float(zv[k])
