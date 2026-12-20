---
title: "TheHER: An open-source web application and Python framework for kinetic modeling of the hydrogen evolution reaction"
tags:
  - Python
  - electrochemistry
  - hydrogen evolution reaction
  - electrocatalysis
  - kinetic modeling
  - Tafel analysis
authors:
  - name: James Mario Portela e Silva
    orcid: 0000-0002-3271-1478
    corresponding: true
    affiliation: 1
  - name: Edson Antonio Ticianelli
    orcid: 0000-0003-3432-2799
    affiliation: 1
  - name: Alan Massayuki Perdízio Sakita
    orcid: 0000-0001-6992-9334
    affiliation: 2
  - name: Amanda C. Garcia
    orcid: 0000-0002-0242-9244
    affiliation: 3

affiliations:
  - name: Instituto de Química de São Carlos, Universidade de São Paulo (USP), Brazil
    index: 1
  - name: Instituto de Pesquisas Energéticas e Nucleares (IPEN), São Paulo, Brazil
    index: 2
  - name: Van 't Hoff Institute for Molecular Sciences, University of Amsterdam, Netherlands
    index: 3
date: 20 December 2026
bibliography: paper.bib
---

# Summary

**TheHER** is an open-source web application and Python package designed to process hydrogen evolution reaction (HER) polarization data and extract fundamental kinetic parameters. With just a few clicks, it delivers a comprehensive kinetic evaluation from linear sweep voltammetry (LSV) measurements, providing an integrated view of the underlying reaction pathway. It accomplishes this by fitting experimental polarization curves using steady-state formalisms of well-established HER mechanisms (Volmer--Heyrovsky, Volmer--Heyrovsky--Irreversible, Volmer--Tafel, and Volmer--Heyrovsky--Tafel) [@lasia2019] to estimate elementary rate constants and symmetry factors. To evaluate fit quality beyond summary statistics, TheHER simultaneously plots the fitted polarization curve alongside the potential-dependent surface hydrogen coverage ($\theta_H$) and the rolling Tafel slope [@vanderheijden2024]. This synchronized view allows researchers to assess fitted parameters together with their derived physical observables, making TheHER useful both for electrocatalysis research and as an educational tool in electrochemistry courses.

# Statement of need

TheHER fills a practical gap that currently lacks a dedicated, accessible open-source application. Existing workflows for non-linear microkinetic fitting of HER polarization curves frequently rely on fragmented laboratory scripts or plugins tied to proprietary software such as OriginLab, MATLAB, or Microsoft Excel. In contrast, TheHER provides:

- An open-source Python implementation built on widely validated scientific libraries including NumPy [@harris2020], SciPy [@virtanen2020], LMFIT [@newville2014], and Matplotlib [@hunter2007];
- Direct control over physical-chemical and experimental preprocessing parameters, including electrode area normalization, ohmic drop ($iR$) compensation, electrolyte pH, temperature, reference electrode potential conversion to RHE, and potential windowing;
- Flexible estimation of kinetic rate constants and symmetry factors ($\beta_V$, $\beta_H$), allowing users to configure initial guesses, optimization bounds, fixed versus varied parameters, error weighting schemes, and specific mechanistic models;
- Real-time visualization of the $\theta_H(E)$ coverage profile and rolling Tafel slope alongside the polarization curve fit;
- Detailed statistical and identifiability diagnostics, including chi-square ($\chi^2$), reduced chi-square ($\chi_\nu^2$), coefficient of determination ($R^2$), Akaike (AIC) and Bayesian (BIC) information criteria, parameter standard errors, and correlation matrices.

# State of the field

Open-source electrochemical analysis software generally falls into three categories: graphical user interfaces (GUIs) dedicated to electrochemical impedance spectroscopy (EIS), code-first Python libraries requiring programming proficiency, and spreadsheet macros tied to proprietary ecosystems.

TheHER occupies a distinct niche by providing a zero-code, web-based platform specifically dedicated to the non-linear microkinetic fitting of steady-state HER polarization curves, while also exposing its core engine as an importable Python package (`theher`). Integrating multi-step HER modeling with synchronized visualization of surface coverage and rolling Tafel slopes makes mechanistic kinetic analysis accessible to experimentalists and students without requiring local installation or scripting, while supporting reproducible scripted workflows for advanced users.

