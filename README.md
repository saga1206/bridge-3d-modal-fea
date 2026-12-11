# 3D Bridge Structural Simulation & SHM Modal Validation (OpenSeesPy)

End-to-end 3D finite element structural modeling, mesh convergence verification, 3D modal extraction, and Structural Health Monitoring (SHM) damage-detection framework for a twin-girder bridge deck using **OpenSeesPy** and **SciPy**.

## Engineering Workflow
1. **3D Grillage FEA (`bridge_model.py`):** 30 m × 6 m twin-girder steel-concrete composite deck (`-ndm 3 -ndf 6`) with transverse cross-beams, pin-roller supports, and configurable local girder stiffness degradation.
2. **Analytical & Mesh Convergence Checks (`run_analysis.py`, `mesh_and_modes.py`):** Validates mid-span deflection against Euler-Bernoulli beam theory (`0.20%` error) and verifies convergence across `4` to `32` longitudinal bays.
3. **3D Mode Shapes & Sensor FFT Validation (`mesh_and_modes.py`, `run_analysis.py`):** Extracts bending and torsional eigenmodes and cross-validates noisy MEMS accelerometer FFT peaks against FEA natural frequencies.
4. **SHM Damage Sensitivity (`shm_damage_study.py`):** Simulates a 30% mid-span girder stiffness loss and quantifies modal frequency shifts in the FFT spectrum.

## Verification & Results
| Check | FEA Result | Analytical / Baseline | Deviation |
| :--- | :---: | :---: | :---: |
| Mid-span static deflection | `43.857 mm` | `43.945 mm` | `0.20%` |
| 1st vertical bending mode ($f_1$) | `1.5193 Hz` | `1.5155 Hz` | `0.25%` |

![Static Verification](static_verification.png)
![Mesh Convergence](mesh_convergence.png)
![3D Mode Shapes](mode_shapes_3d.png)
![FFT Modal Validation](fft_modal_validation.png)
![SHM Damage Detection](shm_damage_detection.png)

## Quickstart & Tests
```bash
pip install -r requirements.txt
python3 run_analysis.py && python3 mesh_and_modes.py && python3 shm_damage_study.py
pytest -v

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -v
```
