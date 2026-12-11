import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openseespy.opensees as ops
from bridge_model import build_3d_bridge


def run_convergence_and_modes():
    bays_list = [6, 12, 18, 24, 30]
    f1_vals, disp_errs = [], []
    for nb in bays_list:
        meta = build_3d_bridge(n_bays=nb)
        f1_vals.append(math.sqrt(ops.eigen(1)[0]) / (2.0 * math.pi))
        ops.timeSeries("Constant", 1); ops.pattern("Plain", 1, 1)
        for i in range(nb + 1):
            wf = 0.5 if i in (0, nb) else 1.0
            for g in range(2):
                ops.load(meta["node_map"][(i, g)], 0.0, 0.0, -10000.0 * meta["dx"] * wf, 0.0, 0.0, 0.0)
        ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
        ops.integrator("LoadControl", 1.0); ops.algorithm("Linear"); ops.analysis("Static"); ops.analyze(1)
        uz = abs(ops.nodeDisp(meta["node_map"][(nb // 2, 0)], 3))
        uz_ana = (5.0 * 20000.0 * (30.0 ** 4)) / (384.0 * meta["EI_total"])
        disp_errs.append(abs(uz - uz_ana) / uz_ana * 100.0)
    f1_ana = (math.pi / (2.0 * 30.0**2)) * math.sqrt(meta["EI_total"] / meta["mu_total"])
    fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.8))
    ax[0].plot(bays_list, f1_vals, "bo-", label="FEA f1")
    ax[0].axhline(f1_ana, color="k", ls="--", label=f"Analytical ({f1_ana:.4f} Hz)")
    ax[0].set_title("Constant-Mass Frequency Convergence"); ax[0].set_xlabel("Bays")
    ax[0].set_ylabel("f1 (Hz)"); ax[0].grid(True, alpha=0.3); ax[0].legend()
    ax[1].plot(bays_list, disp_errs, "ro-"); ax[1].set_title("Static Deflection Error (%)")
    ax[1].set_xlabel("Bays"); ax[1].set_ylabel("Error (%)"); ax[1].grid(True, alpha=0.3)
    plt.tight_layout(); plt.savefig("mesh_convergence.png", dpi=200); plt.close()
    meta = build_3d_bridge(n_bays=24)
    freqs = [math.sqrt(ev) / (2.0 * math.pi) for ev in ops.eigen(4)]
    fig = plt.figure(figsize=(11, 3.6))
    for idx, m in enumerate([1, 3, 4], 1):
        ax3 = fig.add_subplot(1, 3, idx, projection="3d")
        raw = [[ops.nodeEigenvector(meta["node_map"][(i, g)], m, d) for d in (1, 2, 3)]
               for i in range(25) for g in range(2)]
        sc = 1.5 / max(abs(v) for row in raw for v in row)
        for g, col in enumerate(["#1f77b4", "#ff7f0e"]):
            xs = [i * meta["dx"] + ops.nodeEigenvector(meta["node_map"][(i, g)], m, 1) * sc for i in range(25)]
            ys = [(-3.0 if g == 0 else 3.0) + ops.nodeEigenvector(meta["node_map"][(i, g)], m, 2) * sc for i in range(25)]
            zs = [ops.nodeEigenvector(meta["node_map"][(i, g)], m, 3) * sc for i in range(25)]
            ax3.plot(xs, ys, zs, color=col, marker="o", ms=2.2)
        ax3.set_title(f"Mode {m} ({freqs[m-1]:.2f} Hz)")
    plt.tight_layout(); plt.savefig("mode_shapes_3d.png", dpi=200); plt.close()
    print("True Convergence f1 (Hz):", [round(v, 4) for v in f1_vals], "| Analytical:", round(f1_ana, 4))


if __name__ == "__main__":
    run_convergence_and_modes()
