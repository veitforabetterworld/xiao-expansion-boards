"""Thermolader 12 V Solar für LiFePO4 (Stapel, unten): 36-Zellen-Panel, LiFePO4 1S an J2, MCP73123 mit 130 mA.

Wie xiao-charger-12v-solar-battery, aber mit dem LiFePO4-Ladeweg aus common/thermolader_lifepo4.py: Q2/Q3 trennen den
Lader bei Frost bzw. Hitze, der Akku speist den XIAO über den 3V3-Pin. Nur für XIAO nRF52840 (Sense): nur dessen
3V3-Regler (SGM2040) verträgt die Einspeisung von außen. Gegenüber xiao-charger-12v-solar-battery 5,08 mm länger.

Panelregelung wie dort: Zuerst sinkt V5 bis ~4,4 V (R18 in VSENSE, über der Unterspannungsabschaltung des MCP73123
von 4,15 V), dann fließt der Strom über D5 in PROG und nimmt den Ladestrom zurück. Das geht beim MCP73123 wie beim
TP4054: PROG führt ein Abbild des Ladestroms, der Regler hält die Spannung an R16 auf der Referenz (Funktionsblockbild).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import R0402  # noqa: E402
from thermolader12 import solar  # noqa: E402
from thermolader_lifepo4 import convert  # noqa: E402

N = convert(solar())
r, add = N.r, N.add

N.parts[:] = [p for p in N.parts if p.ref not in ("R14", "R15")]
r("R14", "18k", "PV_DIV", "GND", R0402, "panel")
r("R15", "2.2k", "V5", "PV_E", R0402, "panel")
next(p for p in N.parts if p.ref == "Q5").pins["3"] = "PV_C"
r("R18", "5.1k", "PV_C", "BUCK_FB", R0402, "panel")
add("D5", "Device:D", "Diode_SMD:D_SOD-523", "1N4148WT", "1N4148WT", {"1": "CHG_PROG", "2": "PV_C"}, "panel",
    lcsc="C7420320")

PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
