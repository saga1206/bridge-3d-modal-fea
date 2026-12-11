"""Damage LOCALIZATION via mode-shape curvature change (vertical bending, Mode 1).
Uses FEA eigenvectors (noise-free) of healthy vs damaged bridge, damage = 30% loss in bay 12 of girder 0."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openseespy.opensees as ops
from bridge_model import build_3d_bridge


def girder_shape(damage_ratio, mode=1, girder=0):
    meta = build_3d_bridge(n_bays=24, damage_bay=12, damage_ratio=damage_ratio)
    ops.eigen(6)
    nodes = [meta["node_map"][(i, girder)] for i in range(meta["n_bays"] + 1)]
    phi = np.array([ops.nodeEigenvector(n, mode, 3) for n in nodes])
    phi = phi / np.max(np.abs(phi))
    if phi[12] < 0:
        phi = -phi                      # fix sign ambiguity
    return phi, meta["dx"]


def curvature(phi, dx):
    return (phi[2:] - 2.0 * phi[1:-1] + phi[:-2]) / dx**2   # central difference, nodes 1..n-1


if __name__ == "__main__":
    ph, dx = girder_shape(0.0)
    pd, _ = girder_shape(0.30)
    dk = np.abs(curvature(pd, dx) - curvature(ph, dx))
    x = np.arange(1, len(ph) - 1) * dx
    i_max = int(np.argmax(dk))
    print(f"Max curvature change at x = {x[i_max]:.2f} m (damaged element spans x = 15.00-16.25 m)")

    plt.figure(figsize=(8, 3.8))
    plt.bar(x, dk, width=dx * 0.8, color="tab:red")
    plt.axvspan(15.0, 16.25, color="gold", alpha=0.35, label="Damaged element (30% stiffness loss)")
    plt.xlabel("Position along girder (m)"); plt.ylabel("|Δ curvature| (Mode 1)")
    plt.title("Damage Localization: Mode-Shape Curvature Change")
    plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("shm_localization.png", dpi=200); plt.close()