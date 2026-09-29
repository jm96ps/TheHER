---
title: 'TheHER: An open-source web application for kinetic analysis of the hydrogen evolution reaction'
tags:
  - Python
  - electrochemistry
  - electrocatalysis
  - hydrogen evolution reaction
  - kinetics
  - curve fitting
authors:
  - name: James Mario Portela e Silva
    orcid: 0000-0002-3271-1478
    affiliation: 1
  - name: Edson Antonio Ticianalli
    orcid: 0000-0003-3432-279
    affiliation: 1
  - name:Alan Massayuki Perdízio Sakita
    orcid: 0000-0001-6992-9334
    affiliation: 1
  - name: Amanda C. Garcia
    orcid: 0000-0002-0242-9244
    affiliation: 2
  
affiliations:
 - name: Instituto de Química de São Carlos / Universidade de São Paulo, Brazil
   index: 1
  - name:  Van 't Hoff Institute for Molecular Sciences / University of Amsterdam, Netherlands
   index: 2
date: 29 September 2026
bibliography: paper.bib
---
# Summary

TheHER is an open-source web application designed to process hydrogen evolution reaction (HER) data to extract fundamental kinetic information. With just a few clicks, it delivers a comprehensive bundle of information from HER measurements, providing a general view of the reaction pathway. It accomplishes this by fitting polarization curves using the formalisms of well-established HER reaction mechanisms to determine the chemical kinetic rate constants. To evaluate the quality of the fit, in addition to statistical metrics, TheHER simultaneously plots the polarization fitting curves alongside the hydrogen coverage ($\theta_H$) versus potential and the rolling Tafel slope versus potential. This integrated view allows for simultaneous analysis of the fitted parameters and their derived dependent functions. It is aimed not only at experimental researchers seeking deep kinetic analysis of HER systems but also serves as a valuable educational tool in electrochemistry and related academic courses.

# Statement of need

TheHER fills a unique niche that currently lacks a dedicated, accessible application. Most existing alternatives consist of fragmented scripts, code snippets, or plugins restricted to paid, proprietary software like OriginLab and MATLAB. In contrast, TheHER offers several distinguishing features:
- Open-source and developed in Python, leveraging extensively tested libraries;
- High control over physical-chemical and electrochemical parameters, such as ohmic drop, electrolyte pH, temperature, and reference electrode potential;
- Determination of kinetic rate constants and symmetry coefficients, allowing users to easily set initial parameter values, bounds, and specific mechanistic models;
- Real-time plotting of the $\theta_{H}$ profile and rolling Tafel slopes as a function of the applied potential;
- Presentation of a comprehensive overview of the fitting results through three interconnected graphs alongside detailed statistical parameters (e.g., chi-square ($\chi^2$), reduced chi-square ($\chi_v^2$), R-squared, and the Akaike (AIC) and Bayesian (BIC) information criteria).

# State of the field

This software presents a valuable addition to existing electrochemical analysis tools. Currently, open-source tools typically fall into three main categories: specialized Graphical User Interfaces (GUIs) focused on electrochemical impedance spectroscopy (e.g., DearEIS and Elchemea Analytical), Python libraries (e.g., MADAP and ElectroKitty) that require programming expertise, and macros/plugins designed for proprietary software (e.g., Taffit). 

TheHER addresses a critical gap by providing a zero-code, web-based platform exclusively dedicated to the non-linear kinetic fitting of HER polarization curves. By integrating multi-step kinetic modeling (Volmer-Heyrovsky-Tafel) with real-time visualization of surface coverage and rolling Tafel slopes, TheHER makes advanced kinetic analysis immediately accessible to experimentalists and students without requiring local software installation or coding proficiency. Additionally, power users can import TheHER as a standard Python package, gaining direct access to its modeling, fitting, and plotting functions for custom workflows.

