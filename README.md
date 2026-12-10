# 3D Bridge Structural Simulation & Modal Vibration Validation (OpenSeesPy)

3D finite element structural model and dynamic vibration analysis for a simply-supported twin-girder bridge deck using **OpenSeesPy** and **SciPy**.

## Workflow & Verification
1. **3D Grillage FEA (`bridge_model.py`):** 30 m × 6 m twin-girder steel-concrete composite deck (`-ndm 3 -ndf 6`) with transverse cross-beams and pin-roller supports.
2. **Static Analytical Check (`run_analysis.py`):** Validates mid-span deflection against Euler-Bernoulli beam theory.
3. **3D Modal & FFT Validation:** Extracts natural frequencies ($f_1 \dots f_6$) and validates simulated noisy accelerometer FFT peaks against FEA eigenfrequencies.

![Static Verification](static_verification.png)
![FFT Modal Validation](fft_modal_validation.png)

## Assumptions & Reference
- Linear-elastic material behavior, idealized pin-roller supports, and 2% Rayleigh damping.
- Inspired by [MTalebi/Moving-Load-OpenSees](https://github.com/MTalebi/Moving-Load-OpenSees) (MIT License).
