"""Equipment data, harmonic spectra, limits and preset scenarios.

All values are *typical* values for teaching purposes, not manufacturer data.
"""
from __future__ import annotations

from dataclasses import dataclass

F_NOM = 50.0          # Hz
U_LV_NOM = 400.0      # V, line-to-line, nominal LV voltage
C_MAX = 1.1           # IEC 60909 voltage factor c_max for LV/MV
H_MAX = 50            # highest harmonic order considered


# --------------------------------------------------------------------------
# Distribution transformers Dyn5, MV/0.4 kV (typical, loss class ~EN 50588 Ak)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class TransformerType:
    sr_kva: float     # rated power
    uk_pct: float     # short-circuit voltage
    pk_kw: float      # load (copper) losses at rated current

    @property
    def ur_pct(self) -> float:
        """Resistive part of uk: ur = Pk / Sr."""
        return 100.0 * self.pk_kw / self.sr_kva


TRANSFORMERS: dict[int, TransformerType] = {
    160: TransformerType(160, 4.0, 1.75),
    250: TransformerType(250, 4.0, 2.35),
    400: TransformerType(400, 4.0, 3.25),
    630: TransformerType(630, 4.0, 4.6),
    1000: TransformerType(1000, 6.0, 7.6),
    1600: TransformerType(1600, 6.0, 12.0),
}


# --------------------------------------------------------------------------
# LV lines. R' at 20 °C and X' at 50 Hz per phase conductor; Iz approximate.
# Neutral conductor assumed equal to phase conductor (4-core cable / 4-wire OHL).
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class LineType:
    key: str
    kind: str          # "cable" or "ohl"
    material: str      # "Cu" or "Al"
    section_mm2: float
    r_ohm_km: float
    x_ohm_km: float
    iz_a: float        # approx. current-carrying capacity
    x0_factor: float   # X0 / X1 (zero sequence, incl. neutral return)

    @property
    def label(self) -> str:
        return f"{self.material} {self.section_mm2:g} mm²"


def _cable(mat, s, r, x, iz):
    return LineType(f"cable_{mat}_{s}", "cable", mat, s, r, x, iz, 3.5)


def _ohl(mat, s, r, x, iz):
    return LineType(f"ohl_{mat}_{s}", "ohl", mat, s, r, x, iz, 3.0)


LINES: dict[str, LineType] = {lt.key: lt for lt in [
    _cable("Cu", 16, 1.150, 0.087, 102),
    _cable("Cu", 25, 0.727, 0.085, 133),
    _cable("Cu", 35, 0.524, 0.083, 160),
    _cable("Cu", 50, 0.387, 0.083, 187),
    _cable("Cu", 70, 0.268, 0.080, 230),
    _cable("Cu", 95, 0.193, 0.080, 275),
    _cable("Cu", 120, 0.153, 0.080, 313),
    _cable("Cu", 150, 0.124, 0.080, 354),
    _cable("Cu", 185, 0.0991, 0.080, 402),
    _cable("Cu", 240, 0.0754, 0.079, 469),
    _cable("Al", 50, 0.641, 0.083, 144),
    _cable("Al", 95, 0.320, 0.082, 215),
    _cable("Al", 150, 0.206, 0.080, 275),
    _cable("Al", 240, 0.125, 0.080, 364),
    _ohl("Al", 35, 0.830, 0.330, 170),
    _ohl("Al", 50, 0.590, 0.320, 210),
    _ohl("Al", 70, 0.420, 0.310, 260),
    _ohl("Al", 95, 0.310, 0.300, 320),
]}

# R0 / R1 for a line whose neutral has the same cross-section: R0 = R + 3 R_N
R0_FACTOR = 4.0


# --------------------------------------------------------------------------
# Non-linear loads: harmonic current spectra I_h / I_1 and phase pattern.
# sign = +1/-1 multiplies the harmonic phasor (defines the waveform shape).
# cos_phi1 > 0 lagging (inductive), < 0 leading (capacitive).
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class NonlinearType:
    key: str
    cos_phi1: float
    leading: bool
    spectrum: dict[int, float]
    signs: dict[int, int]
    single_phase: bool  # triplen harmonics flow in the neutral


