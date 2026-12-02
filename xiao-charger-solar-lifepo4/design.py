"""Solarlader LiFePO4 für kleine Solarzellen (Stapel, unten): 1–3 Solarzellen ANYSOLAR SM141K04LV parallel, LiFePO4 IFR14500, kein Firmware-Anteil.

Proof of Concept für einen Fenster-Sensor mit Raumlicht-Ladung.

- Lader: Nexperia NEH2000BY (Datenblatt Rev. 4.0), kapazitiver Spannungsverdoppler mit MPPT, 35 µW … 2 mW, ohne Spule.
  Läuft aus dem Akku: startet ab 2,5 V (typ.) / 2,7 V (max.), arbeitet bis 1,9 V, Ruhestrom 625 nA (max. 1150 nA).
  Beschaltung wie Fig. 1/14 des Datenblatts: 2,2 µF (X5R) an VBAT und VREF, 5,6 nF an VIN; NC an GND, RESERVED und SYSRDY offen.
- Ladeschluss: Der NEH2000BY hat keinen. U2 S-1000C33 (CMOS, 350 nA) legt DISABLE auf VBAT, sobald der Akku seine
  Freigabeschwelle erreicht: 3,30 V · (1,03 … 1,07) · (0,99 … 1,01) = 3,37 … 3,57 V. Darunter bis 3,27 … 3,33 V
  (Erkennungsschwelle) ruht der Lader, danach lädt er wieder. DISABLE: high ab 0,9 · VBAT, low unter 0,1 · VBAT.
- Tiefentladeschutz: U3 S-1000C28 trennt über Q3 den XIAO unter 2,77 … 2,83 V vom Akku und schaltet ab 2,86 … 3,03 V wieder
  zu. Damit bleibt der Akku über der Startspannung des NEH2000BY (max. 2,7 V), und VIN (Zelle im Leerlauf bis 2,76 V)
  bleibt unter der Grenze VBAT + 0,3 V. Q1/Q2 sind ein CMOS-Inverter (kein Ruhestrom), weil U3 bei gutem Akku high
  liefert und der P-Kanal-Schalter Q3 low am Gate braucht.
- Temperatursicherung (optional): U4 TMP390A2 (0,5 µA typ., 1 µA max.) sperrt das Laden unter 0 °C (wieder ab 5 °C)
  und über 50 °C (wieder unter 45 °C); LiFePO4 darf nur von 0 bis 45 … 55 °C geladen werden. Entladen bleibt erlaubt
  (−20 … 60 °C), der XIAO läuft weiter. OUTA (heiß) und OUTB (kalt) sind Open-Drain und ziehen TEMP_OK auf GND, dann
  legt Q4 DISABLE auf VBAT. U2 treibt DISABLE über R4 (2 MΩ), damit Q4 gegen U2 gewinnt. Zusätzlicher Ruhestrom:
  TMP390 0,5/1 µA, R3 nur Leckstrom (≤ 0,1 µA); bei Übertemperatur oder Frost zusätzlich je 1,6 µA durch R3 und R4.
  Ohne Sicherung bleiben U4, R1, R2, R3 und Q4 unbestückt (DNP): R4 allein verbindet U2 mit DISABLE, der Eingang ist
  hochohmig (Datenblatt nennt keinen Pull-Widerstand).
- Last: Der XIAO hängt über Q3 am 3V3-Pin, BAT am XIAO bleibt frei (sein Lader würde auf 4,2 V laden).

Umriss wie der XIAO, keine Bohrungen. Solarzellen und Akku an Lötpads auf der Unterseite.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from parts import GND, R0402, R0603, Netlist  # noqa: E402
from stack import j5_pins, j6_pins  # noqa: E402

N = Netlist()
c, add, nmos, pmos = N.c, N.add, N.nmos, N.pmos
PADS2_B = "pegel:SolderPads_1x02_B_1.8x1.8mm_P2.54mm"
SNT4A = "pegel:SNT-4A_Rahmen"

# --- Eingang: 1–3 × SM141K04LV parallel (je 4 Zellen in Reihe, Leerlauf in der Sonne bis 2,76 V) -------------
g = "input"
add("J1", "Connector_Generic:Conn_01x02", PADS2_B, "SOLAR", "Lötpads unten: Solarzellen + / −",
    {"1": "SOLAR", "2": GND}, g, hand=True)
c("C3", "5.6nF", "SOLAR", GND, g)

# --- Lader ---------------------------------------------------------------------------------------------------
g = "harvester"
neh = {"1": GND, "2": "CHG_OFF", "3": "VREF", "14": "SOLAR", "15": "", "16": ""}   # NC an GND (erlaubt)
neh.update({p: "VBAT" for p in ("5", "8", "10", "11", "12")})
neh.update({p: GND for p in ("4", "6", "7", "9", "13", "17")})                   # 17 = Thermopad
add("U1", "pegel:NEH2000BY", "pegel:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm_Rahmen", "NEH2000BY",
    "Nexperia NEH2000BYJ (HWQFN16 3×3)", neh, g, lcsc="C20512965")
c("C1", "2.2uF 16V", "VBAT", GND, g)          # X5R (−55 … +85 °C)
c("C2", "2.2uF 16V", "VREF", GND, g)          # VREF nicht belasten

# --- Ladeschluss: OUT high (= VBAT) ab 3,37 … 3,57 V ------------------------------------------------------------
g = "ovp"
add("U2", "pegel:S-1000C", SNT4A, "S-1000C33", "ABLIC S-1000C33-I4T1U",
    {"1": "OVP_OUT", "2": GND, "3": "", "4": "VBAT"}, g, lcsc="C2068394")

# --- Temperatursicherung (optional, DNP-fähig): Laden nur von 0 bis 50 °C ----------------------------------------
g = "temp"
add("U4", "pegel:TMP390", "pegel:SOT-563_Rahmen", "TMP390A2", "TI TMP390A2DRLR",
    {"1": "TEMP_SETA", "2": "TEMP_SETB", "3": GND, "4": "TEMP_OK", "5": "VBAT", "6": "TEMP_OK"}, g, lcsc="C5219772")
add("R1", "Device:R", R0402, "4.42k", "RES 4.42k 1% 0402", {"1": GND, "2": "TEMP_SETA"}, g, lcsc="C52269")   # heiß 50 °C
add("R2", "Device:R", R0402, "21.5k", "RES 21.5k 1% 0402", {"1": "TEMP_SETB", "2": GND}, g, lcsc="C25872")  # kalt 0 °C, 5 °C Hyst.
add("R3", "Device:R", R0603, "2M", "RES 2M 1% 0603", {"1": "TEMP_OK", "2": "VBAT"}, g, lcsc="C22976")   # 0603: Basic
pmos("Q4", "TEMP_OK", "CHG_OFF", "VBAT", g)
add("R4", "Device:R", R0603, "2M", "RES 2M 1% 0603", {"1": "OVP_OUT", "2": "CHG_OFF"}, g, lcsc="C22976")   # auch ohne Sicherung

# --- Tiefentladeschutz: XIAO nur an, solange U3 high ist ---------------------------------------------------------
g = "uvlo"
# SOT-23-5 statt SNT-4A: den S-1000C28-I4T1U führt JLCPCB nicht. SOT-23-5: 1 OUT, 2 VDD, 3 VSS, 4/5 NC.
add("U3", "pegel:S-1000C", "pegel:SOT-23-5_Rahmen", "S-1000C28", "ABLIC S-1000C28-M5T1U",
    {"1": "BAT_OK", "2": "VBAT", "3": GND, "4": "", "5": ""}, g, lcsc="C2069656")
nmos("Q1", "BAT_OK", "LOAD_OFF", GND, g, value="AO3400A", lcsc="C20917")   # Vth 0,65 … 1,45 V
pmos("Q2", "BAT_OK", "LOAD_OFF", "VBAT", g)
pmos("Q3", "LOAD_OFF", "XIAO_3V3", "VBAT", g)       # 85 mΩ bei −2,5 V: 120 mA Funk → 10 mV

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
