# TheHER Python API Reference

TheHER can be used either through its Django web dashboard or directly as a Python library. This document describes the public Python API exported by the `theher` package and its data-parsing utilities.

---

## Package Exports (`theher`)

```python
from theher import HydrogenFitting, InvalidModelState
```

- **`HydrogenFitting`** (alias: `hydrogen_fitting`): Main kinetic modeling, optimization, and electrochemical diagnostics class.
- **`InvalidModelState`**: `ValueError` subclass raised when a parameter combination yields non-physical or non-finite steady-state predictions.

---

## `HydrogenFitting`

```python
class HydrogenFitting(
    file_path=None,
    area_electrode=None,
    ohmic_drop=0.0,
    ref_correction=None,
    ref_potential=None,
    pH=None,
    temperature=298.15,
    gas_constant=8.314462618,
    potential_min=None,
    potential_max=None,
    bbv_initial=0.5,
    bbh_initial=0.5,
    vary_bbv=False,
    vary_bbh=False,
    bbv_min=0.0,
    bbv_max=1.0,
    bbh_min=0.0,
    bbh_max=1.0,
    k1_initial=None,
    k1_min=1e-20,
    k1_max=1e-2,
    vary_k1=True,
    k1r_initial=None,
    k1r_min=1e-20,
    k1r_max=1e-2,
    vary_k1r=True,
    k2_initial=None,
    k2_min=1e-20,
    k2_max=1e-2,
    vary_k2=True,
    k2r_initial=None,
    k2r_min=1e-20,
    k2r_max=1e-2,
    vary_k2r=True,
    k3_initial=None,
    k3_min=1e-20,
    k3_max=1e-2,
    vary_k3=True,
    k3r_initial=None,
    k3r_min=1e-20,
    k3r_max=1e-2,
    vary_k3r=True,
    delimiter="auto",
    current_col=2,
    potential_col=1,
    current_units="A",
)
```

### Constructor Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `file_path` | `str` / `Path` | `None` | Path to a two-column delimited text/CSV polarization dataset. |
| `area_electrode` | `float` | `1.0` | Electrode surface area ($\text{cm}^2$) used to compute current density $j = I / A$. |
| `ohmic_drop` | `float` | `0.0` | Uncompensated resistance ($\Omega$) for $iR$ compensation ($E_{\text{corr}} = E_{\text{raw}} - I_{\text{raw}} R_{\Omega} + E_{\text{corr,ref}}$). |
| `ref_correction` | `float \| None` | `None` | Explicit potential offset (V). If omitted, calculated as $E_{\text{ref}} + \frac{2.302585\,RT}{F}\text{pH}$. |
| `ref_potential` | `float \| None` | `None` | Reference electrode potential vs. SHE (V). |
| `pH` | `float \| None` | `None` | Electrolyte pH for conversion to RHE. |
| `temperature` | `float` | `298.15` | Absolute temperature (K). |
| `gas_constant` | `float` | `8.314462618` | Universal gas constant $R$ ($\text{J mol}^{-1}\text{ K}^{-1}$). |
| `potential_min`, `potential_max` | `float \| None` | `None` | Optional potential bounds (V) to crop the processed dataset before fitting. |
| `bbv_initial`, `bbh_initial` | `float` | `0.5` | Initial Volmer ($\beta_V$) and Heyrovsky ($\beta_H$) symmetry factors. |
| `vary_bbv`, `vary_bbh` | `bool` | `False` | Whether $\beta_V$ and $\beta_H$ are optimized during fitting. |
| `bbv_min`, `bbv_max`, `bbh_min`, `bbh_max` | `float` | `0.0`, `1.0` | Optimization bounds for $\beta_V$ and $\beta_H$. |
| `k*_initial` | `float \| None` | `None` | Initial guesses for $k_1, k_{-1}, k_2, k_{-2}, k_3, k_{-3}$ ($\text{mol cm}^{-2}\text{ s}^{-1}$). Randomly sampled in $\log_{10}$-space if `None`. |
| `k*_min`, `k*_max` | `float` | `1e-20`, `1e-2` | Positive optimization bounds for each rate constant. |
| `vary_k*` | `bool` | `True` | Whether each rate constant is free during fitting. |
| `delimiter` | `str` | `"auto"` | Column separator (`"auto"`, `","`, `"\t"`, `";"`, `" "`). |
| `current_col`, `potential_col` | `int` | `2`, `1` | 1-based column indices for current and potential in the input file. |
| `current_units` | `str` | `"A"` | Label for input current units. |

### Key Attributes After Initialization

- `potential` (`np.ndarray`): Corrected (and optionally windowed) potential values in V.
- `current` / `current_density` (`np.ndarray`): Normalized current density in $\text{A cm}^{-2}$.
- `f1` (`float`): Dimensionless electrochemical factor $F / (RT)$ in $\text{V}^{-1}$.
- `result_model` (`lmfit.model.ModelResult | None`): Fitted result populated after calling `fit_data()`.

---

### Methods

#### `fit_data(...)`

