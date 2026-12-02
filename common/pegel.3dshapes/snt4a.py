"""3D-Modell ABLIC SNT-4A (PF004-A-P-SD-6.0) für pegel:SNT-4A, erzeugt SNT-4A.step daneben.

    python3 common/pegel.3dshapes/snt4a.py

Lage wie der Footprint: Anschlüsse links (1 oben, 2 unten) und rechts (3 unten, 4 oben), Raster 0,65 mm in y.
Körper 1,4 × 1,2 mm, über die Anschlüsse 1,6 mm, Höhe 0,48 mm; Anschlüsse 0,2 mm breit, 0,08 mm dick.
"""

import os

from build123d import Box, Color, Compound, Cylinder, Location, export_step

BODY_X, BODY_Y, H = 1.4, 1.2, 0.48
LEAD_OUT, LEAD_W, LEAD_T, LEAD_IN = 0.8, 0.2, 0.08, 0.2     # Außenkante, Breite, Dicke, Länge unter dem Körper
PITCH = 0.65


def model():
    body = Box(BODY_X, BODY_Y, H - LEAD_T).moved(Location((0, 0, LEAD_T + (H - LEAD_T) / 2)))
    body.color, body.label = Color(0.15, 0.15, 0.15), "body"
    leads = []
    length = LEAD_OUT - BODY_X / 2 + LEAD_IN
    xc = LEAD_OUT - length / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            lead = Box(length, LEAD_W, LEAD_T).moved(Location((sx * xc, sy * PITCH / 2, LEAD_T / 2)))
            lead.color, lead.label = Color(0.8, 0.8, 0.82), "lead"
            leads.append(lead)
    # Pin-1-Markierung (Anschluss 1 oben links, y < 0 in KiCad = +y im Modell)
    dot = Cylinder(0.12, 0.01).moved(Location((-0.4, 0.3, H + 0.005)))
    dot.color, dot.label = Color(0.6, 0.6, 0.6), "pin1"
    return Compound(label="SNT-4A", children=[body, *leads, dot])


if __name__ == "__main__":
    export_step(model(), os.path.join(os.path.dirname(os.path.abspath(__file__)), "SNT-4A.step"))
