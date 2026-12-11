import openseespy.opensees as ops


def build_3d_bridge(n_bays: int = 24, span: float = 30.0, width: float = 6.0,
                    damage_bay: int = -1, damage_ratio: float = 0.0):
    if n_bays % 6 != 0:
        raise ValueError("n_bays must be a multiple of 6 for fixed 5m diaphragm spacing.")
    ops.wipe()
    ops.model("basic", "-ndm", 3, "-ndf", 6)
    E, G = 200.0e9, 200.0e9 / 2.60
    A_g, Iy_g, Iz_g, J_g = 0.045, 0.012, 0.002, 0.0005
    mu_girder = 7850.0 * A_g + 2500.0
    A_c, Iy_c, Iz_c, J_c = 0.020, 0.003, 0.001, 0.0002
    mu_cross = 7850.0 * A_c
    dx = span / n_bays
    node_map, tag = {}, 1
    for i in range(n_bays + 1):
        for g, y in enumerate([-width / 2.0, width / 2.0]):
            ops.node(tag, i * dx, y, 0.0)
            node_map[(i, g)] = tag
            tag += 1

    for g in range(2):
        ops.fix(node_map[(0, g)], 1, 1, 1, 1, 0, 0)
        ops.fix(node_map[(n_bays, g)], 0, 1, 1, 1, 0, 0)

    ops.geomTransf("Linear", 1, 0.0, 0.0, 1.0)
    ops.geomTransf("Linear", 2, 0.0, 0.0, 1.0)
    ele = 1
    for g in range(2):
        for i in range(n_bays):
            sc = (1.0 - damage_ratio) if (g == 0 and i == damage_bay) else 1.0
            ops.element("elasticBeamColumn", ele, node_map[(i, g)], node_map[(i + 1, g)],
                        A_g, E, G, J_g * sc, Iy_g * sc, Iz_g * sc, 1, "-mass", mu_girder)
            ele += 1

    step_c = n_bays // 6
    for i in range(0, n_bays + 1, step_c):
        ops.element("elasticBeamColumn", ele, node_map[(i, 0)], node_map[(i, 1)],
                    A_c, E, G, J_c, Iy_c, Iz_c, 2, "-mass", mu_cross)
        ele += 1

    EI_total = 2.0 * E * Iy_g
    mu_total = 2.0 * mu_girder + (7.0 * mu_cross * width) / span
    return {"span": span, "width": width, "n_bays": n_bays, "dx": dx,
            "node_map": node_map, "EI_total": EI_total, "mu_total": mu_total}
