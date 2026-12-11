import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.fft import rfft, rfftfreq
import openseespy.opensees as ops
from bridge_model import build_3d_bridge


def run_moving_load_and_mac():
    meta = build_3d_bridge(n_bays=24)
    span, dx, n_bays, node_map = meta["span"], meta["dx"], meta["n_bays"], meta["node_map"]
    omegas = [math.sqrt(ev) for ev in ops.eigen(6)]
    freqs = [w / (2.0 * math.pi) for w in omegas]
    target_modes = [1, 3, 5]
    sensors = [node_map[(i, g)] for g in (0, 1) for i in (4, 8, 12, 16, 20)]
    phis = [np.array([ops.nodeEigenvector(nd, m, 3) for nd in sensors]) for m in target_modes]
    w1, w5 = omegas[0], omegas[4]
    ops.rayleigh(0.01 * (2*w1*w5)/(w1+w5), 0.01 * 2/(w1+w5), 0.0, 0.0)
    ops.timeSeries("Constant", 1)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
    ops.integrator("Newmark", 0.5, 0.25); ops.algorithm("Linear"); ops.analysis("Transient")

    dt, n_steps = 0.005, 3000
    t_arr = np.arange(1, n_steps + 1) * dt
    disp_mid = np.zeros(n_steps)
    acc_mat = np.zeros((len(sensors), n_steps))
    for s in range(n_steps):
        if s > 0:
            ops.remove("loadPattern", 2)
        x_veh = 10.0 * (s * dt)
        if x_veh <= span or s < 12:
            ops.pattern("Plain", 2, 1)
            if x_veh <= span:
                idx = min(int(x_veh // dx), n_bays - 1)
                xi = (x_veh - idx * dx) / dx
                ops.load(node_map[(idx, 0)], 0.0, 0.0, -40000.0 * (1.0 - xi), 0.0, 0.0, 0.0)
                ops.load(node_map[(idx + 1, 0)], 0.0, 0.0, -40000.0 * xi, 0.0, 0.0, 0.0)
            if s < 12:
                ops.load(node_map[(6, 0)], 0.0, 0.0, -60000.0, 0.0, 0.0, 0.0)
                ops.load(node_map[(18, 1)], 0.0, 0.0, 45000.0, 0.0, 0.0, 0.0)
        ops.analyze(1, dt)
        disp_mid[s] = ops.nodeDisp(node_map[(12, 0)], 3) * 1000.0
        for k, nd in enumerate(sensors):
            acc_mat[k, s] = ops.nodeAccel(nd, 3)
    rng = np.random.default_rng(42)
    acc_noisy = acc_mat + rng.normal(0.0, 0.08 * np.std(acc_mat), size=acc_mat.shape)
    win = np.hanning(n_steps)
    sig = (acc_noisy - acc_noisy.mean(axis=1, keepdims=True)) * win
    Y, xf = rfft(sig, axis=1), rfftfreq(n_steps, dt)

    psis = []
    for m in target_modes:
        k0 = int(np.argmin(np.abs(xf - freqs[m - 1])))
        G = sum(np.outer(Y[:, j], Y[:, j].conj()) for j in range(max(1, k0 - 1), min(len(xf), k0 + 2)))
        u, _, _ = np.linalg.svd(G)
        psis.append(np.real(u[:, 0]))

    mac = np.zeros((3, 3))
    for a in range(3):
        for b in range(3):
            mac[a, b] = abs(np.dot(phis[a], psis[b]))**2 / (np.dot(phis[a], phis[a]) * np.dot(psis[b], psis[b]))
    print("MAC Diagonal (1st Bend, 1st Torsion, 2nd Bend):", [round(float(mac[i, i]), 4) for i in range(3)])

    fig, ax = plt.subplots(1, 2, figsize=(10.2, 4.0))
    ax[0].plot(t_arr, disp_mid, "b-", lw=1.1)
    ax[0].axvline(3.0, color="r", ls="--", label="Vehicle Exits Span (t=3.0s)")
    ax[0].set_title("Mid-Span Deflection Under Moving 40 kN Axle (10 m/s)")
    ax[0].set_xlabel("Time (s)"); ax[0].set_ylabel("Uz (mm)"); ax[0].grid(True, alpha=0.3); ax[0].legend()
    im = ax[1].imshow(mac, cmap="Blues", vmin=0.0, vmax=1.0)
    labels = ["Mode 1\n(Bend 1)", "Mode 3\n(Torsion 1)", "Mode 5\n(Bend 2)"]
    ax[1].set_xticks(range(3)); ax[1].set_xticklabels(labels)
    ax[1].set_yticks(range(3)); ax[1].set_yticklabels(labels)
    for i in range(3):
        for j in range(3):
            ax[1].text(j, i, f"{mac[i, j]:.2f}", ha="center", va="center",
                       color="white" if mac[i, j] > 0.5 else "black", fontweight="bold")
    ax[1].set_title("10-Sensor FDD vs. FEA Modal Assurance Criterion (MAC)")
    fig.colorbar(im, ax=ax[1], fraction=0.046)
    plt.tight_layout(); plt.savefig("moving_load_and_mac.png", dpi=200); plt.close()


if __name__ == "__main__":
    run_moving_load_and_mac()