| Existing Alternative                       | Primary Focus                              | Interface                    | Comparison with TheHER                                                                                                                                                                 |
| :----------------------------------------- | :----------------------------------------- | :--------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **DearEIS** [@yrjanaDearEIS2022]           | EIS fitting & equivalent circuits          | Desktop GUI & Python API     | Focused strictly on AC impedance spectroscopy; DC polarization curve microkinetics for HER are outside its scope.                                                                      |
| **ElectroKitty** [@vodebelectrokitty2025]  | General electrochemical mechanism modeling | Python package (code-first)  | Models broad electrochemical mechanisms via Python scripting, whereas TheHER provides a zero-code web interface and specialized HER diagnostics ($\theta_H$ and rolling Tafel slopes). |
| **MADAP** [@rahmanianmodular2023]          | High-throughput voltammetry & EIS          | Desktop GUI & Python package | Designed for general automated voltammetry and impedance pipelines rather than specialized multi-step HER kinetic discretization.                                                      |
| **impedance.py** [@murbachimpedancepy2020] | EIS equivalent circuit analysis            | Python package (code-first)  | Dedicated to AC impedance modeling rather than DC HER polarization curve fitting.                                                                                                      |
| **Taffit** [@codutotaffit2025]             | Objective linear Tafel fitting             | Excel VBA macro              | Extracts linear Tafel regions inside Microsoft Excel, whereas TheHER is cross-platform, open-source, and solves full non-linear steady-state Volmer--Heyrovsky--Tafel equations.       |

# Software design

For robust non-linear regression of electrochemical reaction rates spanning many orders of magnitude, TheHER builds on **LMFIT** [@newville2014] and optimizes elementary rate constants internally in natural-logarithm space ($\ln k_i$), ensuring strict positivity and improved numerical conditioning while reporting physical rate constants ($k_i = \exp(\ln k_i)$) to the user. In the full Volmer--Heyrovsky--Tafel mechanism, reverse rate constants $k_{-2}$ and $k_{-3}$ are constrained via thermodynamic microscopic reversibility relations [@lasia2019].

The sequential fitting and diagnostic pipeline is illustrated in \autoref{fig:workflow}. First, experimental LSV data undergo preprocessing (area normalization, $iR$ drop compensation, RHE shift, and optional potential cropping). Next, candidate parameter sets are explored through either multi-start log-uniform initialization or global differential evolution (`differential_evolution`). Promising candidates are then refined locally—by default using bounded Trust-Region Reflective non-linear least squares (`least_squares`) with a `soft_l1` robust loss function—while also supporting Levenberg--Marquardt, Powell, and Nelder--Mead optimizers. Users can further configure relative current uncertainty and an absolute noise floor to balance weighting across low- and high-overpotential regimes.

![Sequential preprocessing, two-stage optimization, statistical diagnostics, and synchronized multi-panel physical evaluation workflow implemented in TheHER.\label{fig:workflow}](figures/fig1_workflow.png){ width=95% }

Relying solely on goodness-of-fit statistics such as $R^2$ is often insufficient to validate microkinetic HER fits. Because of parameter correlations, local minima, and mathematical symmetries in the steady-state rate equations, distinct parameter sets can produce virtually identical polarization curves while implying physically distinct surface coverage behaviors (for example, swapping $\theta_H$ with $1 - \theta_H$) [@lasia2019]. To mitigate misinterpretation, TheHER couples its statistical fit reports (standard errors, correlation matrices, AIC/BIC, and boundary alerts) with a unified multi-panel dashboard displaying the fitted polarization curve, the $\theta_H(E)$ profile, the local rolling Tafel slope, and the optimized kinetic rate constants simultaneously, as illustrated in \autoref{fig:dashboard} for polycrystalline Pt in alkaline media [@kusaka2026].

![Synchronized multi-panel analysis output of TheHER applied to alkaline HER polarization data on polycrystalline Pt [@kusaka2026] fitted with the Volmer--Tafel model, showing the experimental and fitted polarization curve, potential-dependent hydrogen coverage ($\theta_H$ and $1 - \theta_H$), rolling Tafel slope (10-point moving window), and extracted kinetic rate constants.\label{fig:dashboard}](figures/fig2_dashboard_pt.png){ width=95% }

# Research impact statement

In electrocatalysis, polarization curve analysis is frequently reduced to reporting single-point overpotentials (e.g., $\eta_{10}$) or fitting linear Tafel slopes over arbitrarily chosen potential intervals. While _in situ_ spectroscopy and quantum-chemical calculations have become standard tools for investigating electrocatalytic interfaces, the mechanistic information encoded in DC polarization curves remains underutilized. **TheHER** lowers the barrier to rigorous microkinetic discretization of elementary HER steps, allowing polarization analysis to serve as a qualitative and quantitative tool, accessible for experimentalists and students. The kinetic implementation has been verified against published analytical benchmark sets [@lasia2019] and was used in the author's doctoral research to evaluate parameter sensitivity and identifiability across transition-metal carbide electrocatalysts for HER under different alkaline electrolyte conditions.

# AI usage disclosure

The core electrochemical models, kinetic formulations, fitting architecture, and scientific validation logic were designed and developed by the author. Generative AI tools (Google Gemini and GitHub Copilot) were used as development assistants for Django web-application scaffolding, code refactoring, debugging, automated test scaffolding, documentation formatting, and language refinement of the README and manuscript. All AI-assisted code and text were thoroughly reviewed, modified, and verified by the human author, who takes full responsibility for the scientific accuracy, originality, and integrity of the software and manuscript.

# References
