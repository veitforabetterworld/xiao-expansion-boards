"""Thermolader 12 V Solar mit eigenem Ladeweg: 36-Zellen-Panel, Li-Ionen an J2 und parallel an BAT des XIAO, TP4054 mit 100 mA.

Q5 regelt das Panel in drei Stufen: Zuerst sinkt V5 bis ~4,4 V (R18 in VSENSE), dann fließt der Strom über D5 in PROG und
nimmt den Ladestrom zurück, danach sinkt V5 weiter und die Heizung bekommt weniger. Simulation: verify/tp4054/report/tp4054-12v.md.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import R0402  # noqa: E402
from thermolader12 import solar  # noqa: E402
from thermolader12_akku import convert  # noqa: E402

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
