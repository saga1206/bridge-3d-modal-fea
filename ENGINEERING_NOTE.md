## 1. Assumptions
- Geometry: 30 m simply-supported twin-girder, 6 m girder spacing, 24 bays (dx = 1.25 m), 7 diaphragms at 5 m.
- Girder: A = 0.045 m², Iy = 0.012 m⁴ (vertical bending), Iz = 0.002 m⁴, J = 0.0005 m⁴. Cross-beam: A = 0.020 m², Iy = 0.003 m⁴.
- Material: steel, E = 200 GPa, G = E/2.6 (ν = 0.30), ρ = 7850 kg/m³.
- Deck: modelled as added mass only (2500 kg/m per girder, ≈ [slab width × thickness × density]); no deck stiffness or composite action.
- Supports: pin (ux, uy, uz, rx) at x = 0; roller (uy, uz, rx) at x = 30 m.
- Damping: Rayleigh, ζ = [value]% at modes 1 and 3.
- Static check load: [value] kN/m uniformly distributed.

## 2. Verification
| Check | FEA | Reference | Error |
|---|---|---|---|
| Mid-span deflection | 43.884 mm | 43.945 mm (Euler–Bernoulli) | 0.14% |
| f1 (1st vertical bending) | 1.5749 Hz | 1.5707 Hz (simply-supported beam formula) | 0.27% |
| MAC (FDD vs FEA, modes 1–3) | 0.97 / 0.72 / 1.00 | 1.00 | mode 2: [explain] |

Reference formulas neglect shear deformation and cross-beam stiffness; the small error shows these are minor for this geometry.
Synthetic measurements: FEA response to a 40 kN moving axle (10 m/s) + [noise level] noise, 10 sensors at [locations]. No real field data used.

## 3. Limitations
Beam/grillage elements only (no deck shell, no local effects or shear lag); linear geometry and material; no bearing flexibility, soil–abutment interaction or temperature effects; damage modelled as 30% loss of Iy, Iz, J in one 1.25 m element of one girder; frequency shifts alone detect but do not localize damage.