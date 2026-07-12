import numpy as np
from scipy.optimize import root
from scipy.integrate import simpson

# USER INPUTS
E_sigma = 20000     # Flow resistivity (E) 
N_baffles = 12       
t_inner = 0.08      # Baffle thickness at inner radius (m) 
t_outer = 0.2927    # Baffle thickness at outer radius (m) 

r_i = 0.49435       # Inner radius (m)
r_o = 1.156         # Outer radius (m)
rho_0 = 1.2         # Density of air (kg/m^3)
c_0 = 343.0         # Speed of sound (m/s)
Y_0 = rho_0 * c_0   # Characteristic impedance of air

frequencies = np.array([63, 125, 250, 500, 1000, 2000, 4000, 8000])


# GEOMETRY FUNCTIONS

def baffle_thickness(r):
    return t_inner + ((t_outer - t_inner) / (r_o - r_i)) * (r - r_i)

def airway_gap(r):
    return (2 * np.pi * r - N_baffles * baffle_thickness(r)) / N_baffles


# MECHEL'S MODIFICATION 

def mechel_properties(f, E):
    lam = c_0 / f
    A = (E * lam) / (rho_0 * c_0)
    k_0 = 2 * np.pi * f / c_0
    
    if A < 60:
        Y_w_ratio = 1 + 0.0485 * (A**0.754) - 1j * 0.087 * (A**0.73)
        k_w_ratio = -1j * 0.189 * (A**0.6185) + 1 + 0.0978 * (A**0.6929)
    else:
        denom = np.sqrt(-1.466 + 1j * 0.212 * A)
        Y_w_ratio = (0.5 * A / np.pi + 1j * 1.4) / denom
        k_w_ratio = denom
        
    Y_w = Y_w_ratio * rho_0 * c_0
    k_w = k_w_ratio * k_0
    return Y_w, k_w


# EIGENVALUE SOLVER 

def solve_kx(h_half, d, Y_w, k_w, k_0):
    def objective(kx_complex):
        kx = kx_complex[0] + 1j * kx_complex[1]
        
        # Calculate transverse wave numbers
        k_y0 = np.sqrt(k_0**2 - kx**2)
        k_yw = np.sqrt(k_w**2 - kx**2)
        
        # k0*Y0*kyw*tan(kyw*d) + kw*Yw*ky0*tan(ky0*h) = 0
        term1 = k_0 * Y_0 * k_yw * np.tan(k_yw * d)
        term2 = k_w * Y_w * k_y0 * np.tan(k_y0 * h_half)
        res = term1 + term2
        
        return [res.real, res.imag]
    
    # Initial guess: Phase speed slightly slower than air, with some attenuation
    initial_guess = [k_0 * 1.05, -0.1]
    solution = root(objective, initial_guess)
    
    kx_root = solution.x[0] + 1j * solution.x[1]
    return kx_root


# MAIN INTEGRATION LOOP
# Discretize radial domain
r_nodes = np.linspace(r_i, r_o, 100)
IL_results = []

print("Running attenuation model")
print("-" * 50)

for f in frequencies:
    k_0 = 2 * np.pi * f / c_0
    Y_w, k_w = mechel_properties(f, E_sigma)
    
    attenuation_array = []
    
    for r in r_nodes:
        t_r = baffle_thickness(r)
        h_gap = airway_gap(r)
        
        d = t_r / 2.0           # Backing depth (half baffle thickness)
        h_half = h_gap / 2.0    # Half-width of airway
        
        # Solve for axial wave number k_x at this local radius
        k_x = solve_kx(h_half, d, Y_w, k_w, k_0)
        
        # Ensure correct sign convention for decay
        if np.imag(k_x) > 0:
            k_x = np.real(k_x) - 1j * np.imag(k_x)
            
        # Attenuation in dB/m: 8.686 * Im(kx)
        D_r = -8.686 * np.imag(k_x)
        attenuation_array.append(D_r)
    
    # Integrate local attenuation over the radius
    total_IL = simpson(y=attenuation_array, x=r_nodes)
    IL_results.append(total_IL)
    
    print(f"Octave Band: {f:4d} Hz  |  Dynamic IL: {total_IL:5.2f} dB")

print("-" * 50)