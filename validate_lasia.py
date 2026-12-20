"""Validate the Volmer-Heyrovsky implementation against Lasia's worked examples.

Currents are computed directly from the model current-density function
(not from ``compute_decomposition``, which returns log10 rates), and the
local Tafel slope is evaluated at fixed overpotentials.
"""
import os
import sys
import tempfile

import numpy as np
from lmfit import Parameters

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from webapp.models.hydrogen import hydrogen_fitting

ETA_REPORT = (-0.02, -0.05, -0.10, -0.20, -0.30, -0.45)


def _make_fitter(potentials):
    fd, path = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    np.savetxt(path, np.column_stack((np.zeros_like(potentials), potentials)), delimiter=",")
    try:
        fitter = hydrogen_fitting(file_path=path, area_electrode=1.0, delimiter=",",
                                  current_col=1, potential_col=2)
    finally:
        os.remove(path)
    return fitter


def run_example(name, k1, k1r, k2, k2r, expected, bbv=0.5, bbh=0.5, n=400):
    print(f"=== {name}: k1={k1:g}, k-1={k1r:g}, k2={k2:g}, k-2={k2r:g}")
    eq_ratio = (k1 * k2) / (k1r * k2r)
    print(f"Equilibrium check k1*k2/(k-1*k-2) = {eq_ratio:.3g} (must be 1 so that eta = E)")

    potentials = np.linspace(0.0, -0.5, n)
    fitter = _make_fitter(potentials)

    params = Parameters()
    for pname, val in (("k1", k1), ("k1r", k1r), ("k2", k2), ("k2r", k2r), ("bbv", bbv), ("bbh", bbh)):
        params.add(pname, value=val)

    class _Result:
        pass

    fitter.result_model = _Result()
    fitter.result_model.params = params
    fitter.model_type = "Volmer-Heyrovsky"

    theta0, _ = fitter.compute_theta(x=[0.0])
    line = f"theta_H(eta=0) = {theta0[0]:.4f}"
    if "theta0" in expected:
        line += f"  (Lasia: {expected['theta0']})"
    print(line)

    current = fitter._volmer_heyrovsky_current_density(potentials, k1, k1r, k2, k2r, bbv, bbh, invalid_scale=1.0)
    fitter.potential = potentials
    fitter.current = current
    x_t, slope = fitter.compute_tafel_slope(use_fitted=False, method="gradient")
    theta_all, _ = fitter.compute_theta(x=potentials)

    print("  eta (V)   theta_H   b (mV/dec)")
    for eta in ETA_REPORT:
        i = int(np.argmin(np.abs(x_t - eta)))
        print(f"  {eta:7.3f}   {theta_all[i]:.4f}   {slope[i]:8.1f}")
    print(f"Expected (Lasia): {expected.get('tafel', 'n/a')}\n")


if __name__ == "__main__":
    run_example("Lasia Example 1 (Set I)", 1e-9, 1e-11, 9e-12, 9e-10,
                {"theta0": "~0.9901", "tafel": "~118 mV/dec at high overpotential"})
    run_example("Lasia Example 2 (Set I)", 1e-7, 1e-10, 1e-12, 1e-9,
                {"theta0": "close to 1", "tafel": "~118 mV/dec at high overpotential"})
    run_example("Lasia Example 4 (Set I)", 1e-4, 1e-1, 2e-11, 2e-14,
                {"tafel": "~39 mV/dec at low, ~118 mV/dec at high overpotential"})
