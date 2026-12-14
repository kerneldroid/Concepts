import bpy as b, numpy as np, struct

scenes = list(b.data.scenes)[8:11]
s = scenes[1]
b.context.window.scene = s


def get(q, attr, n, d=np.float32):
    r = np.empty((len(q), n), d)
    q.foreach_get(attr, r.reshape(-1))
    return r


def export(frame):
    s.frame_set(frame)
    dg = b.context.evaluated_depsgraph_get()
    for i, o in enumerate(s.objects):
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        p = get(m.vertices, "co", 3)
        T = np.array(ev.matrix_world, dtype="f")
        p = p @ T[:3, :3].T + T[:3, 3]
        m.calc_loop_triangles()
        ind = get(m.loop_triangles, "vertices", 3, np.int32)
        nr = get(m.corner_normals, "vector", 3) @ np.linalg.inv(T[:3, :3])
        nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1.0e-9)
        loops = get(m.loop_triangles, "loops", 3, np.int32)
        ev.to_mesh_clear()
        yield p, ind, nr[loops]


def mat(o):
    m = o.active_material
    n = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    return (
        (
            *n.inputs["Base Color"].default_value[:3],
            n.inputs["Metallic"].default_value,
            n.inputs["Roughness"].default_value,
        )
        if n
        else (0, 0, 0, 0, 0)
    )


base = list(export(1))
f = open("build/geo.bin.tmp", "wb")
log = open("build/materials.txt", "w")
for i, (end, ids, nend) in enumerate(export(41)):
    os = [a.objects[i] for a in scenes]
    o = os[1]
    p, idx, n = base[i]
    if not np.array_equal(ids, idx):
        assert len(p) == len(end)
        tmp = np.zeros_like(end)
        tmp[ids] = nend
        nend = tmp[idx]
    if o.active_material.name in ["Chemically hardened window", "OLED coating"]:
        continue
    if not len(idx):
        continue
    if len(set(a.data.name for a in os)) > 1:
        print("check", *[a.name for a in os])
    motion = int(np.abs(end - p).max() > 0.0001)
    print(i, o.name, o.active_material.name, len(idx), motion, file=log)
    f.write(
        struct.pack(
            "4i15f", i, len(p), len(idx), motion, *[v for a in os for v in mat(a)]
        )
    )
    for arr in [idx, p, n] + ([end, nend] if motion else []):
        f.write(arr.tobytes())
f.close()
log.close()
from pathlib import Path

Path("build/geo.bin.tmp").replace("build/geo.bin")
