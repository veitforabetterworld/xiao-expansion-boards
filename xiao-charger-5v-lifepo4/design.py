"""Thermolader 5 V für LiFePO4 (Stapel, unten): 5 V aus USB-C-Netzteil oder 5-V-Solarpanel, LiFePO4 1S an J2, MCP73123 mit 130 mA.

Wie xiao-charger-5v-battery, aber mit dem LiFePO4-Ladeweg aus common/thermolader_lifepo4.py: Q2/Q3 trennen den Lader bei
Frost bzw. Hitze, der Akku speist den XIAO über den 3V3-Pin. Nur für XIAO nRF52840 (Sense): nur dessen 3V3-Regler
(SGM2040) verträgt die Einspeisung von außen. Gegenüber xiao-charger-5v-battery 3,81 mm länger.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import GND  # noqa: E402
from thermolader12 import kleine  # noqa: E402
from thermolader_lifepo4 import convert  # noqa: E402

N = convert(kleine())
N.parts[:] = [p for p in N.parts if p.ref not in ("C1", "D1")]
N.c("C1", "10uF 10V", "V5", GND, "input")       # direkt am 5-V-Eingang: 10 V statt 6,3 V
N.add("D1", "Device:D_TVS", "Diode_SMD:D_SMF", "SMF5.0A", "SMF5.0A (5 V, 200 W)", {"1": "V5", "2": GND}, "input",
      lcsc="C193402")                            # wie xiao-charger-5v-battery

PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
