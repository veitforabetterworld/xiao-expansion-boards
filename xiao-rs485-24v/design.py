"""RS485-Platine mit ~26 V statt 12 V: Bestückungsvariante von xiao-rs485, gleiches Layout.

Für Geräte, die 18–30 V brauchen (24-V-Industriesensoren). 1,233 V · (1 + 300k/15k) = 25,9 V, höchstens ~26,8 V
mit Toleranzen; der TPS61040 kann bis 28 V. Bei 13 mA zieht der Wandler ~120 mA aus 3V3. Mit dem Funk (bis ~120 mA
beim Senden) wird der SGM2040 des XIAO (280 mA) knapp: erst senden, wenn der Ausgang wieder aus ist.
Geändert: R9/R10, C4 1 µF 50 V (bei 26 V wirksam ~0,4 µF, PFM-Welligkeit ~80 mV), C10 100 nF 50 V (Rampe ~25 ms),
D5 SMF28A. Die Platine erzeugt common/bestueckung.py aus xiao-rs485.
"""

import os
import runpy
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import R0402  # noqa: E402

N = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "xiao-rs485", "design.py"))["N"]
N.parts[:] = [p for p in N.parts if p.ref not in ("R9", "R10", "C4", "C10")]
N.r("R9", "300k", "V12_OUT", "BST_FB", R0402, "12v")
N.r("R10", "15k", "BST_FB", "GND", R0402, "12v")           # 1,233 V · (1 + 300k/15k) = 25,9 V
N.c("C4", "1uF", "V12_OUT", "GND", "12v")                  # 0603 50 V statt 10 µF 25 V
N.c("C10", "100nF 50V 0402", "V12_OUT", "SS", "12v")
d5 = next(p for p in N.parts if p.ref == "D5")
d5.value, d5.mpn, d5.lcsc = "SMF28A", "SMF28A (28 V, 200 W)", "C41376091"

TEXTE = {"12V": "24V", "RS485 12 V": "RS485 24 V"}
PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
