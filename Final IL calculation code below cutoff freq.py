import numpy as np
from scipy.optimize import newton

# Duct & Material Parameters
h = 0.0599      # Air gap half-width (m)
d = 0.0551      # Baffle half-thickness (m)
L = 1.233       # Flow length (m)
sigma = 17100   # Flow resistivity
rho0 = 1.2      # Air density
c0 = 343.0      # Speed of sound
Z0 = 411.6      # Characteristic impedance of air

frequencies = [63, 125, 250, 500, 1000, 2000]

print("SOLVING FOR TRUE ALPHA_0 AND FINAL IL")

for f in frequencies:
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

    # GRID SEARCH FOR PERFECT INITIAL GUESS
    beta_range = np.linspace(k0 * 0.1, k0 * 1.5, 200)
    alpha_range = np.linspace(0.1, 15.0, 200)
    B, AL = np.meshgrid(beta_range, alpha_range)
    KZ_grid = B - 1j * AL
    
    res_grid = np.abs(residual(KZ_grid))
    min_idx = np.unravel_index(np.argmin(res_grid), res_grid.shape)
    best_guess = KZ_grid[min_idx]

    try:
        kz_sol = newton(residual, best_guess, maxiter=2000, tol=1e-8)
        # We take the absolute value of the imaginary part to get the physical decay
        alpha = np.abs(np.imag(kz_sol)) 
        
        # Calculate the final Insertion Loss (IL) using the flow length (L)
        IL = 8.686 * alpha * L
        
        print(f"[{f} Hz]")
        print(f"  k0 = {k0:.3f}")
        print(f"  A  = {A:.3f}")
        print(f"  kw = {kw.real:.3f} {kw.imag:+.3f}j")
        print(f"  Zw = {Zw.real:.1f} {Zw.imag:+.1f}j")
        print(f"  kz = {kz_sol.real:.3f} {kz_sol.imag:+.3f}j")
        print(f"  --> alpha_0 = {alpha:.4f} Np/m")
        print(f"  --> Final IL = {IL:.2f} dB\n")
        
    except Exception as e:
        print(f"[{f} Hz] Solver failed: {e}\n")