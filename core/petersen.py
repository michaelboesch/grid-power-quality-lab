"""Resonant earthing (Petersen coil / arc suppression coil) in an MV network.

Steady-state phasor model, 50 Hz, no UI dependencies.

    source (ideal, symmetric)           earth capacitances C1..C3 + leakage G
    U1, U2, U3 from neutral N  ── L1/L2/L3 ──||── earth E
                                 N ── Petersen coil (L ∥ R_coil) ── E
                                 optional earth fault R_F from one phase to E

All voltages are phasors in V, currents in A.  U0 is the neutral-point
displacement voltage U_NE.  A line conductor sits at U_i + U0 against earth.

Kirchhoff at earth (all currents flowing into earth add up to zero):

    Σ Y_i (U_i + U0) + Y_F (U_k + U0) + Y_coil · U0 = 0

    =>  U0 = −(Σ Y_i U_i + Y_F U_k) / (Σ Y_i + Y_F + Y_coil)

Detuning v = (I_L − I_C) / I_C  (v > 0: over-compensated).
Damping   d = I_W / I_C          (I_W: active current of leakage + coil losses).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math

import numpy as np

A = complex(math.cos(2 * math.pi / 3), math.sin(2 * math.pi / 3))
PHASE_OP = np.array([1, A**2, A])          # L1, L2, L3


@dataclass
class PetersenParams:
    u_n_kv: float = 20.0                    # line-to-line voltage
    f_hz: float = 50.0
    i_c_a: float = 100.0                    # capacitive earth-fault current (symmetric, nominal)
    dc_pct: tuple[float, float, float] = (0.0, 1.5, -1.0)   # deviation of C1..C3 from mean
    d_line_pct: float = 3.0                 # leakage of the network, % of I_C
    d_coil_pct: float = 2.0                 # coil losses, % of the coil current I_L
    i_l_a: float = 100.0                    # coil setting (current at U_LE)
    fault_phase: int = 0                    # 0 = healthy, 1..3 = earth fault in L1..L3
    r_f_ohm: float = 0.0                    # fault resistance (0 = bolted)

    @property
    def u_le(self) -> float:
        return self.u_n_kv * 1e3 / math.sqrt(3)

    @property
    def w(self) -> float:
        return 2 * math.pi * self.f_hz

    @property
    def c_nom(self) -> float:
        """Nominal earth capacitance per phase [F] from I_C = 3 ω C U_LE."""
        return self.i_c_a / (3 * self.w * self.u_le)

    @property
    def c_phase(self) -> np.ndarray:
        return self.c_nom * (1 + np.asarray(self.dc_pct, dtype=float) / 100)

    @property
    def u_src(self) -> np.ndarray:
        """Source voltages U1..U3 from the neutral [V]."""
        return self.u_le * PHASE_OP


@dataclass
class PetersenResult:
    params: PetersenParams
    u0: complex                             # neutral displacement voltage U_NE
    u_earth: np.ndarray                     # line-to-earth voltages L1..L3
    i_coil: complex                         # coil current N → E (incl. losses)
    i_fault: complex                        # current in the fault (0 if healthy)
    i_c: float                              # actual capacitive current 3 ω C̄ U_LE
    i_w: float                              # active current at U_LE (leakage + coil)
    k: float                                # capacitive unbalance |Σ C_i a^..| / Σ C_i
    v: float                                # detuning
    d: float                                # damping
    l_h: float                              # coil inductance
    x_l: float                              # coil reactance
    i_l_res: float                          # coil setting for resonance (healthy max U0)
    curve: dict = field(default_factory=dict)


def _admittances(p: PetersenParams, i_l):
    """Phase admittances (3,), coil admittance (array like i_l)."""
    g_line = p.d_line_pct / 100 * p.i_c_a / (3 * p.u_le)
    y_phase = g_line + 1j * p.w * p.c_phase
    i_l = np.asarray(i_l, dtype=float)
    y_coil = i_l / p.u_le * (p.d_coil_pct / 100 - 1j)       # G + 1/(jωL)
    return y_phase, y_coil


def solve(p: PetersenParams, i_l=None, fault_phase: int | None = None, r_f_ohm: float | None = None):
    """Return (U0, I_fault, I_coil) for one or many coil settings i_l."""
    i_l = p.i_l_a if i_l is None else i_l
    fault_phase = p.fault_phase if fault_phase is None else fault_phase
    r_f = p.r_f_ohm if r_f_ohm is None else r_f_ohm
    y_ph, y_coil = _admittances(p, i_l)
    u = p.u_src
    num = np.sum(y_ph * u)
    den = np.sum(y_ph) + y_coil
    if fault_phase:
        uk = u[fault_phase - 1]
        if r_f <= 0:                                        # bolted fault: E sits on the conductor
            u0 = -uk * np.ones_like(den)
        else:
            y_f = 1 / r_f
            u0 = -(num + y_f * uk) / (den + y_f)
        i_f = -(np.sum(y_ph[:, None] * (u[:, None] + np.atleast_1d(u0)[None, :]), axis=0)
                + np.atleast_1d(y_coil * u0))
        if np.ndim(i_l) == 0:
            i_f = i_f[0]
    else:
        u0 = -num / den
        i_f = 0 * u0
    return u0, i_f, y_coil * u0


def unbalance(p: PetersenParams) -> float:
    c = p.c_phase
    return abs(np.sum(c * PHASE_OP)) / np.sum(c)


def calculate(p: PetersenParams, n_points: int = 801) -> PetersenResult:
    u0, i_f, i_coil = solve(p)
    i_c = 3 * p.w * float(np.mean(p.c_phase)) * p.u_le
    i_w = p.d_line_pct / 100 * p.i_c_a + p.d_coil_pct / 100 * p.i_l_a
    x_l = p.u_le / p.i_l_a if p.i_l_a > 0 else math.inf

    i_max = max(2.0 * p.i_c_a, 1.2 * p.i_l_a, 1.0)
    i_l = np.linspace(0.0, i_max, n_points)
    u0_healthy, _, _ = solve(p, i_l, fault_phase=0)
    fp = p.fault_phase or 1
    _, i_res, _ = solve(p, i_l, fault_phase=fp)
    i_l_res = float(i_l[np.argmax(np.abs(u0_healthy))])

    return PetersenResult(
        params=p, u0=complex(u0), u_earth=p.u_src + u0, i_coil=complex(i_coil),
        i_fault=complex(i_f), i_c=i_c, i_w=i_w, k=unbalance(p),
        v=(p.i_l_a - i_c) / i_c, d=i_w / i_c,
        l_h=x_l / p.w, x_l=x_l, i_l_res=i_l_res,
        curve=dict(i_l=i_l, u0_healthy=np.abs(u0_healthy), i_residual=np.abs(i_res), fault_phase=fp),
    )


def u0_approx(k: float, d: float, v) -> np.ndarray:
    """Textbook resonance curve |U0| / U_LE = k / √(d² + v²)."""
    return k / np.sqrt(d**2 + np.asarray(v) ** 2)


# Preset networks for the UI
PRESETS: dict[str, dict] = {
    "cable_urban": dict(u_n_kv=20.0, i_c_a=250.0, dc_pct=(0.0, 0.3, -0.2), d_line_pct=2.0,
                        d_coil_pct=1.5, i_l_a=255.0, fault_phase=0, r_f_ohm=0.0),
    "ohl_rural": dict(u_n_kv=20.0, i_c_a=40.0, dc_pct=(0.0, 3.0, -2.0), d_line_pct=5.0,
                      d_coil_pct=2.0, i_l_a=44.0, fault_phase=0, r_f_ohm=0.0),
    "mixed": dict(u_n_kv=20.0, i_c_a=100.0, dc_pct=(0.0, 1.5, -1.0), d_line_pct=3.0,
                  d_coil_pct=2.0, i_l_a=100.0, fault_phase=0, r_f_ohm=0.0),
    "fault_high_ohmic": dict(u_n_kv=20.0, i_c_a=100.0, dc_pct=(0.0, 1.5, -1.0), d_line_pct=3.0,
                             d_coil_pct=2.0, i_l_a=105.0, fault_phase=1, r_f_ohm=2000.0),
}