| Existing Alternative | Focus Area | Interface / Accessibility | Why you couldn't just contribute to it? (Justification for building TheHER) |
| :--- | :--- | :--- | :--- |
| **DearEIS** | EIS (Impedance) Fitting & Equivalent Circuits | Desktop GUI & Python API | DearEIS is strictly focused on **Impedance Spectroscopy (AC techniques)**. TheHER is focused on **Polarization Curves (DC techniques)** and specific HER kinetic mechanisms (Volmer-Heyrovsky-Tafel). Adding full LSV kinetic fitting to DearEIS would be out of scope for their project. @yrjanaDearEIS2022 |
| **ElectroKitty** | HER/OER Kinetic Mechanism Modeling | Python Package (Requires Coding) | While ElectroKitty models HER kinetics, it requires the user to write Python code. TheHER was built to provide a **zero-code, point-and-click web interface**, making it accessible to students and experimentalists with no programming background. @vodebelectrokitty2025 |
| **MADAP** | General Electrochemical Voltammetry & EIS | Desktop GUI and Python Package (Requires Coding) | MADAP is a broad tool for generic voltammetry and EIS. TheHER is highly specialized: it simultaneously calculates surface hydrogen coverage ($\theta_H$) and rolling Tafel slopes alongside the fit, which is a niche workflow that wouldn't fit neatly into a general-purpose library. @rahmanianmodular2023 |
| **impedance.py** | EIS Analysis | Python Package (Requires Coding) | Completely out of scope. It handles EIS equivalent circuits, not DC polarization curve fitting. @murbachimpedancepy2020 |
| **Taffit** | Tafel Data Fitting | Excel Macro (Requires Microsoft Excel & Solver) | Taffit is a great tool for objective Tafel fitting, but it is restricted to the Microsoft Excel ecosystem and requires enabling VBA macros. TheHER is a completely independent **web application** and additionally solves non-linear kinetic equations for full multi-step mechanisms (Volmer-Heyrovsky-Tafel). @codutotaffit2025 |

# Software design

For robust non-linear data analysis of electrochemical reaction rates, we selected the **LMFIT** Python library to create an algorithm capable of fitting experimental polarization curve data to models based on HER mechanisms. The fitting algorithm was designed sequentially, as illustrated in Figure 1. The initial stage involves selecting the best starting parameter candidates using either a multiple-start method (the default) or a global search algorithm (e.g., differential evolution). Subsequently, precise data refinement is carried out via a local optimization method. The default local fitting algorithm is the non-linear least squares using Trust-Region Reflective, which suits bound-constrained problems. Users can also opt for other methods such as Levenberg-Marquardt, Powell, or Nelder-Mead. Moreover, advanced fitting options allow the user to adjust the number of local starts, define relative current uncertainty and current noise cut-off, and choose among various loss functions (with the Smooth L1 Loss function as the default).

Once the fitting process is complete, the next step involves analyzing the results in terms of fitted parameters and statistical metrics. However, relying solely on fitted parameter values and statistical tables is insufficient to efficiently validate the results. Due to the existence of multiple local minima, the same set of values for rate constants could represent different physical patterns of hydrogen coverage. Because of the interrelation between kinetic parameters, their values can sometimes be mathematically interchangeable (**see Figure X**). Consequently, they can yield identical overall current values while presenting physically distinct behaviors (e.g., swapping $\theta_H$ with $1 - \theta_H$). To ensure a proper evaluation of the fit, the analysis must be coupled with interdependent variables derived from the fitted rate constants—namely, the potential-dependent surface hydrogen coverage ($\theta_H$) and the rolling Tafel slope. To address this, we implemented a unified, multi-panel interface that simultaneously displays three graphs: the fitted polarization curve, the hydrogen coverage profile, and the Tafel slope, alongside the fitted parameters and statistical metrics. This design enables a highly intuitive, visual analysis, making complex kinetic parameter fitting accessible to researchers and students alike.

```text
Searching global or multiple initializations
        ↓
Selection of the best candidates for parameters
        ↓
Local refinement with Least Squares or others
        ↓
Analyze of residues, correlations, and parameters on boundaries

```
# Research impact statement

Currently in electrocatalysis, even fundamental studies often reduce the analysis of polarization curves to a mere 'speedometer' of reaction rates—extracting only basic overpotentials or linear Tafel slopes. As advanced _in situ_ spectroscopic techniques and quantum chemical calculations become the standard for understanding electrodic materials, the rich kinetic data within polarization curves is frequently underestimated. **TheHER** bridges this gap by facilitating the discretization of individual Hydrogen Evolution Reaction (HER) steps through robust, non-linear kinetic modeling. By making fundamental kinetic discretization accessible and intuitive, TheHER elevates traditional polarization analysis so it can act as a powerful auxiliary tool alongside modern spectroscopic and theoretical techniques, ultimately boosting the discovery and characterization of advanced materials for hydrogen production.
# AI usage disclosure 

The core algorithm, including the hydrogen evolution model, fitting and plotting one was entirely developed by the author. Meanwhile, the implementation of web app was developed with the assistance of Generative Google Gemini, and GitHub Copilot. These tools were utilized initial code generation, refactoring, debugging, the structuring of documentation, and test scaffolding. The authors affirm that they take full responsibility for the accuracy, originality, and ethical/legal standards of all submitted materials. All AI-generated content (both code and text) has been thoroughly reviewed, modified, and validated by human team members who made all primary architectural and design decisions.
