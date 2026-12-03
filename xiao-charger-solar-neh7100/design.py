"""Solarlader LiFePO4 mit Nexperia NEH7100 (Stapel, unten), abgeleitet von xiao-charger-solar-lifepo4.

NEH7100: OVP 3,5 V, LDO im Bypass. U3 S-1000C28 schaltet LDOEN und trennt so den XIAO unter 2,77 … 2,83 V
(wieder an ab 2,86 … 3,03 V). Temperatursicherung (U4, R1-R3, Q4) sperrt über DISABLE; R4 1M nach GND.
Am Muster prüfen: Bleibt VLDO bei DISABLE = high an? (Datenblatt sagt dazu nichts.) Ebenso, ob LDOEN den
LDO im Bypass trennt, und die Pin-Konfiguration HC4..HC0.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import GND, R0402, R0603, Netlist  # noqa: E402
from stack import j5_pins, j6_pins  # noqa: E402

N = Netlist()
c, add, nmos, pmos = N.c, N.add, N.nmos, N.pmos
PADS2_B = "pegel:SolderPads_1x02_B_1.8x1.8mm_P2.54mm"

# --- Eingang: 1–3 × SM141K04LV parallel (je 4 Zellen in Reihe, Leerlauf in der Sonne bis 2,76 V) -------------
g = "input"
add("J1", "Connector_Generic:Conn_01x02", PADS2_B, "SOLAR", "Lötpads unten: Solarzellen + / −",
    {"1": "SOLAR", "2": GND}, g, hand=True)
# --- Lader NEH7100 (Beschaltung wie sumpsense, hardware/lader_neh7100.py) --------------------------------------
# OVP 3,5 V, LVD 2,5 V, LDO im Bypass (VLDO folgt VBAT). DISABLE (Pin 10): high = VBAT sperrt, low = GND lädt.
g = "harvester"
neh = {"1": "CFLY3B", "2": "CFLY3A", "3": "CDC", "4": GND, "5": "CFLY4B", "6": "CFLY4A", "7": "CMPPT", "8": "",
       "9": "", "10": "CHG_OFF", "11": GND, "12": "BAT_OK", "13": "XIAO_3V3", "14": "VBAT", "15": GND,
       "16": GND, "17": "CSTORE", "18": "CSTORE", "19": GND, "20": "CSTORE", "21": GND, "22": "CSTORE",
       "23": GND, "24": "SOLAR", "25": "", "26": "", "27": "", "28": "SOLAR", "29": GND}
add("U1", "pegel:NEH7100", "Package_DFN_QFN:QFN-28-1EP_4x4mm_P0.4mm_EP2.4x2.4mm", "NEH7100BUHP",
    "Nexperia NEH7100BUHP", neh, g, lcsc="C43469582")
for ref, val, a, b, nr in (("C1", "100nF", "SOLAR", GND, "C14663"), ("C2", "47uF", "CSTORE", GND, "C140782"),
                           ("C3", "470nF", "CFLY3A", "CFLY3B", "C1623"), ("C4", "100nF", "CFLY4A", "CFLY4B", "C14663"),
                           ("C5", "100nF", "CDC", GND, "C14663"), ("C6", "100nF", "CMPPT", GND, "C14663"),
                           ("C7", "47uF", "VBAT", GND, "C140782")):
    add(ref, "Device:C", R0603, val, "CAP " + val + " 0603", {"1": a, "2": b}, g, lcsc=nr)

# --- Temperatursicherung (optional, DNP-fähig): Laden nur von 0 bis 50 °C ----------------------------------------
g = "temp"
add("U4", "pegel:TMP390", "pegel:SOT-563_Rahmen", "TMP390A2", "TI TMP390A2DRLR",
    {"1": "TEMP_SETA", "2": "TEMP_SETB", "3": GND, "4": "TEMP_OK", "5": "VBAT", "6": "TEMP_OK"}, g, lcsc="C5219772")
add("R1", "Device:R", R0402, "4.42k", "RES 4.42k 1% 0402", {"1": GND, "2": "TEMP_SETA"}, g, lcsc="C52269")   # heiß 50 °C
add("R2", "Device:R", R0402, "21.5k", "RES 21.5k 1% 0402", {"1": "TEMP_SETB", "2": GND}, g, lcsc="C25872")  # kalt 0 °C, 5 °C Hyst.
add("R3", "Device:R", R0603, "2M", "RES 2M 1% 0603", {"1": "TEMP_OK", "2": "VBAT"}, g, lcsc="C22976")   # 0603: Basic
pmos("Q4", "TEMP_OK", "CHG_OFF", "VBAT", g)
add("R4", "Device:R", R0603, "1M", "RES 1M 1% 0603", {"1": GND, "2": "CHG_OFF"}, g, lcsc="C22935")   # Pull-down: DISABLE low = Lader an

# --- Tiefentladeschutz: LDOEN folgt U3 ------------------------------------------------------------------------
g = "uvlo"
add("U3", "pegel:S-1000C", "pegel:SOT-23-5_Rahmen", "S-1000C28", "ABLIC S-1000C28-M5T1U",
    {"1": "BAT_OK", "2": "VBAT", "3": GND, "4": "", "5": ""}, g, lcsc="C2069656")

# --- Akku ------------------------------------------------------------------------------------------------------
g = "battery"
add("J2", "Connector_Generic:Conn_01x02", PADS2_B, "AKKU", "Lötpads unten: LiFePO4 IFR14500 + / −",
    {"1": "VBAT", "2": GND}, g, hand=True)

# --- Stapel: nur GND und 3V3 ---------------------------------------------------------------------------------------
N.stack(j5_pins(), j6_pins(v33="XIAO_3V3"))
# Footprints mit Rahmen im Bestückungsdruck (Lage und Pin 1 beim Löten sichtbar); Kondensatoren mit dem
# 0603-Widerstands-Footprint: größere Padlücke, Platz für die Nummer unter dem Teil
RAHMEN = {R0402: "pegel:R_0402_1005Metric_Rahmen", R0603: "pegel:R_0603_1608Metric_Rahmen",
          "Package_TO_SOT_SMD:SOT-23": "pegel:SOT-23_Rahmen"}
for part in N.parts:
    if part.symbol == "Device:C":
        part.footprint = R0603
    part.footprint = RAHMEN.get(part.footprint, part.footprint)

PARTS = N.parts
nets = N.nets

if __name__ == "__main__":
    N.report()
