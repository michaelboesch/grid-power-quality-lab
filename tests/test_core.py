"""Physics checks for the calculation core.  Run:  pytest -q"""
import math

import numpy as np
import pytest

from core import calculate, parallel_resonance_peak, series_resonance_order
from core.data import DEFAULTS, scenario_values, SCENARIOS, U_LV_NOM, C_MAX
from core.model import impedances, Params

SQ3 = math.sqrt(3)


def inputs(**kw):
    v = dict(DEFAULTS)
    v.update(kw)
    return v


def u_ll(v):
    return abs(v) * SQ3


def test_no_load_gives_source_voltage():
    r = calculate(inputs(p_r_kw=0, q_l_kvar=0, q_c_kvar=0, p_nl_kw=0, pfc_kvar=0))
    assert u_ll(r.f.vl) == pytest.approx(400.0, abs=1e-6)
    assert r.thd["l"] == pytest.approx(0.0, abs=1e-12)


def test_grid_impedance_from_short_circuit_power():
    p = Params.from_inputs(inputs(sk_mva=50, rx_grid=0.1))
    z = impedances(p)
    assert abs(z.zq) == pytest.approx(C_MAX * U_LV_NOM ** 2 / 50e6)
    assert z.zq.real / z.zq.imag == pytest.approx(0.1)


def test_busbar_short_circuit_power_is_limited_by_transformer():
    r = calculate(inputs(sk_mva=1e6))            # practically infinite grid
    sk_t = C_MAX * 0.630 / 0.04                  # c·Sr/uk in MVA
    assert r.sk_b_mva == pytest.approx(sk_t, rel=1e-3)


def test_energy_balance():
    r = calculate(scenario_values("weak_rural"))
    f = r.f
    # MV side = busbar side + transformer losses
    assert f.s_mv.real == pytest.approx(f.s_bus_out.real + f.p_loss_t, rel=1e-9)
    assert f.s_mv.imag == pytest.approx(f.s_bus_out.imag + f.q_t, rel=1e-9)
    # busbar = load + line losses + PFC
    assert f.s_bus_out.real == pytest.approx(f.s_load.real + f.p_loss_l + f.s_pfc.real, rel=1e-9)
    assert f.s_bus_out.imag == pytest.approx(f.s_load.imag + f.q_l + f.s_pfc.imag, rel=1e-9)


def test_voltage_drop_approximation():
    """ΔU ≈ (R·P + X·Q)/U holds for small drops."""
    v = inputs(p_r_kw=20, q_l_kvar=15, p_nl_kw=0, line_len_m=100)
    r = calculate(v)
    zt = r.z.zs + r.z.zl
    s = r.f.s_load
    du_approx = (zt.real * s.real + zt.imag * s.imag) / 400.0
    du_exact = 400.0 - u_ll(r.f.vl)
    assert du_exact == pytest.approx(du_approx, rel=0.05)


def test_overhead_line_drop_dominated_by_reactive_power():
    base = dict(line_kind="ohl", line_type="ohl_Al_70", line_len_m=500, p_nl_kw=0)
    r_p = calculate(inputs(**base, p_r_kw=50, q_l_kvar=0))
    r_q = calculate(inputs(**base, p_r_kw=0, q_l_kvar=50))
    assert 400 - u_ll(r_q.f.vl) > 0.6 * (400 - u_ll(r_p.f.vl))


def test_stronger_grid_reduces_thd():
    weak = calculate(inputs(sk_mva=10, tr_sr=250, tr_uk=4.0))
    strong = calculate(inputs(sk_mva=500, tr_sr=1000, tr_uk=6.0))
    assert strong.thd["b"] < weak.thd["b"]


def test_thd_scales_with_source_impedance():
    """Without capacitors U_h ∝ Z_h: doubling grid+trafo impedance ~doubles THDu."""
    v = inputs(sk_mva=1e6, q_l_kvar=0, p_r_kw=0, line_len_m=1)
    r1 = calculate(dict(v, tr_uk=3.0))
    r2 = calculate(dict(v, tr_uk=6.0))
    assert r2.thd["b"] / r1.thd["b"] == pytest.approx(2.0, rel=0.15)


