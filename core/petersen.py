"""Resonant earthing (Petersen coil / arc suppression coil) in an MV network.

Steady-state phasor model, 50 Hz, no UI dependencies.

    source (ideal, symmetric)    line impedance      earth capacitances C1..C3 + leakage G
    U1, U2, U3 from neutral N  ── Z_L = R_L + jX_L ──┬── C_i ∥ G ── earth E
                                                     └── optional earth fault R_F (one phase)
    N ── Petersen coil (L ∥ R_coil) ── E

The line impedance is lumped in front of the earth capacitances (all capacitance at
the line end, the fault there too).

All voltages are phasors in V, currents in A.  U0 is the neutral-point
displacement voltage U_NE.  At the busbar a conductor sits at U_i + U0 against earth.

Without line impedance, Kirchhoff at earth gives a closed form:

    Σ Y_i (U_i + U0) + Y_F (U_k + U0) + Y_coil · U0 = 0
    =>  U0 = −(Σ Y_i U_i + Y_F U_k) / (Σ Y_i + Y_F + Y_coil)

With line impedance the four node voltages (N and the three line ends) are solved
as a linear system (see _solve_nodes).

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
    r_line_ohm: float = 0.0                 # series resistance per phase
    x_line_ohm: float = 0.0                 # series reactance per phase

    @property
    def z_line(self) -> complex:
        return complex(self.r_line_ohm, self.x_line_ohm)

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
    u_earth: np.ndarray                     # line-to-earth voltages L1..L3 at the line end (at C)
    u_bus: np.ndarray                       # line-to-earth voltages at the busbar (U_i + U0)
    i_coil: complex                         # coil current N → E (incl. losses)
    i_fault: complex                        # current in the fault (0 if healthy)
    i_c: float                              # effective capacitive current (3 ω C̄ U_LE without Z_L)
    i_w: float                              # active current at U_LE (leakage + line + coil)
    i_w_line: float                         # active current of the network alone (leakage + line R)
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


def _solve_nodes(y_ph, y_coil, u, z_line, fault_phase, r_f):
    """Nodal solution with line impedance for an array of coil admittances.

    Unknowns x = [V_N, V_1, V_2, V_3] against earth (V_i at the line ends).
        N:      (Y_coil + 3 Y_Z) V_N − Y_Z Σ V_i       = −Y_Z Σ U_i
        line i: −Y_Z V_N + (Y_Z + Y_i + Y_F,i) V_i     =  Y_Z U_i
    A bolted fault replaces the row of the faulted line end by V_k = 0.
    """
    y_coil = np.atleast_1d(y_coil)
    n = y_coil.size
    y_z = 1 / z_line
    a = np.zeros((n, 4, 4), dtype=complex)
    b = np.zeros((n, 4), dtype=complex)
    a[:, 0, 0] = y_coil + 3 * y_z
    a[:, 0, 1:] = -y_z
    b[:, 0] = -y_z * np.sum(u)
    for i in range(3):
        a[:, i + 1, 0] = -y_z
        a[:, i + 1, i + 1] = y_z + y_ph[i]
        b[:, i + 1] = y_z * u[i]
    if fault_phase:
        k = fault_phase
        if r_f <= 0:
            a[:, k, :] = 0
            a[:, k, k] = 1
            b[:, k] = 0
        else:
            a[:, k, k] += 1 / r_f
    x = np.linalg.solve(a, b[..., None])[..., 0]
    v_n, v_end = x[:, 0], x[:, 1:]
    if fault_phase:
        k = fault_phase - 1
        i_line_k = y_z * (v_n + u[k] - v_end[:, k])
        i_f = i_line_k - y_ph[k] * v_end[:, k]
    else:
        i_f = np.zeros(n, dtype=complex)
    return v_n, v_end, i_f


def solve_full(p: PetersenParams, i_l=None, fault_phase: int | None = None, r_f_ohm: float | None = None):
    """Return (U0, V_end (n, 3), I_fault, I_coil) as arrays over the coil settings i_l."""
    i_l = p.i_l_a if i_l is None else i_l
    fault_phase = p.fault_phase if fault_phase is None else fault_phase
    r_f = p.r_f_ohm if r_f_ohm is None else r_f_ohm
    y_ph, y_coil = _admittances(p, i_l)
    y_coil = np.atleast_1d(y_coil)
    u = p.u_src
    if abs(p.z_line) > 0:
        u0, v_end, i_f = _solve_nodes(y_ph, y_coil, u, p.z_line, fault_phase, r_f)
    else:
        num = np.sum(y_ph * u)
        den = np.sum(y_ph) + y_coil
        if fault_phase:
            uk = u[fault_phase - 1]
            if r_f <= 0:                                    # bolted fault: E sits on the conductor
                u0 = -uk * np.ones_like(den)
            else:
                y_f = 1 / r_f
                u0 = -(num + y_f * uk) / (den + y_f)
            i_f = -(np.sum(y_ph[None, :] * (u[None, :] + u0[:, None]), axis=1) + y_coil * u0)
        else:
            u0 = -num / den
            i_f = np.zeros_like(u0)
        v_end = u[None, :] + u0[:, None]
    return u0, v_end, i_f, y_coil * u0


def solve(p: PetersenParams, i_l=None, fault_phase: int | None = None, r_f_ohm: float | None = None):
    """Return (U0, I_fault, I_coil) for one coil setting (scalars) or many (arrays)."""
    u0, _, i_f, i_coil = solve_full(p, i_l, fault_phase, r_f_ohm)
    if np.ndim(p.i_l_a if i_l is None else i_l) == 0:
        return complex(u0[0]), complex(i_f[0]), complex(i_coil[0])
    return u0, i_f, i_coil


def unbalance(p: PetersenParams) -> float:
    c = p.c_phase
    return abs(np.sum(c * PHASE_OP)) / np.sum(c)


def calculate(p: PetersenParams, n_points: int = 801) -> PetersenResult:
    u0_a, v_end, i_f_a, i_coil_a = solve_full(p)
    u0, i_f, i_coil = complex(u0_a[0]), complex(i_f_a[0]), complex(i_coil_a[0])
    # zero-sequence branch seen by the coil: Z_L/3 in series with the parallel earth admittances
    y_ph, _ = _admittances(p, 0.0)
    y_sum = complex(np.sum(y_ph))
    y_eff = 1 / (p.z_line / 3 + 1 / y_sum) if abs(p.z_line) > 0 else y_sum
    i_c = y_eff.imag * p.u_le                       # effective capacitive current
    i_w_line = y_eff.real * p.u_le                  # leakage + losses in the line resistance
    i_w = i_w_line + p.d_coil_pct / 100 * p.i_l_a
    x_l = p.u_le / p.i_l_a if p.i_l_a > 0 else math.inf

    i_max = max(2.0 * p.i_c_a, 1.2 * p.i_l_a, 1.0)
    i_l = np.linspace(0.0, i_max, n_points)
    u0_healthy, _, _ = solve(p, i_l, fault_phase=0)
    fp = p.fault_phase or 1
    _, i_res, _ = solve(p, i_l, fault_phase=fp)
    i_l_res = float(i_l[np.argmax(np.abs(u0_healthy))])

    return PetersenResult(
        params=p, u0=u0, u_earth=v_end[0], u_bus=p.u_src + u0, i_coil=i_coil,
        i_fault=i_f, i_c=i_c, i_w=i_w, i_w_line=i_w_line, k=unbalance(p),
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
                        d_coil_pct=1.5, i_l_a=255.0, fault_phase=0, r_f_ohm=0.0,
                        r_line_ohm=1.0, x_line_ohm=1.0),
    "ohl_rural": dict(u_n_kv=20.0, i_c_a=40.0, dc_pct=(0.0, 3.0, -2.0), d_line_pct=5.0,
                      d_coil_pct=2.0, i_l_a=44.0, fault_phase=0, r_f_ohm=0.0,
                      r_line_ohm=6.0, x_line_ohm=8.0),
    "mixed": dict(u_n_kv=20.0, i_c_a=100.0, dc_pct=(0.0, 1.5, -1.0), d_line_pct=3.0,
                  d_coil_pct=2.0, i_l_a=100.0, fault_phase=0, r_f_ohm=0.0,
                  r_line_ohm=2.0, x_line_ohm=3.0),
    "fault_high_ohmic": dict(u_n_kv=20.0, i_c_a=100.0, dc_pct=(0.0, 1.5, -1.0), d_line_pct=3.0,
                             d_coil_pct=2.0, i_l_a=105.0, fault_phase=1, r_f_ohm=2000.0,
                             r_line_ohm=2.0, x_line_ohm=3.0),
}
