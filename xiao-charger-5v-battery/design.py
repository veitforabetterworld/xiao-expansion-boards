"""Thermolader 5 V mit eigenem Ladeweg (Stapel, unten): 5 V aus USB-C-Netzteil oder 5-V-Solarpanel, Li-Ionen an J2 und
parallel an BAT des XIAO, TP4054 mit 100 mA.

Wie xiao-charger-12v-mains-battery, nur ohne Abwärtswandler: vor V5 sitzen der Eingang des früheren Thermoladers 5 V,
Q1 (Verpolschutz ohne Spannungsverlust) und D1 (SMF5.0A). Thermostat, Hitzeabschaltung, Heizung und TP4054 sind
dieselben (common/thermolader12.py, common/thermolader12_akku.py). Der 5V-Pin des XIAO bleibt offen.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import GND  # noqa: E402
from thermolader12 import kleine  # noqa: E402
from thermolader12_akku import convert  # noqa: E402

N = convert(kleine())
N.parts[:] = [p for p in N.parts if p.ref not in ("C1", "D1")]
N.c("C1", "10uF 10V", "V5", GND, "input")       # direkt am 5-V-Eingang: 10 V statt 6,3 V
# SMF statt SMA wie bei den 12-V-Varianten: kleiner und bei JLCPCB billiger (beide Extended)
N.add("D1", "Device:D_TVS", "Diode_SMD:D_SMF", "SMF5.0A", "SMF5.0A (5 V, 200 W)", {"1": "V5", "2": GND}, "input",
      lcsc="C193402")

PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
