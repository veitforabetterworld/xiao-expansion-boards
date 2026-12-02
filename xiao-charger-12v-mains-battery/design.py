"""Thermolader 12 V Netzteil mit eigenem Ladeweg: 9–15 V, Li-Ionen an J2 und parallel an BAT des XIAO, TP4054 mit 100 mA."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from thermolader12 import mains  # noqa: E402
from thermolader12_akku import convert  # noqa: E402

N = convert(mains())

PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
