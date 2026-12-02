"""LiFePO4-Ladeweg der Thermolader (xiao-charger-5v-lifepo4, ...): MCP73123 statt Lader des XIAO bzw. TP4054.

Grundlage ist der Thermolader mit den Schaltern Q2 (Frost) und Q3 (Hitze) vor dem Lader (thermolader12.py). Hinter
beiden hängt statt des 5V-Pins des XIAO der MCP73123 (Microchip, LiFePO4, 3,6 V ± 0,5 %, Unterspannungsabschaltung
4,15 V). R16 = 10 kΩ an PROG setzt 130 mA, den kleinsten Ladestrom des Bausteins (DS22191B, Tabelle 5-1). Der Akku an J2
speist den XIAO direkt über den 3V3-Pin; BAT und 5V des XIAO bleiben offen (sein Lader würde auf 4,2 V laden).
"""

from parts import GND, R0402, Netlist

PADS2_B = "pegel:SolderPads_1x02_B_1.8x1.8mm_P2.54mm"


def convert(base: Netlist) -> Netlist:
    n = Netlist()
    for p in base.parts:
        if p.ref == "C4":               # Eingangs-C entfällt: VDD hängt über Q2/Q3 (je ~50 mOhm) an C1/C2
            continue
        p.pins = {k: ("CHG_IN" if v == "XIAO_5V" else v) for k, v in p.pins.items()}
        if p.ref == "J6":
            p.pins["1"] = ""            # 5V des XIAO offen
            p.pins["3"] = "VBAT"        # XIAO läuft aus dem LiFePO4 über 3V3
        if p.ref == "Q2":               # zuerst Frost (COLD) am V5, dann Hitze (HOT) vor dem Lader: kürzere Wege
            p.pins = {"1": "COLD", "2": "V5", "3": "V5_CHG"}
        if p.ref == "Q3":
            p.pins = {"1": "HOT", "2": "V5_CHG", "3": "CHG_IN"}
        n.parts.append(p)
    g = "charge"
    pins = {"1": "CHG_IN", "2": "CHG_IN", "3": "VBAT", "4": "VBAT", "5": "", "6": "", "7": "", "8": GND, "9": GND,
            "10": "CHG_PROG", "11": GND}
    n.add("U3", "pegel:MCP73123", "pegel:DFN-10-1EP_3x3mm_P0.5mm_EP1.65x2.38mm", "MCP73123",
          "Microchip MCP73123-22SI/MF", pins, g, lcsc="C88544")                    # STAT offen
    n.r("R16", "10k", "CHG_PROG", GND, R0402, g)                                  # 130 mA
    n.c("C12", "10uF 6.3V 0402", "VBAT", GND, g)                                  # ≥ 1 µF am VBAT (Datenblatt 3.2)
    n.add("J2", "Connector_Generic:Conn_01x02", PADS2_B, "AKKU", "Lötpads unten: LiFePO4 1S",
          {"1": "VBAT", "2": GND}, g, hand=True)
    return n
