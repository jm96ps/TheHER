# HER Fitting Analysis

**An interactive web application for fitting and analyzing Hydrogen Evolution Reaction (HER) electrochemical data.**

[![DOI](https://zenodo.org/badge/1124731941.svg)](https://doi.org/10.5281/zenodo.18099697)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)

## 🌐 Live Demo

**Try the web app here:** [https://theher.onrender.com/](https://theher.onrender.com/)

---

## 📖 Overview

**TheHER** is an open-source web application designed to process and analyze Hydrogen Evolution Reaction (HER) data to extract fundamental kinetic information.

By fitting your polarization curves (Current vs. Potential) to well-established kinetic reaction models, you can seamlessly evaluate the quality of the fit and extract chemical kinetic constants. To provide a comprehensive view of the reaction pathway, the application plots the polarization curve concurrently with **surface hydrogen coverage ($\theta_{H}$)** and **rolling Tafel slopes**.

This tool is built to assist both expert electrochemists in deep-dive analyses and students learning electrochemistry concepts.

### Key Features

- **Panel Analysis Dashboard**: Instantly visualize your Experimental Data, Fit Results, Surface Coverage, and Tafel Slopes in one place.
- **Multiple Kinetic Models**: Choose between Volmer-Heyrovsky, Volmer-Heyrovsky-Irreversible, Volmer-Tafel, and Volmer-Heyrovsky-Tafel mechanisms.
- **Robust Data Processing**: Built-in support for Ohmic Drop compensation, electrode area and Reference Potential corrections.
- **Point-and-Click**: No coding required! Upload your `.txt` or `.csv` files and run the fit directly from your browser.
- **Python API & Tutorial**: Use the models and analysis functions programmatically (see [docs/api.md](docs/api.md) and [HER_Fitting_Tutorial.ipynb](HER_Fitting_Tutorial.ipynb)).

---

## 🚀 Getting Started (Local Development)

If you wish to run the web application on your local machine instead of the live demo, follow these simple steps:

### 1. Requirements

Ensure you have Python 3.10+ installed. It is highly recommended to use a virtual environment (`venv` or `conda`).

### 2. Installation

Clone the repository and install the package along with its web and testing dependencies:

```bash
git clone https://github.com/jm96ps/TheHER.git
cd TheHER
pip install -e ".[web,test]"
```

If you only want the Python fitting library (without the Django web server), run:

```bash
pip install -e .
```

Alternatively, you can install pinned deployment dependencies via `pip install -r requirements.txt && pip install -e .`.

### 3. Option A: Run the Web Application Locally

Launch the Django web server:

```bash
python manage.py runserver
```

Open your browser and navigate to: `http://localhost:8000`

### 4. Option B: Use as a Python Library

You can also use TheHER directly in Python scripts or Jupyter notebooks:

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

# Fit kinetic rates (e.g., "Volmer-Heyrovsky", "Volmer-Tafel", or "Volmer-Heyrovsky-Tafel")
result = fitter.fit_data(model_type="Volmer-Heyrovsky")
print("Fitted rates:", fitter.get_params_dict())

# Compute surface coverage & rolling Tafel slope
theta_h, theta_empty = fitter.compute_theta()
tafel_slope = fitter.compute_tafel_slope(window_size=10)
```

See [examples/quickstart_fitting.py](examples/quickstart_fitting.py), [HER_Fitting_Tutorial.ipynb](HER_Fitting_Tutorial.ipynb), and the [API Reference](docs/api.md) for complete usage examples and function documentation.

### 5. Running the Automated Test Suite

To verify your local installation and validate the kinetic models, parsing routines, and plotting pipeline, run:

```bash
pytest -v
```

Tests are also executed automatically on Python 3.10, 3.11, and 3.12 via GitHub Actions (`.github/workflows/ci.yml`).

---

## 🧪 How to Use

1. **Upload Data**: Use the file upload button on the left panel to select your Linear Sweep Voltammetry (LSV) data file.
2. **Configure Parameters**: Adjust your Experimental Parameters such as Ohmic Drop, Electrode Area, Reference Potential, and pH.
3. **Select Model**: Choose among `Volmer-Heyrovsky`, `Volmer-Heyrovsky-Irreversible`, `Volmer-Tafel`, or `Volmer-Heyrovsky-Tafel`.
4. **Run Fit**: Click the **"Run Kinetic Fitting & Analysis"** button. The application will fit the data and automatically render the analysis plots.

_Note: You can click "Load Sample Data (Pt)" to instantly load a test dataset and explore the interface._

---

## 📚 Theory & Models

The Hydrogen Evolution Reaction in alkaline/neutral media proceeds via the following steps:

```math
\ce{2H2O + 2e- <--> H2 + 2OH-}
```

The application models this using combinations of the following primary steps:

1. **Volmer step** (Electrochemical hydrogen adsorption):
   ```math
   \ce{H2O + e- + M <-->[\overrightarrow{k}_1][\overrightarrow{k}_{-1}] MH + OH-}
   ```
   ```math
   v_1= k_1 (1-\theta) e^{-\text{f} \eta  \beta _V}-k_{-1} \theta e^{\text{f} \eta  \left(1-\beta _V\right)}
   ```
2. **Heyrovsky step** (Electrochemical desorption):
   ```math
   \ce{H2O + MH + e- <-->[\overrightarrow{k}_2][\overrightarrow{k}_{-2}] H2 + OH-}
   ```
   ```math
   v_2= k_2 \theta e^{-\text{f} \eta  \beta _H}-k_{-2} (1-\theta) e^{\text{f} \eta  \left(1-\beta _H\right)}
   ```
3. **Tafel step** (Chemical desorption, _used in Full Model_):
   ```math
   \ce{2MH<-->[{k}_3][{k}_{-3}] H2 +2M}
   ```
   ```math
   v_3= k_3 \theta^2-k_{-3} (1-\theta)^2
   ```
   **Models**

$\eta$ : overpotential (V)

$f = \frac{F}{RT}$

1. **Volmer-Heyrovsky**

```math
\theta = \frac{k_1 e^{\text{f} \eta  \beta _H}+k_{-2} e^{\text{f} \eta  \left(\beta _V+1\right)}}{k_1 e^{\text{f} \eta  \beta _H}+k_{-1} e^{\text{f} \eta  \left(\beta _H+1\right)}+k_2 e^{\text{f} \eta  \beta _V}+k_{-2} e^{\text{f} \eta  \left(\beta _V+1\right)}}
```

```math
i= -F (v_1+v2) = -\frac{2 F k_1 k_2 \left(1-e^{2 \text{f} \eta }\right)}{k_1 e^{\text{f} \eta  \beta _H}+k_{-1} e^{\text{f} \eta  \left(\beta _H+1\right)}+k_2 e^{\text{f} \eta  \beta _V}+k_{-2} e^{\text{f} \eta  \left(\beta _V+1\right)}}
```

2. **Volmer-Tafel**

```math
\theta= \frac{\sqrt{\left(k_1 \left(-e^{-\text{f} \eta  \beta _V}\right)-k_{-1} e^{\text{f} \eta  \left(1-\beta _V\right)}-4 k_{-3}\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}+k_1 \left(-e^{-\text{f} \eta  \beta _V}\right)-k_{-1} e^{\text{f} \eta  \left(1-\beta _V\right)}-4 k_{-3}}{4 (k_3-k_{-3})}
```

```math
i=-F\ 2v_3= -\frac{F e^{-2 \text{f} \eta  \beta _V} \left(2 k_1 k_{-1} e^{\text{f} \eta }-k_1 e^{\text{f} \eta  \beta _V} \sqrt{e^{-2 \text{f} \eta  \beta _V} \left(k_{-1} e^{\text{f} \eta }+4 k_{-3} e^{\text{f} \eta  \beta _V}+k_1\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}-k_{-1} e^{\text{f} \eta  \left(\beta _V+1\right)} \sqrt{e^{-2 \text{f} \eta  \beta _V} \left(k_{-1} e^{\text{f} \eta }+4 k_{-3} e^{\text{f} \eta  \beta _V}+k_1\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}+4 k_1 k_3 e^{\text{f} \eta  \beta _V}+k_{-1}^2 e^{2 \text{f} \eta }+4 k_{-1} k_{-3} e^{\text{f} \eta  \left(\beta _V+1\right)}+k_1^2\right)}{4 (k_3-k_{-3})}
```

3. **Volmer-Heyrovsky-Tafel**

```math
\theta= \frac{-\sqrt{\left(-k_2 e^{-\text{f} \eta  \beta _H}-k_{-2} e^{\text{f} \eta  \left(1-\beta _H\right)}+k_1 \left(-e^{-\text{f} \eta  \beta _V}\right)-k_{-1} e^{\text{f} \eta  \left(1-\beta _V\right)}-4 k_{-3}\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_{-2} e^{\text{f} \eta  \left(1-\beta _H\right)}+k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}+k_2 e^{-\text{f} \eta  \beta _H}+k_{-2} e^{\text{f} \eta  \left(1-\beta _H\right)}+k_1 e^{-\text{f} \eta  \beta _V}+k_{-1} e^{\text{f} \eta  \left(1-\beta _V\right)}+4 k_{-3}}{2 (2 k_{-3}-2 k_3)}
```

```math
i= -F\ (v_1 +v_2)= \frac{F e^{-2 \text{f} \eta  \left(\beta _H+\beta _V\right)} \left(k_1^2 \left(-e^{2 \text{f} \eta  \beta _H}\right)-2 k_1 k_{-1} e^{\text{f} \eta  \left(2 \beta _H+1\right)}+k_1 e^{\text{f} \eta  \left(2 \beta _H+\beta _V\right)} \sqrt{\left(k_2 e^{-\text{f} \eta  \beta _H}+k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+k_{-1} e^{-\text{f} \eta  \left(\beta _V-1\right)}+4 k_{-3}\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}+k_{-1} e^{\text{f} \eta  \left(2 \beta _H+\beta _V+1\right)} \sqrt{\left(k_2 e^{-\text{f} \eta  \beta _H}+k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+k_{-1} e^{-\text{f} \eta  \left(\beta _V-1\right)}+4 k_{-3}\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}-k_2 e^{\text{f} \eta  \left(\beta _H+2 \beta _V\right)} \sqrt{\left(k_2 e^{-\text{f} \eta  \beta _H}+k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+k_{-1} e^{-\text{f} \eta  \left(\beta _V-1\right)}+4 k_{-3}\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}-k_{-2} e^{\text{f} \eta  \left(\beta _H+2 \beta _V+1\right)} \sqrt{\left(k_2 e^{-\text{f} \eta  \beta _H}+k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+k_{-1} e^{-\text{f} \eta  \left(\beta _V-1\right)}+4 k_{-3}\right){}^2-4 (2 k_{-3}-2 k_3) \left(k_{-2} e^{-\text{f} \eta  \left(\beta _H-1\right)}+k_1 e^{-\text{f} \eta  \beta _V}+2 k_{-3}\right)}-4 k_1 k_3 e^{\text{f} \eta  \left(2 \beta _H+\beta _V\right)}-k_{-1}^2 e^{2 \text{f} \eta  \left(\beta _H+1\right)}-4 k_{-1} k_{-3} e^{\text{f} \eta  \left(2 \beta _H+\beta _V+1\right)}+4 k_2 k_{-3} e^{\text{f} \eta  \left(\beta _H+2 \beta _V\right)}+4 k_{-2} k_3 e^{\text{f} \eta  \left(\beta _H+2 \beta _V+1\right)}+k_2^2 e^{2 \text{f} \eta  \beta _V}+2 k_2 k_{-2} e^{\text{f} \eta  \left(2 \beta _V+1\right)}+k_{-2}^2 e^{2 \text{f} \eta  \left(\beta _V+1\right)}\right)}{4 (k_3-k_{-3})}
```

### Fitting Defaults and Model Properties

- **Log-space fitting**: Rate constants are optimized as natural logarithms internally to ensure positivity and scale properly.
- **Physical reporting**: Displayed `k` values are the physical rates obtained by exponentiation.
- **Symmetry factors**: Volmer ($\beta_V$) and Heyrovsky ($\beta_H$) symmetry factors are fixed at 0.5 by default but can be optionally fitted.
- **Local refinement**: The default local method is bounded `least_squares`.
- **Global search**: A global differential evolution search is optional and recommended for difficult fits, though it is slower.
- **Current weights**: Proper weighting requires experimental relative uncertainty and/or a noise floor.
- **Derived rates**: In the full model, `k2r` and `k3r` are derived parameters determined by microscopic reversibility and should only be used when justified by the underlying mechanism.

---

## 📖 References & Citation

If you use this tool in your research, please consider citing it:

```bibtex
@software{TheHER,
  author = {James Silva},
  title = {TheHER: Interactive web application for fitting and analyzing Hydrogen Evolution Reaction (HER) electrochemical data},
  year = {2026},
  url = {https://github.com/jm96ps/TheHER}
}
```

### Scientific Literature

- Lasia, Andrzej. “Mechanism and Kinetics of the Hydrogen Evolution Reaction.” _International Journal of Hydrogen Energy_ 44, no. 36 (2019): 19484–518. [10.1016/j.ijhydene.2019.05.183](https://doi.org/10.1016/j.ijhydene.2019.05.183)
- van der Heijden et al. “Tafel Slope Plot as a Tool to Analyze Electrocatalytic Reactions.” _ACS Energy Letters_ (2024). [10.1021/acsenergylett.4c00266](https://doi.org/10.1021/acsenergylett.4c00266)

---

## 🤖 AI Usage Disclosure

The core electrochemical models, kinetic formulations, fitting architecture, and scientific validation logic were designed and developed by the author. Generative AI tools (Google Gemini and GitHub Copilot) were used as development assistants for Django web-application scaffolding, code refactoring, debugging, automated test scaffolding, documentation formatting, and language refinement of the README and manuscript. All AI-assisted code and text were thoroughly reviewed, modified, and verified by the human author, who takes full responsibility for the scientific accuracy, originality, and integrity of the software and manuscript.

---

## 🤝 Contributing & Community

- **Contributing**: Please review our [Contributing Guidelines](CONTRIBUTING.md) before submitting pull requests or opening issues.
- **Code of Conduct**: All participants agree to adhere to our [Code of Conduct](CODE_OF_CONDUCT.md).
- **Citation Metadata**: See [CITATION.cff](CITATION.cff) for machine-readable citation formats.

---

## 📄 License & Support

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

For issues, questions, or suggestions, please [Open an Issue](https://github.com/jm96ps/TheHER/issues) or contact `jamesmario@usp.br`.

<p align="center">
  <a href="https://buymeacoffee.com/jm96ps">
    <img src="https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png" alt="Buy Me A Coffee">
  </a>
</p>
