"""Physics checks for the Petersen coil model.  Run:  pytest -q"""
import math

import numpy as np
import pytest

from core.petersen import PRESETS, PetersenParams, calculate, solve, u0_approx


def test_capacitance_from_earth_fault_current():
    p = PetersenParams(u_n_kv=20.0, i_c_a=100.0, dc_pct=(0, 0, 0))
    assert 3 * p.w * p.c_nom * p.u_le == pytest.approx(100.0)
    assert p.c_nom * 1e6 == pytest.approx(9.189, abs=1e-3)


def test_coil_inductance_from_setting():
    r = calculate(PetersenParams(u_n_kv=20.0, i_l_a=100.0))
    assert r.l_h == pytest.approx(20e3 / math.sqrt(3) / (2 * math.pi * 50 * 100))


def test_symmetric_network_has_no_displacement():
    for i_l in (0.0, 50.0, 100.0, 150.0):
        u0, _, _ = solve(PetersenParams(dc_pct=(0, 0, 0), i_l_a=i_l))
        assert abs(u0) < 1e-6


def test_isolated_network_displacement_equals_unbalance():
    p = PetersenParams(i_l_a=0.0, d_line_pct=0.0)
    r = calculate(p)
    assert abs(r.u0) / p.u_le == pytest.approx(r.k, rel=1e-9)


def test_resonance_peak_is_k_over_d():
    p = PetersenParams(dc_pct=(0, 0.5, -0.5), i_l_a=100.0)
    r = calculate(p, n_points=4001)
    assert r.i_l_res == pytest.approx(r.i_c, rel=0.01)
    assert abs(r.u0) / p.u_le == pytest.approx(r.k / r.d, rel=0.01)


def test_approximation_matches_exact_curve():
    p = PetersenParams()
    r = calculate(p)
    i_l = r.curve["i_l"][1:]
    v = (i_l - r.i_c) / r.i_c
    d = (p.d_line_pct / 100 * p.i_c_a + p.d_coil_pct / 100 * i_l) / r.i_c
    exact = r.curve["u0_healthy"][1:] / p.u_le
    assert np.max(np.abs(exact - u0_approx(r.k, d, v)) / exact) < 0.02


def test_halving_damping_doubles_peak():
    kw = dict(dc_pct=(0, 1, -1), i_l_a=100.0)
    a = calculate(PetersenParams(d_line_pct=3.0, d_coil_pct=2.0, **kw))
    b = calculate(PetersenParams(d_line_pct=1.5, d_coil_pct=1.0, **kw))
    assert abs(b.u0) / abs(a.u0) == pytest.approx(2.0, rel=0.01)


def test_bolted_fault_shifts_neutral_to_faulted_phase():
    for ph in (1, 2, 3):
        p = PetersenParams(fault_phase=ph, r_f_ohm=0.0)
        r = calculate(p)
        assert r.u0 == pytest.approx(-p.u_src[ph - 1])
        assert abs(r.u_earth[ph - 1]) == pytest.approx(0.0, abs=1e-6)
        healthy = [abs(r.u_earth[i]) for i in range(3) if i != ph - 1]
        assert healthy == pytest.approx([p.u_le * math.sqrt(3)] * 2)


def test_isolated_bolted_fault_current_is_ic():
    r = calculate(PetersenParams(dc_pct=(0, 0, 0), d_line_pct=0.0, i_l_a=0.0, fault_phase=1))
    assert abs(r.i_fault) == pytest.approx(100.0, rel=1e-9)


def test_residual_current_at_resonance_is_active_current():
    p = PetersenParams(dc_pct=(0, 0, 0), i_l_a=100.0, fault_phase=2)
    r = calculate(p)
    assert abs(r.i_fault) == pytest.approx(r.i_w, rel=1e-9)
    assert abs(r.i_fault) == pytest.approx(r.i_c * math.hypot(r.d, r.v), rel=1e-9)


def test_kirchhoff_at_earth():
    p = PetersenParams(fault_phase=3, r_f_ohm=500.0, i_l_a=110.0)
    r = calculate(p)
    assert r.i_fault == pytest.approx((p.u_src[2] + r.u0) / p.r_f_ohm)


def test_fault_resistance_lowers_displacement():
    u = [abs(calculate(PetersenParams(fault_phase=1, r_f_ohm=rf)).u0) for rf in (0, 100, 1000, 10000)]
    assert u == sorted(u, reverse=True)


@pytest.mark.parametrize("name", list(PRESETS))
def test_presets_run(name):
    r = calculate(PetersenParams(**PRESETS[name]))
    assert np.isfinite(abs(r.u0))


# ---------------------------------------------------------------- line impedance
ZL = dict(r_line_ohm=2.0, x_line_ohm=3.0)


@pytest.mark.parametrize("fault_phase, r_f", [(0, 0.0), (1, 0.0), (2, 500.0)])
def test_tiny_line_impedance_matches_closed_form(fault_phase, r_f):
    a = calculate(PetersenParams(fault_phase=fault_phase, r_f_ohm=r_f))
    b = calculate(PetersenParams(fault_phase=fault_phase, r_f_ohm=r_f, r_line_ohm=1e-6))
    assert b.u0 == pytest.approx(a.u0, rel=1e-4, abs=1e-3)
    assert abs(b.i_fault - a.i_fault) < 1e-3


@pytest.mark.parametrize("fault_phase, r_f", [(0, 0.0), (1, 0.0), (3, 200.0)])
def test_kirchhoff_with_line_impedance(fault_phase, r_f):
    p = PetersenParams(fault_phase=fault_phase, r_f_ohm=r_f, **ZL)
    r = calculate(p)
    from core.petersen import _admittances
    y_ph, y_coil = _admittances(p, p.i_l_a)
    # all currents into earth: capacitances/leakage at the line ends, fault, coil
    total = np.sum(y_ph * r.u_earth) + r.i_fault + y_coil * r.u0
    assert abs(total) < 1e-6
    # voltage drop over Z_L equals the line current
    i_line = (r.u_bus - r.u_earth) / p.z_line
    assert np.sum(i_line) + y_coil * r.u0 == pytest.approx(0, abs=1e-6)


def test_line_reactance_shifts_resonance_up():
    a = calculate(PetersenParams(), n_points=4001)
    b = calculate(PetersenParams(x_line_ohm=5.0), n_points=4001)
    assert b.i_l_res > a.i_l_res
    assert b.i_l_res == pytest.approx(b.i_c, rel=0.01)


def test_line_resistance_adds_damping_and_lowers_peak():
    a = calculate(PetersenParams(i_l_a=100.0))
    b = calculate(PetersenParams(i_l_a=100.0, r_line_ohm=3.0))
    assert b.d > a.d
    assert abs(b.u0) < abs(a.u0)


def test_approximation_holds_with_line_impedance():
    p = PetersenParams(**ZL)
    r = calculate(p)
    i_l = r.curve["i_l"][1:]
    v = (i_l - r.i_c) / r.i_c
    d = (r.i_w_line + p.d_coil_pct / 100 * i_l) / r.i_c
    exact = r.curve["u0_healthy"][1:] / p.u_le
    assert np.max(np.abs(exact - u0_approx(r.k, d, v)) / exact) < 0.02
