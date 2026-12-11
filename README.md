# 3D Bridge Structural Simulation & SHM Modal Validation (OpenSeesPy)

End-to-end 3D finite element structural modeling, constant-mass mesh convergence, 10-sensor Operational Modal Analysis (MAC), and Structural Health Monitoring (SHM) damage-detection framework for a twin-girder bridge deck using **OpenSeesPy** and **SciPy**.

## Engineering Workflow
1. **3D Grillage FEA (`bridge_model.py`):** 30 m × 6 m twin-girder bridge (`-ndm 3 -ndf 6`, 24 bays) with 7 transverse cross-beam diaphragms at fixed 5 m spacing, pin-roller supports, and configurable local girder stiffness degradation.
2. **Analytical & Mesh Convergence Checks (`run_analysis.py`, `mesh_and_modes.py`):** Validates static deflection (`0.14%` error) and constant-mass mesh convergence (`6` to `30` bays) against closed-form Euler-Bernoulli theory. See [`ENGINEERING_NOTE.md`](ENGINEERING_NOTE.md) for full assumptions and limits.
3. **Moving Load & 10-Sensor MAC Validation (`mac_and_moving_load.py`):** Simulates a moving `40 kN` axle (`10 m/s`) and cross-validates 10-channel Frequency Domain Decomposition (FDD) mode shapes against FEA eigenvectors via the Modal Assurance Criterion (MAC).
4. **SHM Damage Detection & Localization (`shm_damage_study.py`, `shm_localization.py`):** 30% mid-span girder stiffness loss shifts Mode 1 by `-0.93%` and Mode 4 by `-0.11%` (detection); mode-shape curvature change of Mode 1 peaks at x = 15.0 m, inside the damaged element (localization, FEA mode shapes, noise-free).

## Verification & Results
| Check | FEA Result | Analytical / Target | Status |
| :--- | :---: | :---: | :---: |
| Mid-span static deflection | `43.884 mm` | `43.945 mm` | `0.14%` error |
| 1st vertical bending mode ($f_1$) | `1.5749 Hz` | `1.5707 Hz` | `0.27%` error |
| 10-Sensor FDD vs. FEA MAC (Modes 1, 2, 5) | `0.97, 1.00, 1.00` | `1.00` ideal | Match (5% noise) |

![Static Verification](static_verification.png)
![Mesh Convergence](mesh_convergence.png)
![3D Mode Shapes](mode_shapes_3d.png)
![Moving Load and MAC](moving_load_and_mac.png)
![FFT Modal Validation](fft_modal_validation.png)
![SHM Damage Detection](shm_damage_detection.png)

## Quickstart & Automated Tests
```bash
pip install -r requirements.txt
python3 run_analysis.py && python3 mesh_and_modes.py && python3 mac_and_moving_load.py && python3 shm_damage_study.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -v

```
