# Engineering Calculation & Verification Note

## 1. Assumptions
- Geometry: 30 m simply-supported twin-girder bridge, 6 m girder spacing, 24 bays (dx = 1.25 m), 7 transverse diaphragms at 5 m spacing.
- Girder: A = 0.045 m², Iy = 0.012 m⁴ (vertical bending), Iz = 0.002 m⁴, J = 0.0005 m⁴. Cross-beam: A = 0.020 m², Iy = 0.003 m⁴, Iz = 0.001 m⁴, J = 0.0002 m⁴.
- Material: linear-elastic steel, E = 200 GPa, G = E/2.6 (ν = 0.30), ρ = 7850 kg/m³.
- Deck: modelled as added mass only (2500 kg/m per girder); no deck stiffness or composite action.
- Supports: pin (ux, uy, uz, rx) at x = 0; roller (uy, uz, rx) at x = 30 m.
- Static check load: 20 kN/m uniformly distributed (10 kN/m per girder), applied as nodal loads.
- Damping (dynamic studies): Rayleigh, 1% at modes 1 and 5 (moving-load study), 2% at modes 1 and 3 (SHM study).

## 2. Verification
| Check | FEA | Reference | Error |
|---|---|---|---|
| Mid-span deflection | 43.884 mm | 43.945 mm (Euler-Bernoulli) | 0.14% |
| f1 (1st vertical bending) | 1.5749 Hz | 1.5707 Hz (simply-supported beam formula) | 0.27% |
| MAC (FDD vs FEA, Modes 1, 2, 5) | 0.97 / 1.00 / 1.00 | 1.00 | - |

- Reference formulas neglect shear deformation and cross-beam stiffness; the small error shows these effects are minor for this geometry.
- Mesh convergence: constant-mass refinement from 6 to 30 bays converges toward the closed-form f1 = 1.5707 Hz.
- Mode identification: Mode 1 = 1st vertical bending (1.575 Hz), Mode 2 = 1st torsion (1.732 Hz), Mode 3 = lateral (1.997 Hz, not observable by vertical sensors, excluded from MAC), Mode 5 = 2nd vertical bending (6.300 Hz).
- Synthetic measurements: FEA response to a 40 kN axle moving at 10 m/s; 10 vertical accelerometers at x = 5, 10, 15, 20, 25 m on both girders; noise = 5% of the std of all channels (fixed seed). Simplified FDD: single record, 3-bin SVD, no windowing or averaging. No real field data used.

## 3. SHM damage study
- Damage: 30% loss of Iy, Iz and J in one 1.25 m element (bay 12) of one girder.
- Detection: Mode 1 shifts by -0.93%, Mode 4 by -0.11%.
- Localization: Mode 1 curvature change peaks at x = 15.0 m, inside the damaged element (15.0-16.25 m).

## 4. Limitations
- Beam/grillage elements only: no deck shell, no local effects or shear lag; linear geometry and material.
- No bearing flexibility, soil-abutment interaction or temperature effects.
- Localization uses noise-free FEA mode shapes at all nodes; with only 5 sensor stations per girder, localization from real data would be coarser.
- Measurements are synthetic; the workflow has not been tested on real field data.
