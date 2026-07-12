# 🔇 Acoustic Attenuator IL Predictor

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-1.21%2B-013243?logo=numpy)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/SciPy-1.7%2B-8CAAE6?logo=scipy)](https://scipy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen)]()

> **Analytical and computational prediction of Insertion Loss (IL) for industrial acoustic attenuators — Parallel Baffle Mufflers (PBM) and Radial Splitter Attenuators.**  
> Developed as part of an Internship at **SWA Consulting, Summer 2026**.

---

## 📖 Overview

Noise control is a critical challenge in industrial HVAC systems, gas turbine intakes, and large ventilation installations. This project provides Python-based tools to **predict** and **inversely design** acoustic attenuators using analytical acoustic theory, without needing expensive FEA or CFD software.

The work is based on **Munjal's eigenvalue formulation** (*Acoustics of Ducts and Mufflers*, 2nd Ed.) and the **Delany–Bazley / Mechel empirical models** for porous absorbing materials (glasswool, mineral wool).

### What this repo does

| Task | Description | Script |
| :--- | :--- | :--- |
| **Task 1a** | Compute IL of a given PBM at octave bands (fundamental mode, below cutoff) | `Final IL calculation code below cutoff freq.py` |
| **Task 1b** | Multi-modal root finding for higher frequencies (1000, 2000 Hz) | `Final IL calculation code above cutoff frequency.py` |
| **Task 2** | Inverse design — find baffle dimensions (h, d) for target IL spectrum | `Final_Finding_baffle_width_and_air_gap.py` |
| **Task 3** | IL prediction for radial splitter attenuator via numerical radial integration | `Final_IL_calculation_for_Radial_Attenuator.py` |

---

## 🧪 Physics Background

The Insertion Loss of a lined duct is governed by the **complex axial wave number** $k_z = \beta - j\alpha$, where $\alpha$ (Np/m) is the spatial attenuation constant. The IL over a duct length $L$ is:

$$\text{IL} = 8.686 \times \alpha_0 \times L \quad \text{(dB)}$$

The attenuation constant $\alpha_0$ is found by solving the **transcendental eigenvalue equation** (Munjal Eq. 1.168):

$$k_0 Z_w k_{yw} \cos(k_{y0} h) \sin(k_{yw} d) - k_w Z_0 k_{y0} \cos(k_{yw} d) \sin(k_{y0} h) = 0$$

Material properties $k_w$ and $Z_w$ of the glasswool are characterised via the **Delany–Bazley empirical model**, using only the material's flow resistivity $\sigma$ as input.

For a full theoretical derivation, see the full project report.

---

## 📂 Repository Structure

```text
acoustic-attenuator-IL/
│
├── Task1_IL_Calculation/
│   ├── Final IL calculation code below cutoff freq.py        # Fundamental mode solver (63–2000 Hz)
│   └── Final IL calculation code above cutoff frequency.py     # Multi-modal solver (1000, 2000 Hz)
│
├── Task2_Inverse_Design/
│   └── Final_Finding_baffle_width_and_air_gap.py        # Inverse design optimizer
│
├── Task3_Radial_Attenuator/
│   └── Final_IL_calculation_for_Radial_Attenuator.py  # Radial attenuator IL 
│
├── docs/
│   └── Full project report
│
└── README.md
