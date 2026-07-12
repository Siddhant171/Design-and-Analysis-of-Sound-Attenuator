import numpy as np
from scipy.optimize import minimize_scalar, newton

# Duct & Material Parameters
L = 1.335          # Depth of the duct (flow length) in meters
W = 1.0522         # Width of the duct in meters
H = 1.233          # Height of the duct in meter

sigma = 17100      # Flow resistivity
rho0 = 1.2         # Air density
c0 = 343.0         # Speed of sound
Z0 = 411.6         # Characteristic impedance of air

# Target IL Data 
target_IL_data = {
    31.5:  3.0,
    63:    6.0,   
    125:  15.0,  
    250:  22.0, 
    500:  24.0, 
    1000: 22.0,
    2000: 17.0,
    4000: 14.0,
    8000: 13.0
}

# Core Solver for IL
def calculate_IL(h, d, f):
    k0 = 2 * np.pi * f / c0
    A = sigma / (rho0 * f)

    # Delany-Bazley Equations (Munjal formulation)
    kw = k0 * ((1 + 0.0978 * A**-0.6929) - 1j * (0.189 * A**-0.6185))
    Zw = Z0 * ((1 + 0.0485 * A**-0.754) - 1j * (0.087 * A**-0.730))

    def residual(kz):
        kz = np.asarray(kz, dtype=complex)
        ky0 = np.sqrt(k0**2 - kz**2)
        kyw = np.sqrt(kw**2 - kz**2)
        
        # Munjal Eq 1.168
        term1 = k0 * Zw * kyw * np.cos(ky0 * h) * np.sin(kyw * d)
        term2 = kw * Z0 * ky0 * np.cos(kyw * d) * np.sin(ky0 * h)
        return term1 - term2

    # Grid search for initial guess to keep Newton solver stable
    # Bounds widened slightly to accommodate 31.5 Hz behavior
    beta_range = np.linspace(k0 * 0.1, k0 * 2.0, 60)
    alpha_range = np.linspace(0.01, 20.0, 60)
    B, AL = np.meshgrid(beta_range, alpha_range)
    KZ_grid = B - 1j * AL
    
    res_grid = np.abs(residual(KZ_grid))
    min_idx = np.unravel_index(np.argmin(res_grid), res_grid.shape)
    best_guess = KZ_grid[min_idx]

    try:
        kz_sol = newton(residual, best_guess, maxiter=1000, tol=1e-6)
        alpha_0 = np.abs(np.imag(kz_sol))
        return 8.68 * alpha_0 * L
    except RuntimeError:
        return 1e6  # Large penalty if the solver fails for a specific geometry

# ==============================================================================
# STAGE 1: CALCULATE TOTAL NUMBER OF BAFFLES REQUIRED
# ==============================================================================
print("STAGE 1: DETERMINING OPTIMAL NUMBER OF BAFFLES")

best_N = 1
lowest_global_error = float('inf')

# Iterate through physically possible numbers of baffles (1 to 12)
for N in range(1, 13):
    # W = N * (2h + 2d) --> h + d = W / (2N)
    half_pitch_test = W / (2 * N)
    
    def objective_N(h_guess):
        d_guess = half_pitch_test - h_guess
        total_err = 0
        for f, target_il in target_IL_data.items():
            calc_il = calculate_IL(h_guess, d_guess, f)
            total_err += (calc_il - target_il)**2
        return total_err

    # Find the best h for this specific N
    res_N = minimize_scalar(objective_N, bounds=(0.001, half_pitch_test - 0.001), method='bounded')
    
    if res_N.success and res_N.fun < lowest_global_error:
        lowest_global_error = res_N.fun
        best_N = N

# Lock in the optimal constraints
HALF_PITCH = W / (2 * best_N)
print(f"Calculated Optimal Baffles (N) = {best_N}")
print(f"Geometric Constraint fixed at: h + d = {HALF_PITCH*1000:.2f} mm\n")


# ==============================================================================
# STAGE 2: PER-FREQUENCY HIT AND TRIAL
# ==============================================================================
print("STAGE 2: SOLVING FOR h AND d PER FREQUENCY")

for f, target_il in target_IL_data.items():
    
    # Objective: Minimize difference between calculated IL and target IL for THIS frequency
    def objective_freq(h_guess):
        d_guess = HALF_PITCH - h_guess
        calc_il = calculate_IL(h_guess, d_guess, f)
        return abs(calc_il - target_il)
        
    # Bounded hit and trial search for h
    res = minimize_scalar(objective_freq, bounds=(0.001, HALF_PITCH - 0.001), method='bounded')
    
    if res.success:
        h_opt = res.x
        d_opt = HALF_PITCH - h_opt
        achieved_il = calculate_IL(h_opt, d_opt, f)
        error = achieved_il - target_il
        
        print(f"[{f:6.1f} Hz] Target IL: {target_il:4.1f} dB")
        print(f"             -> Found: h = {h_opt*1000:6.2f} mm | d = {d_opt*1000:6.2f} mm")
        print(f"             -> Achieved IL: {achieved_il:5.2f} dB (Error: {error:+.2f} dB)\n")
    else:
        print(f"[{f:6.1f} Hz] Solver failed to converge.\n")
