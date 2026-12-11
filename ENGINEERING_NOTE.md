# Engineering Calculation & Verification Note

## 1. Structural Idealization & Assumptions
- **Geometry & Discretization:** 30.0 m simply-supported twin-girder bridge (6.0 m transverse spacing), discretized into 24 longitudinal bays (`dx = 1.25 m`) with 7 transverse cross-beam diaphragms spaced every 5.0 m.
- **Boundary Conditions:** Idealized pin support at `x = 0` (`ux, uy, uz, rx` restrained) and roller support at `x = 30 m` (`uy, uz, rx` restrained).
- **Material & Damping:** Linear-elastic structural steel (`E = 200 GPa`, `nu = 0.30`) with tributary deck mass (`mu_total = 5926.3 kg/m`) and Rayleigh proportional damping anchored at Modes 1 and 3.

## 2. Verification Checks & Model Limits
- **Analytical & Mesh Convergence:** Static mid-span deflection matches Euler-Bernoulli theory within `0.15%`, and constant-mass mesh refinement (`6` to `30` bays) converges monotonically toward closed-form $f_1 = 1.5707\text{ Hz}$.
- **Experimental Calibration Readiness (MAC):** 10-channel Frequency Domain Decomposition (FDD) under moving axle + noisy sensor conditions recovers orthogonal 3D bending and torsional mode shapes (`MAC > 0.95` on diagonal).
- **Model Limitations:** Excludes elastomeric bearing flexibility, soil-abutment interaction, thermal stiffness drift, and nonlinear concrete cracking.
