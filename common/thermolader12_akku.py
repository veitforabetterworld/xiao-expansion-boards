"""Eigener Ladeweg der Thermolader (xiao-charger-5v-battery, -12v-mains-battery, -12v-solar-battery).

Der Li-Ionen-Akku hängt an J2 und parallel an den BAT-Pads des XIAO. Per USB lädt weiter der XIAO, im Feld lädt der
TP4054 aus V5 mit 100 mA. Der 5V-Pin des XIAO bleibt offen, damit USB nicht in V5 und die Heizung speist.

Statt der Schalter Q2/Q3 hängt der Programmierwiderstand als R16/R17 an den Ausgängen COLD und HOT des LM393. R8/R9 sind
dafür 4,7 kΩ, die Schwellen liegen bei 2,6/4,4 °C und 42,1/37,8 °C.
Simulation und offene Punkte: verify/tp4054/report/tp4054-12v.md.
"""

from parts import GND, R0402, Netlist

PADS2_B = "pegel:SolderPads_1x02_B_1.8x1.8mm_P2.54mm"
WITHOUT = ("Q2", "Q3", "C4")


def convert(base: Netlist) -> Netlist:
    """Thermolader mit Lader des XIAO (thermolader5/thermolader12) auf den TP4054 umstellen."""
    n = Netlist()
    for p in base.parts:
        if p.ref in WITHOUT:
            continue
        if p.ref in ("R8", "R9"):
            n.r(p.ref, "4.7k", p.pins["1"], p.pins["2"], R0402, p.group)
            continue
        if p.ref == "J6":
            p.pins["1"] = ""            # 5V des XIAO offen
        n.parts.append(p)

    g = "charge"
    n.add("U3", "Battery_Management:TP4054", "Package_TO_SOT_SMD:SOT-23-5", "TP4054", "TP4054-42-SOT25R",
          {"1": "", "2": GND, "3": "VBAT", "4": "V5", "5": "CHG_PROG"}, g, lcsc="C32574")   # CHRG offen
    # R16 || R17 = 9 kΩ sind der Programmierwiderstand, solange COLD und HOT low sind (~100 mA). Geht ein Ausgang hoch,
    # zieht sein Pull-up PROG über 2 V: der TP4054 schaltet ab.
    n.r("R16", "18k", "CHG_PROG", "COLD", R0402, g)
    n.r("R17", "18k", "CHG_PROG", "HOT", R0402, g)
    n.add("J2", "Connector_Generic:Conn_01x02", PADS2_B, "AKKU", "Lötpads unten: Li-Ionen, parallel zu BAT am XIAO",
          {"1": "VBAT", "2": GND}, g, hand=True)
    return n
