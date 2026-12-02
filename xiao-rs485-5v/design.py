"""RS485-Platine mit 5 V statt 12 V: Bestückungsvariante von xiao-rs485, gleiches Layout.

Für 5-V-Geräte und für 5–30-V-Sensoren, die mit 5 V sparsamer laufen: Bei 13 mA zieht der
Wandler ~23 mA aus 3V3 statt ~61 mA. Im Budget von 61 mA dürfen es an 5 V bis ~35 mA sein.
Geändert: R9/R10 (5 V), C10 kleiner (die Rampe dauert wie bei 12 V etwa so lange: C10 · VOUT / (1,233 V / R10)),
D5 SMF5.0A. Die Platine erzeugt common/bestueckung.py aus xiao-rs485.
"""

import os
import runpy
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import R0402  # noqa: E402

N = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "xiao-rs485", "design.py"))["N"]
N.parts[:] = [p for p in N.parts if p.ref not in ("R9", "R10", "C10")]
N.r("R9", "300k", "V12_OUT", "BST_FB", R0402, "12v")
N.r("R10", "100k", "BST_FB", "GND", R0402, "12v")          # 1,233 V · (1 + 300k/100k) = 4,93 V
N.c("C10", "220nF 0402", "V12_OUT", "SS", "12v")
d5 = next(p for p in N.parts if p.ref == "D5")
d5.value, d5.mpn, d5.lcsc = "SMF5.0A", "SMF5.0A (5 V, 200 W)", "C193402"

TEXTE = {"12V": "5V", "RS485 12 V": "RS485 5 V"}
PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
