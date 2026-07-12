# 🔇 Acoustic Attenuator IL Predictor
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-1.21%2B-013243?logo=numpy)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/SciPy-1.7%2B-8CAAE6?logo=scipy)](https://scipy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen)]()
> **Analytical and computational prediction of Insertion Loss (IL) for industrial acoustic attenuators — Parallel Baffle Mufflers (PBM) and Radial Splitter Attenuators.**
Developed as part of an Internship Research Project (IRP) at **SWA Consulting, Summer 2026**.
---
## 📖 Overview
Noise control is a critical challenge in industrial HVAC systems, gas turbine intakes, and large ventilation installations. This project provides Python-based tools to **predict** and **inversely design** acoustic attenuators using analytical acoustic theory, without needing expensive FEA or CFD software.
The work is based on **Munjal's eigenvalue formulation** (*Acoustics of Ducts and Mufflers*, 2nd Ed.) and the **Delany–Bazley / Mechel empirical models** for porous absorbing materials (glasswool, mineral wool).
### What this repo does
|
 Task 
|
 Description 
|
 Script 
|
|
------
|
-------------
|
--------
|
|
**
Task 1a
**
|
 Compute IL of a given PBM at octave bands (fundamental mode, below cutoff) 
|
`Task1_IL_Calculation/final_IL_below_cutoff.py`
|
|
**
Task 1b
**
|
 Multi-modal root finding for higher frequencies (1000, 2000 Hz) 
|
`Task1_IL_Calculation/multimodal_IL_higher_freq.py`
|
|
**
Task 2
**
|
 Inverse design — find baffle dimensions (h, d) for target IL spectrum 
|
`Task2_Inverse_Design/hit_and_trial_h_and_d.py`
|
|
**
Task 3
**
|
 IL prediction for radial splitter attenuator via numerical radial integration 
|
`Task3_Radial_Attenuator/approach1_textbook_radial_IL.py`
|
---
## 🧪 Physics Background
The Insertion Loss of a lined duct is governed by the **complex axial wave number** $k_z = \beta - j\alpha$, where $\alpha$ (Np/m) is the spatial attenuation constant. The IL over a duct length $L$ is:
$$\text{IL} = 8.686 \times \alpha_0 \times L \quad \text{(dB)}$$
The attenuation constant $\alpha_0$ is found by solving the **transcendental eigenvalue equation** (Munjal Eq. 1.168):
$$k_0 Z_w k_{yw} \cos(k_{y0} h) \sin(k_{yw} d) - k_w Z_0 k_{y0} \cos(k_{yw} d) \sin(k_{y0} h) = 0$$
Material properties $k_w$ and $Z_w$ of the glasswool are characterised via the **Delany–Bazley empirical model**, using only the material's flow resistivity $\sigma$ as input.
For a full theoretical derivation, see [`docs/IRP_Report_Sound_Attenuators.md`](docs/IRP_Report_Sound_Attenuators.md).
---
## 📂 Repository Structure
```
acoustic-attenuator-IL/
│
├── Task1_IL_Calculation/
│   ├── final_IL_below_cutoff.py          # Fundamental mode solver (63–2000 Hz)
│   └── multimodal_IL_higher_freq.py      # Multi-modal solver (1000, 2000 Hz)
│
├── Task2_Inverse_Design/
│   └── hit_and_trial_h_and_d.py          # Inverse design optimizer
│
├── Task3_Radial_Attenuator/
│   └── approach1_textbook_radial_IL.py   # Radial attenuator IL (Mechel + Simpson)
│
├── docs/
│   └── IRP_Report_Sound_Attenuators.md   # Full project report
│
├── requirements.txt
├── LICENSE
└── README.md
```
---
## ⚙️ Installation
### Prerequisites
- Python 3.8 or higher
- pip
### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/acoustic-attenuator-IL.git
cd acoustic-attenuator-IL
```
### 2. Install dependencies
```bash
pip install -r requirements.txt
```
**`requirements.txt`:**
```
numpy>=1.21
scipy>=1.7
```
No other dependencies are required.
---
## 🚀 Usage
### Task 1a — Compute IL for a Given PBM
Edit the parameters at the top of the script to match your attenuator:
```python
h = 0.0599      # Air gap half-width (m)
d = 0.0551      # Baffle half-thickness (m)
L = 1.233       # Flow length (m)
sigma = 17100   # Flow resistivity of glasswool (Rayls/m)
```
Then run:
```bash
python Task1_IL_Calculation/final_IL_below_cutoff.py
```
**Sample output:**
```
--- SOLVING FOR TRUE ALPHA_0 AND FINAL IL ---
[63 Hz]
  k0 = 1.154   A  = 226.190
  kw = 1.157 -0.008j   Zw = 411.9 -0.7j
  kz = 1.122 +0.086j
  --> alpha_0 = 0.0865 Np/m
  --> Final IL = 0.93 dB
[250 Hz]
  k0 = 4.580   A  = 57.000
  kw = 4.607 -0.071j   Zw = 412.5 -1.9j
  kz = 4.243 +0.784j
  --> alpha_0 = 0.7844 Np/m
  --> Final IL = 8.40 dB
```
---
### Task 1b — Multi-Modal Solver for Higher Frequencies
```bash
python Task1_IL_Calculation/multimodal_IL_higher_freq.py
```
Finds **all** propagating acoustic modes at 1000 Hz and 2000 Hz, then selects the least-attenuated (dominant) mode as the bottleneck IL.
**Sample output:**
```
[1000 Hz]
  Free-air k0 = 18.318
  All Propagating Modes Found:
    Mode 1: kz = 14.8963 +5.5409j  --> alpha = 5.5409 Np/m
    Mode 2: kz = 31.2148 +9.1203j  --> alpha = 9.1203 Np/m
  --> Selected Dominant Mode : Mode 1 (Smallest attenuation)
  --> Final IL for 1000 Hz  = 59.34 dB
```
---
### Task 2 — Inverse Design: Find h and d for Target IL
Edit the target IL dictionary to match your client specification:
```python
target_IL_data = {
    63:    6.0,
    125:  15.0,
    250:  22.0,
    500:  24.0,
    1000: 22.0,
    2000: 17.0,
}
```
Then run:
```bash
python Task2_Inverse_Design/hit_and_trial_h_and_d.py
```
**Sample output:**
```
--- STAGE 1: DETERMINING OPTIMAL NUMBER OF BAFFLES ---
Calculated Optimal Baffles (N) = 4
Geometric Constraint fixed at: h + d = 131.53 mm
--- STAGE 2: SOLVING FOR h AND d PER FREQUENCY ---
[  250.0 Hz] Target IL: 22.0 dB
             -> Found: h =  68.42 mm | d =  63.11 mm
             -> Achieved IL: 22.01 dB (Error: +0.01 dB)
```
---
### Task 3 — Radial Splitter Attenuator IL
Edit the geometry parameters to match your attenuator drawing:
```python
N_baffles = 12
t_inner   = 0.08      # Baffle thickness at inner radius (m)
t_outer   = 0.2927    # Baffle thickness at outer radius (m)
r_i       = 0.49435   # Inner radius (m)
r_o       = 1.156     # Outer radius (m)
E_sigma   = 20000     # Flow resistivity of mineral wool (Rayls/m)
```
Then run:
```bash
python Task3_Radial_Attenuator/approach1_textbook_radial_IL.py
```
**Sample output:**
```
Running bulk-reacting attenuation model...
--------------------------------------------------
Octave Band:   63 Hz  |  Dynamic IL:  1.24 dB
Octave Band:  125 Hz  |  Dynamic IL:  3.87 dB
Octave Band:  250 Hz  |  Dynamic IL:  9.11 dB
Octave Band:  500 Hz  |  Dynamic IL: 18.62 dB
Octave Band: 1000 Hz  |  Dynamic IL: 31.45 dB
Octave Band: 2000 Hz  |  Dynamic IL: 42.73 dB
Octave Band: 4000 Hz  |  Dynamic IL: 49.08 dB
Octave Band: 8000 Hz  |  Dynamic IL: 51.22 dB
--------------------------------------------------
```
---
## 🔢 Numerical Methods Used
|
 Problem 
|
 Method 
|
 Library 
|
|
---------
|
---------
|
---------
|
|
 Finding $k_z$ from transcendental equation 
|
 Grid search + Newton–Raphson 
|
`scipy.optimize.newton`
|
|
 Finding all higher-order mode roots 
|
 Local minimum filter + Newton–Raphson 
|
`scipy.ndimage.minimum_filter`
|
|
 Optimising baffle count $N$ 
|
 Bounded scalar minimisation (Brent's method) 
|
`scipy.optimize.minimize_scalar`
|
|
 Solving 2-variable complex eigenvalue 
|
 Real-valued 2-equation root finding 
|
`scipy.optimize.root`
|
|
 Integrating local attenuation over radius 
|
 Simpson's Rule 
|
`scipy.integrate.simpson`
|
---
## 📐 Key Equations
**Delany–Bazley (porous material characterisation):**
$$k_w = k_0 \left[(1 + 0.0978 A^{-0.700}) - j(0.189 A^{-0.618})\right], \qquad A = \frac{\sigma}{\rho_0 f}$$
**Piening's ray-tracing formula (above cutoff):**
$$\text{TL} = 1.5 \cdot \frac{1}{h} \cdot \alpha_\text{sab} \cdot L$$
**Mass law (casing flanking limit):**
$$\text{TL}_\text{casing} = 20\log_{10}(f \cdot m_s) - 47$$
**Radial IL integration:**
$$\text{IL}_\text{total} = \int_{r_i}^{r_o} D(r)\, dr, \qquad D(r) = 8.686 \cdot |\text{Im}(k_x(r))| \quad \text{(dB/m)}$$
---
## 📚 References
1. Munjal, M.L. — *Acoustics of Ducts and Mufflers*, 2nd Edition, Wiley, 2014.
2. Delany, M.E. and Bazley, E.N. — "Acoustical properties of fibrous absorbent materials", *Applied Acoustics*, Vol. 3, 1970.
3. Bies, D.A. and Hansen, C.H. — *Engineering Noise Control*, 4th Edition, Spon Press, 2009.
4. Kirby, R. — "Predicting the acoustic performance of rectangular splitter silencers", *Journal of Sound and Vibration*, 2007.
5. ASHRAE Handbook — HVAC Applications, Chapter on Sound and Vibration Control.
---
## 🏢 Organisation
**SWA Consulting** — Internship Research Project, Summer 2026
---
## 👤 Author
**Siddharth** — Engineering Intern, SWA Consulting 2026  
- GitHub: [@your-username](https://github.com/your-username)
---
## 📄 License
This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
---
> *For questions about the acoustic theory or numerical implementation, refer to the full report in [`docs/IRP_Report_Sound_Attenuators.md`](docs/IRP_Report_Sound_Attenuators.md).*
