"""Erzeugt die Bauteil-Hüllquader fürs Gehäuse, je Gehäusehöhe (variante in gehaeuse.py):

    sender  xiao-sender-12v, XIAO direkt auf der Platine
    stapel  xiao-charger-12v-carrier, darauf xiao-rs485 und der XIAO

Ausgabe (erzeugt, nicht im Repo): platine_bauteile.json mit einem Hüllquader je Bauteil ({"sender": […],
"stapel": […]}, je [Name, [x0, y0, z0], [x1, y1, z1]]) für die Kollisionsprüfungen (pruefen.py). Koordinaten:
x nach rechts, y nach oben, Ursprung linke untere Ecke der Platine, z = 0 Oberseite Platine.

    python tools/kicad/pft.py export xiao-sender-12v xiao-charger-12v-carrier xiao-rs485
    python enclosure-100x70/gen_platine.py                # Python mit cascadio + trimesh
"""
import os
import cascadio
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
BUILD = os.path.join(REPO, "build")

# XIAO nRF52840 und Wio-SX1262 haben in KiCad kein 3D-Modell. Hüllquader aus dem früheren SolidCraft-Modell
# (pegel-sender-12v.sc), bezogen auf xiao-sender-12v (Buchsenleisten J5 bei x 94,05 / y 60,05, z = 0 Oberseite).
MODULE = [
    ("Wio-SX1262 auf XIAO", (75.90, 43.49, 11.70), (98.37, 61.27, 19.10)),
    ("XIAO nRF52840", (75.48, 43.49, 2.50), (97.92, 61.27, 14.70)),
]
J5_SENDER = (94.05, 60.05)
J5_CARRIER = (94.55, 26.17)      # xiao-charger-12v-carrier
J5_RS485 = (18.084, 16.56)       # xiao-rs485
SOCKET_H = 8.5                   # Buchsenleiste 1x7 auf dem Carrier
PCB_T = 1.6


def laden(name):
    """STEP einer Platine -> (Mesh in mm, Hüllquader je Bauteil), x/y ab linker unterer Ecke, z = 0 Oberseite."""
    step = os.path.join(BUILD, name, name + ".step")
    if not os.path.isfile(step):
        raise SystemExit(f"{step} fehlt: erst python tools/kicad/pft.py export {name}")
    glb = os.path.join(BUILD, "enclosure-100x70", name + ".glb")
    os.makedirs(os.path.dirname(glb), exist_ok=True)
    cascadio.step_to_glb(step, glb)
    scene = trimesh.load(glb)
    g = scene.graph
    parents = g.transforms.parents

    def under(node, top):
        while node in parents:
            if node == top:
                return True
            node = parents[node]
        return node == top

    def bounds(top):
        lo, hi = None, None
        for n in g.nodes_geometry:
            if not under(n, top):
                continue
            T, geo = g[n]
            m = scene.geometry[geo].copy()
            m.apply_transform(T)
            lo = m.bounds[0] if lo is None else np.minimum(lo, m.bounds[0])
            hi = m.bounds[1] if hi is None else np.maximum(hi, m.bounds[1])
        return lo, hi

    root = g.transforms.children[g.base_frame][0]
    # Der Platinenkörper heißt je nach KiCad-Version "PCB" oder "=>[0:1:1:…]", die Bauteile tragen ihre Referenz.
    pcb = next(c for c in g.transforms.children[root] if c == "PCB" or c.startswith("=>"))
    pcb_lo, pcb_hi = bounds(pcb)
    ofs = np.array([-pcb_lo[0], -pcb_lo[1], -pcb_hi[2]]) * 1000
    mesh = scene.to_geometry()
    mesh.apply_scale(1000)
    mesh.apply_translation(ofs)
    boxes = []
    for child in g.transforms.children[root]:
        lo, hi = bounds(child)
        if lo is not None:
            boxes.append((f"{name} {child}" if child != pcb else f"{name} Platine", lo * 1000 + ofs, hi * 1000 + ofs))
    return mesh, boxes


def schieben(boxes, d):
    d = np.array(d)
    return [(n, lo + d, hi + d) for n, lo, hi in boxes]


def module(d):
    return schieben([(n, np.array(lo), np.array(hi)) for n, lo, hi in MODULE], d)


def ohne_platine(boxes):
    return [b for b in boxes if not b[0].endswith(" Platine")]


varianten = {}

# sender: XIAO direkt auf xiao-sender-12v
mesh, boxes = laden("xiao-sender-12v")
varianten["sender"] = (mesh, ohne_platine(boxes) + module((0, 0, 0)))

# stapel: xiao-rs485 steckt in den Buchsen des Carriers, der XIAO in den Buchsen von xiao-rs485
mesh, boxes = laden("xiao-charger-12v-carrier")
rs_mesh, rs_boxes = laden("xiao-rs485")
z_rs = SOCKET_H + PCB_T                              # Oberseite xiao-rs485 über der Carrier-Oberseite
d_rs = (J5_CARRIER[0] - J5_RS485[0], J5_CARRIER[1] - J5_RS485[1], z_rs)
rs_mesh.apply_translation(d_rs)
d_xiao = (J5_CARRIER[0] - J5_SENDER[0], J5_CARRIER[1] - J5_SENDER[1], z_rs)
varianten["stapel"] = (trimesh.util.concatenate([mesh, rs_mesh]),
                       ohne_platine(boxes) + schieben(rs_boxes, d_rs) + module(d_xiao))

import json

daten = {v: [[n, [round(float(x), 2) for x in lo], [round(float(x), 2) for x in hi]] for n, lo, hi in boxes]
         for v, (_, boxes) in varianten.items()}
with open(os.path.join(HERE, "platine_bauteile.json"), "w", encoding="utf-8") as f:
    json.dump(daten, f, ensure_ascii=False, indent=1)
for v, b in daten.items():
    print(v, len(b), "Bauteile, Hoehe max", max(x[2][2] for x in b))
