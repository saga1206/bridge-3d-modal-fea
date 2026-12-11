import math
import openseespy.opensees as ops
from bridge_model import build_3d_bridge


def test_analytical_deflection_and_symmetry():
    meta = build_3d_bridge(n_bays=24)
    ops.timeSeries("Constant", 1); ops.pattern("Plain", 1, 1)
    for i in range(25):
        wf = 0.5 if i in (0, 24) else 1.0
        for g in range(2):
            ops.load(meta["node_map"][(i, g)], 0.0, 0.0, -10000.0 * meta["dx"] * wf, 0.0, 0.0, 0.0)
    ops.system("BandGeneral"); ops.numberer("RCM"); ops.constraints("Plain")
    ops.integrator("LoadControl", 1.0); ops.algorithm("Linear"); ops.analysis("Static"); ops.analyze(1)
    uz_l = abs(ops.nodeDisp(meta["node_map"][(12, 0)], 3))
    uz_r = abs(ops.nodeDisp(meta["node_map"][(12, 1)], 3))
    uz_ana = (5.0 * 20000.0 * (30.0 ** 4)) / (384.0 * meta["EI_total"])
    assert math.isclose(uz_l, uz_r, rel_tol=1e-9)
    assert abs(uz_l - uz_ana) / uz_ana < 0.005


def test_damage_reduces_frequency():
    build_3d_bridge(damage_bay=-1, damage_ratio=0.0)
    f_h = math.sqrt(ops.eigen(1)[0]) / (2.0 * math.pi)
    build_3d_bridge(damage_bay=12, damage_ratio=0.30)
    f_d = math.sqrt(ops.eigen(1)[0]) / (2.0 * math.pi)
    assert f_d < f_h
