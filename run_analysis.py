import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.fft import rfft, rfftfreq
import openseespy.opensees as ops
from bridge_model import build_3d_bridge


def run_static_verification():
    meta = build_3d_bridge(n_bays=20, span=30.0, width=6.0)
    span, n_bays, dx, node_map = meta["span"], meta["n_bays"], meta["dx"], meta["node_map"]
    w_total = 20000.0
    ops.timeSeries("Constant", 1)
    ops.pattern("Plain", 1, 1)
    for i in range(n_bays + 1):
        wf = 0.5 if (i == 0 or i == n_bays) else 1.0
        for g in range(2):
            ops.load(node_map[(i, g)], 0.0, 0.0, -(w_total / 2.0) * dx * wf, 0.0, 0.0, 0.0)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
    ops.integrator("LoadControl", 1.0); ops.algorithm("Linear")
    ops.analysis("Static"); ops.analyze(1)

    uz_fea = abs(ops.nodeDisp(node_map[(n_bays // 2, 0)], 3))
    uz_ana = (5.0 * w_total * (span ** 4)) / (384.0 * meta["EI_total"])
    err = abs(uz_fea - uz_ana) / uz_ana * 100.0

    x_vals = [i * dx for i in range(n_bays + 1)]
    z_fea = [ops.nodeDisp(node_map[(i, 0)], 3) * 1000.0 for i in range(n_bays + 1)]
    z_ana = [-(w_total * x * (span**3 - 2*span*x**2 + x**3)) / (24*meta["EI_total"]) * 1000 for x in x_vals]

    plt.figure(figsize=(8, 4))
    plt.plot(x_vals, z_ana, "k-", lw=2, label="Analytical Euler-Bernoulli")
    plt.plot(x_vals, z_fea, "ro--", ms=5, label="OpenSeesPy 3D FEA")
    plt.title(f"Static Deflection Verification (Error: {err:.3f}%)")
    plt.xlabel("Span X (m)"); plt.ylabel("Uz (mm)")
    plt.grid(True, alpha=0.3); plt.legend(); plt.tight_layout()
    plt.savefig("static_verification.png", dpi=200); plt.close()
    print(f"Static FEA: {uz_fea*1000:.3f} mm | Analytical: {uz_ana*1000:.3f} mm | Error: {err:.4f}%")


def run_modal_and_fft_validation():
    meta = build_3d_bridge(n_bays=20, span=30.0, width=6.0)
    span, n_bays, node_map = meta["span"], meta["n_bays"], meta["node_map"]

    omegas = [math.sqrt(ev) for ev in ops.eigen(6)]
    freqs = [w / (2.0 * math.pi) for w in omegas]
    f1_ana = (math.pi / (2.0 * span**2)) * math.sqrt(meta["EI_total"] / meta["mu_total"])
    for idx, f in enumerate(freqs, 1):
        print(f"Mode {idx}: {f:.4f} Hz")
    print(f"Analytical 1st Bending Freq: {f1_ana:.4f} Hz")

    w1, w3 = omegas[0], omegas[2]
    ops.rayleigh(0.02 * (2*w1*w3)/(w1+w3), 0.02 * 2/(w1+w3), 0.0, 0.0)
    mid_node = node_map[(n_bays // 2, 0)]
    ops.timeSeries("Trig", 2, 0.0, 0.25, 0.5, "-factor", 1.0)
    ops.pattern("Plain", 2, 2)
    ops.load(mid_node, 0.0, 0.0, -50000.0, 0.0, 0.0, 0.0)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
    ops.integrator("Newmark", 0.5, 0.25); ops.algorithm("Linear"); ops.analysis("Transient")

    dt, n_steps = 0.005, 2400
    t_arr, a_clean = np.zeros(n_steps), np.zeros(n_steps)
    for s in range(n_steps):
        ops.analyze(1, dt)
        t_arr[s], a_clean[s] = ops.getTime(), ops.nodeAccel(mid_node, 3)

    rng = np.random.default_rng(42)
    a_meas = a_clean + rng.normal(0.0, 0.15 * np.std(a_clean), size=n_steps)
    sig = a_meas[t_arr > 0.3] - np.mean(a_meas[t_arr > 0.3])
    yf, xf = np.abs(rfft(sig)) * (2.0 / len(sig)), rfftfreq(len(sig), dt)

    fig, ax = plt.subplots(2, 1, figsize=(9, 6))
    ax[0].plot(t_arr, a_meas, alpha=0.75, lw=0.8, label="Noisy Sensor")
    ax[0].plot(t_arr, a_clean, "r-", lw=1.0, label="FEA Acceleration")
    ax[0].set_xlim(0, 6); ax[0].set_ylabel("Az (m/s²)"); ax[0].grid(True, alpha=0.3); ax[0].legend()
    ax[1].plot(xf, yf, lw=1.3, label="Sensor FFT Spectrum")
    for idx, fm in enumerate(freqs[:4], 1):
        ax[1].axvline(fm, color="r", ls="--", label=f"Mode {idx} ({fm:.2f} Hz)")
    ax[1].set_xlim(0, 15); ax[1].set_xlabel("Frequency (Hz)"); ax[1].grid(True, alpha=0.3); ax[1].legend(fontsize=8)
    plt.tight_layout(); plt.savefig("fft_modal_validation.png", dpi=200); plt.close()


if __name__ == "__main__":
    run_static_verification()
    run_modal_and_fft_validation()