NONLINEAR: dict[str, NonlinearType] = {
    # 6-pulse diode rectifier with DC choke (variable frequency drive)
    "vfd": NonlinearType(
        "vfd", 0.97, False,
        {5: .35, 7: .12, 11: .07, 13: .05, 17: .035, 19: .03, 23: .02, 25: .02,
         29: .015, 31: .013, 35: .01, 37: .01, 41: .008, 43: .007, 47: .006, 49: .006},
        {h: (-1 if h % 12 in (5, 11) else 1) for h in range(1, 50)},
        False,
    ),
    # Single-phase switch-mode power supplies / LED drivers without PFC,
    # distributed evenly on the three phases
    "smps": NonlinearType(
        "smps", 0.95, True,
        {3: .81, 5: .61, 7: .37, 9: .16, 11: .06, 13: .07, 15: .06, 17: .04, 19: .03},
        {h: 1 for h in range(1, 50)},
        True,
    ),
    # Inverter with active front end (EV charger / PV), low distortion
    "inverter": NonlinearType(
        "inverter", 1.0, False,
        {3: .01, 5: .015, 7: .012, 11: .008, 13: .007, 23: .004, 25: .004},
        {h: 1 for h in range(1, 50)},
        False,
    ),
}


# --------------------------------------------------------------------------
# EN 50160 / IEC 61000-2-2 voltage limits (LV, % of U1)
# --------------------------------------------------------------------------
THDU_LIMIT = 8.0
HARMONIC_LIMITS: dict[int, float] = {
    2: 2.0, 3: 5.0, 4: 1.0, 5: 6.0, 7: 5.0, 9: 1.5, 11: 3.5, 13: 3.0, 15: 0.5,
    17: 2.0, 19: 1.5, 21: 0.5, 23: 1.5, 25: 1.5,
    **{h: 0.5 for h in range(6, 25, 2)},
}
VOLTAGE_BAND_PCT = 10.0   # ±10 % Un (EN 50160)


# --------------------------------------------------------------------------
# Inputs + preset scenarios
# --------------------------------------------------------------------------
DEFAULTS: dict = dict(
    u_mv_kv=17.0, sk_mva=100.0, rx_grid=0.1,
    tr_sr=630, tr_uk=4.0, tr_ur=TRANSFORMERS[630].ur_pct, u0_v=400.0,
    line_kind="cable", line_type="cable_Cu_150", line_len_m=150,
    line_manual=False, line_r=0.124, line_x=0.080,
    p_r_kw=150.0, q_l_kvar=80.0, q_c_kvar=0.0,
    nl_type="vfd", p_nl_kw=100.0, nl_feed_in=False,
    pfc_kvar=0, pfc_p_pct=0.0,
)

SCENARIOS: dict[str, dict] = {
    "strong_urban": dict(),
    "weak_rural": dict(
        sk_mva=30.0, rx_grid=0.3, tr_sr=250, tr_uk=4.0, line_kind="ohl",
        line_type="ohl_Al_50", line_len_m=400, p_r_kw=30.0, q_l_kvar=15.0,
        nl_type="vfd", p_nl_kw=25.0,
    ),
    "long_ohl_q": dict(
        sk_mva=50.0, rx_grid=0.2, tr_sr=400, tr_uk=4.0, line_kind="ohl",
        line_type="ohl_Al_70", line_len_m=600, p_r_kw=40.0, q_l_kvar=45.0,
        p_nl_kw=0.0,
    ),
    "pfc_resonance": dict(
        sk_mva=100.0, tr_sr=630, tr_uk=4.0, line_type="cable_Cu_240",
        line_len_m=30, p_r_kw=60.0, q_l_kvar=150.0, nl_type="vfd",
        p_nl_kw=150.0, pfc_kvar=250, pfc_p_pct=0.0,
    ),
    "led_office": dict(
        sk_mva=80.0, tr_sr=400, tr_uk=4.0, line_type="cable_Cu_150",
        line_len_m=80, p_r_kw=50.0, q_l_kvar=20.0, nl_type="smps", p_nl_kw=100.0,
    ),
    "pv_feed_in": dict(
        sk_mva=40.0, rx_grid=0.2, tr_sr=250, tr_uk=4.0, line_type="cable_Al_95",
        line_len_m=400, p_r_kw=10.0, q_l_kvar=0.0, nl_type="inverter",
        p_nl_kw=80.0, nl_feed_in=True,
    ),
}


def scenario_values(name: str) -> dict:
    vals = dict(DEFAULTS)
    vals.update(SCENARIOS[name])
    vals["tr_ur"] = TRANSFORMERS[vals["tr_sr"]].ur_pct
    lt = LINES[vals["line_type"]]
    vals["line_r"], vals["line_x"] = lt.r_ohm_km, lt.x_ohm_km
    return vals
