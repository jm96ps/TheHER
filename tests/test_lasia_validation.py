"""Automated verification of the Volmer-Heyrovsky model against Lasia (2019).

Reproduces Set I worked examples (Examples 1, 2, and 4) from:
Lasia, A. (2019). Mechanism and Kinetics of the Hydrogen Evolution Reaction.
International Journal of Hydrogen Energy, 44(36), 19484-19518.
"""

import os
import tempfile
import numpy as np
from lmfit import Parameters

from webapp.models.hydrogen import F_CONST, R_CONST, HydrogenFitting

TEMPERATURE_K = 298.15
TAFEL_HIGH_MV = np.log(10.0) * R_CONST * TEMPERATURE_K / (0.5 * F_CONST) * 1000.0
TAFEL_LOW_MV = np.log(10.0) * R_CONST * TEMPERATURE_K / (1.5 * F_CONST) * 1000.0


def _evaluate_lasia_case(k1, k1r, k2, k2r, bbv=0.5, bbh=0.5, n=400):
    potentials = np.linspace(0.0, -0.5, n)
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    np.savetxt(path, np.column_stack((np.zeros_like(potentials), potentials)), delimiter=",")
    try:
        fitter = HydrogenFitting(
            file_path=path,
            area_electrode=1.0,
            delimiter=",",
            current_col=1,
            potential_col=2,
            temperature=TEMPERATURE_K,
        )
    finally:
        os.remove(path)

    params = Parameters()
    for name, val in (("k1", k1), ("k1r", k1r), ("k2", k2), ("k2r", k2r), ("bbv", bbv), ("bbh", bbh)):
        params.add(name, value=val)

    class _DummyResult:
        pass

    fitter.result_model = _DummyResult()
    fitter.result_model.params = params
    fitter.model_type = "Volmer-Heyrovsky"

    theta0, _ = fitter.compute_theta(x=[0.0])
    current = fitter._volmer_heyrovsky_current_density(
        potentials, k1, k1r, k2, k2r, bbv, bbh, invalid_scale=1.0
    )
    fitter.potential = potentials
    fitter.current = current
    x_t, slope = fitter.compute_tafel_slope(use_fitted=False, method="gradient")
    theta_all, _ = fitter.compute_theta(x=potentials)
    return float(theta0[0]), x_t, slope, theta_all


def _slope_at(x_t, slope, eta):
    idx = int(np.argmin(np.abs(x_t - eta)))
    return float(slope[idx])


def test_lasia_example1_set1():
    """Example 1 (Set I): high equilibrium coverage and ~118.3 mV/dec at high |eta|."""
    k1, k1r, k2, k2r = 1e-9, 1e-11, 9e-12, 9e-10
    assert np.isclose((k1 * k2) / (k1r * k2r), 1.0, rtol=1e-12, atol=0.0)

    theta0, x_t, slope, _ = _evaluate_lasia_case(k1, k1r, k2, k2r)
    assert np.isclose(theta0, k1 / (k1 + k1r), rtol=0.0, atol=1e-12)
    assert np.isclose(_slope_at(x_t, slope, -0.45), TAFEL_HIGH_MV, rtol=0.0, atol=0.05)


def test_lasia_example2_set1():
    """Example 2 (Set I): near-unity coverage and ~118.3 mV/dec at high |eta|."""
    k1, k1r, k2, k2r = 1e-7, 1e-10, 1e-12, 1e-9
    assert np.isclose((k1 * k2) / (k1r * k2r), 1.0, rtol=1e-12, atol=0.0)

    theta0, x_t, slope, _ = _evaluate_lasia_case(k1, k1r, k2, k2r)
    assert np.isclose(theta0, k1 / (k1 + k1r), rtol=0.0, atol=1e-12)
    assert np.isclose(_slope_at(x_t, slope, -0.45), TAFEL_HIGH_MV, rtol=0.0, atol=0.05)


def test_lasia_example4_set1():
    """Example 4 (Set I): transition from ~39.4 mV/dec at low |eta| to ~118.3 mV/dec at high |eta|."""
    k1, k1r, k2, k2r = 1e-4, 1e-1, 2e-11, 2e-14
    assert np.isclose((k1 * k2) / (k1r * k2r), 1.0, rtol=1e-12, atol=0.0)

    theta0, x_t, slope, theta_all = _evaluate_lasia_case(k1, k1r, k2, k2r)
    assert np.isclose(theta0, k1 / (k1 + k1r), rtol=0.0, atol=1e-12)
    assert 38.0 <= _slope_at(x_t, slope, -0.05) <= 40.5
    assert np.isclose(_slope_at(x_t, slope, -0.08), TAFEL_LOW_MV, rtol=0.0, atol=1.0)
    assert np.isclose(_slope_at(x_t, slope, -0.45), TAFEL_HIGH_MV, rtol=0.0, atol=0.05)
    assert theta_all[-1] > 0.999