def test_parallel_resonance_estimate():
    r = calculate(scenario_values("pfc_resonance"))
    h_peak, _ = parallel_resonance_peak(r.params, r.z)
    assert h_peak == pytest.approx(r.h_res_approx, rel=0.1)


def test_detuning_reduces_distortion():
    v = scenario_values("pfc_resonance")
    r0 = calculate(v)
    r7 = calculate(dict(v, pfc_p_pct=7.0))
    assert r7.thd["b"] < 0.5 * r0.thd["b"]
    assert series_resonance_order(r7.params) == pytest.approx(3.78, abs=0.01)


def test_pfc_effective_output_independent_of_detuning():
    for pp in (0.0, 5.67, 7.0, 14.0):
        r = calculate(inputs(p_r_kw=0, q_l_kvar=0, p_nl_kw=0, pfc_kvar=100, pfc_p_pct=pp,
                             sk_mva=1e6, tr_uk=1e-3, tr_ur=0.0))
        assert -r.f.s_pfc.imag == pytest.approx(100e3, rel=1e-3)


def test_triplen_harmonics_do_not_reach_mv():
    r = calculate(scenario_values("led_office"))
    assert r.i_neutral > 0
    zero = r.h.zero_seq
    assert np.all(np.abs(r.h.vq[zero]) == 0)
    assert np.all(np.abs(r.h.i_s[zero]) == 0)


def test_neutral_current_three_times_phase_third_harmonic():
    r = calculate(scenario_values("led_office"))
    k3 = list(r.h.orders).index(3)
    i3 = abs(r.h.i_line[k3])
    assert r.i_neutral >= 3 * i3


def test_pv_feed_in_raises_voltage():
    r = calculate(scenario_values("pv_feed_in"))
    assert u_ll(r.f.vl) > 400


@pytest.mark.parametrize("name", list(SCENARIOS))
def test_all_scenarios_converge(name):
    r = calculate(scenario_values(name))
    assert r.f.iterations < 100
    assert 300 < u_ll(r.f.vl) < 460


# --------------------------------------------------------------------------
# Cross-check against pandapower (optional:  pip install pandapower)
# --------------------------------------------------------------------------
def test_against_pandapower_load_flow():
    pp = pytest.importorskip("pandapower")
    v = inputs(sk_mva=1e6, p_nl_kw=0, q_c_kvar=0, pfc_kvar=0,
               p_r_kw=120, q_l_kvar=60, line_len_m=200)
    r = calculate(v)
    net = pp.create_empty_network()
    b_mv = pp.create_bus(net, vn_kv=v["u_mv_kv"])
    b_lv = pp.create_bus(net, vn_kv=0.4)
    b_ld = pp.create_bus(net, vn_kv=0.4)
    pp.create_ext_grid(net, b_mv, vm_pu=1.0)
    pp.create_transformer_from_parameters(
        net, b_mv, b_lv, sn_mva=v["tr_sr"] / 1e3, vn_hv_kv=v["u_mv_kv"], vn_lv_kv=0.4,
        vkr_percent=v["tr_ur"], vk_percent=v["tr_uk"], pfe_kw=0, i0_percent=0)
    pp.create_line_from_parameters(
        net, b_lv, b_ld, length_km=v["line_len_m"] / 1e3, r_ohm_per_km=0.124,
        x_ohm_per_km=0.080, c_nf_per_km=0, max_i_ka=0.354)
    # constant-impedance load = shunt (rated at 1 p.u.)
    pp.create_shunt(net, b_ld, p_mw=0.120, q_mvar=0.060, vn_kv=0.4)
    pp.runpp(net)
    assert net.res_bus.vm_pu.at[b_ld] == pytest.approx(u_ll(r.f.vl) / 400, abs=1e-4)
