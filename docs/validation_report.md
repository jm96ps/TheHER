# Numerical Validation Report — TheHER

This document summarizes the automated numerical verification of the steady-state Hydrogen Evolution Reaction (HER) kinetic models implemented in **TheHER** (`webapp/models/hydrogen.py`), including exact comparisons against analytical benchmark examples from Lasia (2019) and synthetic curve-recovery tests.

- **Date:** 2026-12-20
- **Python runtime:** Python 3.12
- **Reference temperature:** $T = 298.15\ \text{K}$
- **Physical constants:** $F = 96485.3321\ \text{C mol}^{-1}$, $R = 8.314462618\ \text{J mol}^{-1}\ \text{K}^{-1}$
- **Theoretical Tafel limits ($\beta_V = \beta_H = 0.5$):**
  - High overpotential ($\alpha = 0.5$): $b_{118} = \frac{\ln(10)\,RT}{0.5 F} = 118.318699\ \text{mV dec}^{-1}$
  - Low overpotential Heyrovsky-limiting regime ($\alpha = 1.5$): $b_{39} = \frac{\ln(10)\,RT}{1.5 F} = 39.439566\ \text{mV dec}^{-1}$

---

## 1. Lasia (2019) Set I Benchmarks (`tests/test_lasia_validation.py`)

Reference: Lasia, A. (2019). *Mechanism and Kinetics of the Hydrogen Evolution Reaction*. International Journal of Hydrogen Energy, 44(36), 19484–19518. DOI: `10.1016/j.ijhydene.2019.05.183`.

All three cases satisfy microscopic reversibility $\frac{k_1 k_2}{k_{-1} k_{-2}} = 1$ (verified within `rtol=1e-12`) so that $\eta = E$, and equilibrium hydrogen coverage $\theta_H(0) = \frac{k_1}{k_1 + k_{-1}}$.

### Input Rate Constants ($\text{mol cm}^{-2}\ \text{s}^{-1}$, $\beta_V = \beta_H = 0.5$)

| Benchmark | $k_1$ | $k_{-1}$ | $k_2$ | $k_{-2}$ |
| :--- | :---: | :---: | :---: | :---: |
| **Example 1 (Set I)** | $1\times 10^{-9}$ | $1\times 10^{-11}$ | $9\times 10^{-12}$ | $9\times 10^{-10}$ |
| **Example 2 (Set I)** | $1\times 10^{-7}$ | $1\times 10^{-10}$ | $1\times 10^{-12}$ | $1\times 10^{-9}$ |
| **Example 4 (Set I)** | $1\times 10^{-4}$ | $1\times 10^{-1}$ | $2\times 10^{-11}$ | $2\times 10^{-14}$ |

### Verification Results and Tolerances

| Benchmark | Observable | Analytical / Reference Value | Computed Value | Absolute Deviation | Enforced Tolerance | Status |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| **Example 1** | $\theta_H(\eta = 0)$ | `0.9900990099` | `0.9900990099` | `0.00e+00` | `atol = 1e-12` | PASS |
| **Example 1** | $b(\eta = -0.45\ \text{V})$ | `118.318699 mV/dec` | `118.318694 mV/dec` | `5.0e-6 mV/dec` | `atol = 0.05 mV/dec` | PASS |
| **Example 2** | $\theta_H(\eta = 0)$ | `0.9990009990` | `0.9990009990` | `0.00e+00` | `atol = 1e-12` | PASS |
| **Example 2** | $b(\eta = -0.45\ \text{V})$ | `118.318699 mV/dec` | `118.318699 mV/dec` | `< 1.0e-6 mV/dec` | `atol = 0.05 mV/dec` | PASS |
| **Example 4** | $\theta_H(\eta = 0)$ | `0.0009990010` | `0.0009990010` | `0.00e+00` | `atol = 1e-12` | PASS |
| **Example 4** | $b(\eta = -0.05\ \text{V})$ | `~39.44 mV/dec` *(finite reverse term)* | `38.5574 mV/dec` | `-0.8822 mV/dec` | `[38.0, 40.5] mV/dec` | PASS |
| **Example 4** | $b(\eta = -0.08\ \text{V})$ | `39.439566 mV/dec` | `39.9263 mV/dec` | `+0.4867 mV/dec` | `atol = 1.0 mV/dec` | PASS |
| **Example 4** | $b(\eta = -0.45\ \text{V})$ | `118.318699 mV/dec` | `118.312813 mV/dec` | `0.0059 mV/dec` | `atol = 0.05 mV/dec` | PASS |
| **Example 4** | $\theta_H(\eta = -0.50\ \text{V})$ | $\to 1$ | `0.999996` | — | `> 0.999` | PASS |

> **Note on Example 4 at low overpotential:** At $\eta = -0.05\ \text{V}$, the backward-reaction factor $(1 - e^{2f\eta})$ still contributes $\approx 2\%$, pulling the local Tafel slope slightly below the asymptotic $39.44\ \text{mV dec}^{-1}$ limit (`38.56 mV/dec`). By $\eta = -0.08\ \text{V}$, the backward contribution vanishes while $\theta_H$ begins rising (`0.022`), giving `39.93 mV/dec` before transitioning smoothly to `118.31 mV/dec` as $\theta_H \to 1$.

---

## 2. Volmer–Tafel Analytical Consistency & Model Recovery (`tests/test_hydrogen.py`, `tests/test_synthetic_recovery.py`)

| Test Case | Property Verified | Observed Value | Enforced Tolerance | Status |
| :--- | :--- | :---: | :--- | :---: |
| `test_volmer_tafel_theta_lasia_equations` | Max residual of Lasia Eq. 97 ($a\theta^2 + b\theta + c = 0$) over $[-0.6, 0.1]\ \text{V}$ | `1.610e-14` | `atol = 1e-10` | PASS |
| `test_volmer_tafel_fit_and_decomposition` | Steady-state rate balance ($\log_{10}|v_V| = \log_{10}|2 v_T|$) | Exact match | `atol = 1e-6` | PASS |
| `test_full_model_derived_rate_constants_explicit` | Microscopic reversibility constraints $k_{-2} = k_1 k_2 / k_{-1}$ and $k_{-3} = k_3 k_1^2 / k_{-1}^2$ | Symbolic expressions enforced | Exact expression check | PASS |
| `test_simplified_model_recovers_the_generated_current` | Noiseless synthetic V–H curve relative $L_2$ current error | `< 1e-5` | `rel_err < 1e-5` | PASS |
| `test_synthetic_recovery_simplified_shape` | Noisy (1% Gaussian) synthetic V–H curve recovery | `R^2 > 0.95` | `R^2 > 0.95` | PASS |
| `test_volmer_heyrovsky_irreversible_params_and_fit` | Finite fit and physical coverage $\theta_H \in [0, 1]$, $\theta_H + \theta_{\text{empty}} = 1$ | Exact conservation | `rtol=1e-5, atol=1e-8` | PASS |

---

## 3. Summary

- **Total validation tests executed:** 16/16 passed (`tests/test_lasia_validation.py`, `tests/test_synthetic_recovery.py`, `tests/test_hydrogen.py`).
- All analytical coverage and high-overpotential Tafel limits match theoretical expressions to within machine precision ($\theta_H(0)$) and $< 0.006\ \text{mV dec}^{-1}$ ($b_{118}$).
