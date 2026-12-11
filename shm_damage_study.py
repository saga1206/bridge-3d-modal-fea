import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.fft import rfft, rfftfreq
import openseespy.opensees as ops
from bridge_model import build_3d_bridge


def simulate_fft(damage_ratio: float):
    meta = build_3d_bridge(n_bays=24, damage_bay=12, damage_ratio=damage_ratio)
    omegas = [math.sqrt(ev) for ev in ops.eigen(6)]
    freqs = [w / (2.0 * math.pi) for w in omegas]
    w1, w3 = omegas[0], omegas[2]
    ops.rayleigh(0.02 * (2*w1*w3)/(w1+w3), 0.02 * 2/(w1+w3), 0.0, 0.0)
    mid_node = meta["node_map"][(12, 0)]
    ops.timeSeries("Trig", 2, 0.0, 0.25, 0.5, "-factor", 1.0)
    ops.pattern("Plain", 2, 2)
    ops.load(mid_node, 0.0, 0.0, -50000.0, 0.0, 0.0, 0.0)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
    ops.integrator("Newmark", 0.5, 0.25); ops.algorithm("Linear"); ops.analysis("Transient")
    acc = np.array([ops.nodeAccel(mid_node, 3) for _ in range(2400) if ops.analyze(1, 0.005) == 0])
    sig = acc[60:] - np.mean(acc[60:])
    return freqs, rfftfreq(len(sig), 0.005), np.abs(rfft(sig)) * (2.0 / len(sig))


if __name__ == "__main__":
    f_h, xf, yf_h = simulate_fft(0.0)
    f_d, _, yf_d = simulate_fft(0.30)
    for m in range(4):
        shift = (f_d[m] - f_h[m]) / f_h[m] * 100.0
        print(f"Mode {m+1}: Healthy={f_h[m]:.4f} Hz | Damaged={f_d[m]:.4f} Hz ({shift:+.2f}%)")

    plt.figure(figsize=(8.5, 4.0))
    plt.plot(xf, yf_h, "b-", lw=1.4, label=f"Healthy Bridge (f1={f_h[0]:.2f} Hz)")
    plt.plot(xf, yf_d, "r--", lw=1.4, label=f"30% Mid-Span Damage (f1={f_d[0]:.2f} Hz)")
    plt.xlim(0, 10); plt.xlabel("Frequency (Hz)"); plt.ylabel("FFT Amplitude")
    plt.title("SHM Damage Detection: Frequency Shift Under Local Stiffness Loss")
    plt.grid(True, alpha=0.3); plt.legend(); plt.tight_layout()
    plt.savefig("shm_damage_detection.png", dpi=200); plt.close()