```python
result = fitter.fit_data(
    model_type="Volmer-Heyrovsky",
    fitting_method="least_squares",
    global_method="differential_evolution",
    use_global_search=True,
    n_starts=1,
    relative_error=0.03,
    current_noise=0.0,
    max_nfev_global=30000,
    max_nfev_local=20000,
    robust_loss="soft_l1",
    robust_f_scale=1.0,
)
```

Fits the loaded polarization curve in log-rate-constant space and returns an `lmfit.model.ModelResult`.

**Supported `model_type` values:**
- `"Volmer-Heyrovsky"` (aliases: `"simplified"`, `"vh"`): Reversible Volmer + reversible Heyrovsky ($k_1, k_{-1}, k_2, k_{-2}, \beta_V, \beta_H$).
- `"Volmer-Heyrovsky-Irreversible"` (aliases: `"vhi"`): Irreversible Volmer + Heyrovsky ($k_1, k_2, \beta_V, \beta_H$).
- `"Volmer-Tafel"` (aliases: `"vt"`, `"tafel_volmer"`): Reversible Volmer + reversible Tafel ($k_1, k_{-1}, k_3, k_{-3}, \beta_V$).
- `"Volmer-Heyrovsky-Tafel"` (aliases: `"full"`, `"vht"`): Full three-step mechanism with microscopic reversibility constraints $k_{-2} = k_1 k_2 / k_{-1}$ and $k_{-3} = k_3 k_1^2 / k_{-1}^2$.

**Weighting:** Point-wise uncertainties are computed as $\sigma_i = \sqrt{(\text{relative\_error}\cdot |j_i|)^2 + \text{current\_noise}^2}$ (falling back to uniform weights when both are zero).

---

#### `get_params_dict(include_internal=False)`

Returns a `dict` mapping physical parameter names (`k1`, `k1r`, ..., `bbv`, `bbh`) to their fitted floating-point values. Set `include_internal=True` to also include internal `log_k*` optimization variables.

#### `get_stats()`

Returns a `dict` of goodness-of-fit statistics:
- `chisqr`: Chi-square ($\chi^2$)
- `redchi`: Reduced chi-square ($\chi_\nu^2$)
- `aic`: Akaike Information Criterion
- `bic`: Bayesian Information Criterion
- `r_squared`: Coefficient of determination ($R^2$)
- `nfree`, `nvarys`, `ndata`: Degrees of freedom, number of varied parameters, and number of observations.

#### `get_results()`

Returns a dictionary bundling `"result_model"`, `"model_type"`, `"parameters"`, `"fit_report"` (text report from LMFIT including standard errors and parameter correlation matrix), and `"fit_metadata"`.

#### `compute_theta(x=None)`

Computes steady-state surface coverages evaluated at `x` (defaults to `self.potential`).
- **Returns:** `(theta_h, theta_empty)` as two `np.ndarray` arrays satisfying $\theta_H + \theta_{\text{empty}} = 1$.

#### `compute_decomposition(x=None)`

Evaluates the $\log_{10}$ elementary reaction rates for each mechanistic step at potential `x`.
- **Returns:** `dict` containing `"x"`, `"volmer"`, `"total"`, and `"heyrovsky"` and/or `"tafel"` depending on the fitted mechanism.

#### `compute_tafel_slope(x=None, use_fitted=True, window_size=10, method="rolling", skip_initial=0)`

Computes the potential-dependent local Tafel slope in $\text{mV dec}^{-1}$.
- When `method="rolling"`: returns an `(M, 2)` NumPy array of `[mean_potential_V, slope_mV_dec]`.
- When `method="gradient"`: returns `(potentials_V, slopes_mV_dec)`.

---

## Data Parsing Utility (`webapp.utils.parsers`)

```python
from webapp.utils.parsers import parse_data_file, detect_separator

potential, current = parse_data_file(
    "sample_data/Pt_example.txt",
    delimiter="auto",
    current_col=2,
    potential_col=1,
    skiprows=0,
)
```

- `detect_separator(path, sample_lines=5)`: Infers the most frequent delimiter among `,`, `\t`, `;`, and space.
- `parse_data_file(path, delimiter="auto", current_col=1, potential_col=2, skiprows=0)`: Loads a delimited electrochemical file using 1-based column indices and returns `(potential, current)` as 1D float NumPy arrays.

---

## Minimal End-to-End Example

```python
from theher import HydrogenFitting

fitter = HydrogenFitting(
    file_path="sample_data/Pt_example.txt",
    area_electrode=0.196,
    ohmic_drop=6.05,
    ref_potential=0.098,
    pH=14.0,
    current_col=2,
    potential_col=1,
)

fitter.fit_data(
    model_type="Volmer-Heyrovsky",
    fitting_method="least_squares",
    use_global_search=False,
    n_starts=3,
    relative_error=0.03,
)

print("Stats:", fitter.get_stats())
print("Parameters:", fitter.get_params_dict())
theta_h, theta_empty = fitter.compute_theta()
tafel = fitter.compute_tafel_slope(window_size=10, method="rolling")
```
