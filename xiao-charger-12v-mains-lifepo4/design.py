"""Thermolader 12 V Netzteil für LiFePO4 (Stapel, unten): 9–15 V, LiFePO4 1S an J2, MCP73123 mit 130 mA.

Wie xiao-charger-12v-mains-battery, aber mit dem LiFePO4-Ladeweg aus common/thermolader_lifepo4.py: Q2/Q3 trennen den
Lader bei Frost bzw. Hitze, der Akku speist den XIAO über den 3V3-Pin. Nur für XIAO nRF52840 (Sense): nur dessen
3V3-Regler (SGM2040) verträgt die Einspeisung von außen. Gegenüber xiao-charger-12v-mains-battery 5,08 mm länger.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from thermolader12 import mains  # noqa: E402
from thermolader_lifepo4 import convert  # noqa: E402

N = convert(mains())

PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
