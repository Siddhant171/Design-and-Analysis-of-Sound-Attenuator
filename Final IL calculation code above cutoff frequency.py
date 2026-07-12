import numpy as np
from scipy.optimize import newton
from scipy.ndimage import minimum_filter

# 1. SYSTEM & MATERIAL PARAMETERS
h = 0.0599      # Air gap half-width (m)
d = 0.0551      # Baffle half-thickness (m)
L = 1.335       # Flow length (m)
sigma = 17100   # Flow resistivity of lining
rho0 = 1.2      # Air density (kg/m^3)
c0 = 343.0      # Speed of sound in air (m/s)
Z0 = rho0 * c0  # Characteristic impedance of air (~411.6)

frequencies = [1000, 2000]

print("MULTI-MODAL ROOT FINDING (ALL ROOTS)")

for f in frequencies:
    # Step 1: Characterize the Acoustic Lining (Delany-Bazley)
    k0 = 2 * np.pi * f / c0
    A = sigma / (rho0 * f)

    kw = k0 * ((1 + 0.0978 * A**-0.6929) - 1j * (0.189 * A**-0.6185))
    Zw = Z0 * ((1 + 0.0485 * A**-0.754) - 1j * (0.087 * A**-0.730))

    # Step 2: Transcendental Boundary Condition Equation
    def residual(kz):
        kz = np.asarray(kz, dtype=complex)
        ky0 = np.sqrt(k0**2 - kz**2)
        kyw = np.sqrt(kw**2 - kz**2)
        
        # Munjal formulas
        term1 = Z0 * k0 * kyw * np.cos(ky0 * h) * np.sin(kyw * d)
        term2 = Zw * kw * ky0 * np.cos(kyw * d) * np.sin(ky0 * h)
        return term1 + term2

    # Step 3: Complex Grid Search for all modes
    # We expand the grid significantly to catch higher-order bouncing modes
    beta_range = np.linspace(k0 * 0.01, k0 * 1.5, 400)
    alpha_range = np.linspace(0.01, 30.0, 400) 
    B, AL = np.meshgrid(beta_range, alpha_range)
    KZ_grid = B - 1j * AL
    
    res_grid = np.abs(residual(KZ_grid))
    
    # Use a minimum filter to find ALL local valleys (valleys = approximate roots)
    local_min = (minimum_filter(res_grid, size=5) == res_grid)
    min_indices = np.argwhere(local_min)
    
    valid_roots = []
    
    # Step 4: Polish Each Root with Newton-Raphson
    for idx in min_indices:
        guess = KZ_grid[idx[0], idx[1]]
        try:
            kz_sol = newton(residual, guess, maxiter=1000, tol=1e-8)
            alpha_sol = np.abs(np.imag(kz_sol))
            beta_sol = np.real(kz_sol)
            
            # Keep only physical roots (must decay and propagate forward)
            if alpha_sol >= 0 and beta_sol >= 0:
                # Filter out duplicate roots (Newton solver might converge to the same root twice)
                is_duplicate = False
                for existing_root in valid_roots:
                    if np.abs(kz_sol - existing_root) < 1e-3:
                        is_duplicate = True
                        break
                
                # Double-check that it is a true mathematical zero
                if not is_duplicate and np.abs(residual(kz_sol)) < 1e-4:
                    valid_roots.append(kz_sol)
        except:
            pass # Solver failed for this specific guess, skip it

    print(f"\n[{f} Hz]")
    if not valid_roots:
        print("  Solver failed to find physical roots.")
        continue

    # Step 5: Sort Roots and Select the Bottleneck
    # Sort all found roots by their attenuation (alpha, the imaginary part)
    valid_roots.sort(key=lambda r: np.abs(np.imag(r)))
    
    print(f"  Free-air k0 = {k0:.3f}")
    print("  All Propagating Modes Found:")
    for i, root in enumerate(valid_roots):
        alpha_val = np.abs(np.imag(root))
        print(f"    Mode {i+1}: kz = {root.real:.4f} {root.imag:+.4f}j  --> alpha = {alpha_val:.4f} Np/m")

    # The dominant mode surviving at the end of the duct is the one with the SMALLEST alpha
    dominant_kz = valid_roots[0]
    alpha_0 = np.abs(np.imag(dominant_kz))
    
    # Calculate IL using length L = 1.335
    IL_theory = 8.686 * alpha_0 * L
    
    print(f"\n  --> Selected Dominant Mode : Mode 1 (Smallest attenuation)")
    print(f"  --> Final IL for {f} Hz    = {IL_theory:.2f} dB")