"""Gemeinsamer Teil der Thermolader mit eigenem Ladeweg (xiao-charger-5v-battery, -12v-mains-battery, -12v-solar-battery).

Alles hinter dem 5-V-Knoten ist der Thermolader 5 V (thermolader5.py): Thermostat, Hitzeabschaltung, Heizung, mit denselben
Nummern und Widerstandswerten, aber kleineren Gehäusen, wo es sie als Basic/Preferred gibt (kleine()). Bei 12 V sitzt
davor je Variante ein Abwärtswandler statt Q1 und D1 (mains(), solar()).
"""

from parts import C0402, GND, R0402, R0805, SOT23, Netlist
from thermolader5 import netlist as thermolader5

PADS2_B = "pegel:SolderPads_1x02_B_1.8x1.8mm_P2.54mm"
WITHOUT = ("J1", "Q1", "D1")      # der 5-V-Eingang
TO_0402 = ("R1", "R3", "R4", "R5", "R6", "R8", "R9")    # R2 (30k) und R7 (2M) gibt es in 0402 nur als Extended
CAPS_0402 = {"C1": "10uF 6.3V 0402", "C2": "100nF 50V 0402", "C4": "10uF 6.3V 0402"}
HEATER = ("R19", "R20", "R21", "R22", "R23")             # 0805: je 0,08 W von 0,125 W


def kleine(ohne=()) -> Netlist:
    """Thermolader 5 V in kleinen Gehäusen (0402, Heizung 0805), ohne die Teile in `ohne`."""
    n = Netlist()
    for p in thermolader5().parts:
        if p.ref in ohne:
            continue
        if p.ref in TO_0402 or p.ref in HEATER:
            n.r(p.ref, p.value, p.pins["1"], p.pins["2"], R0402 if p.ref in TO_0402 else R0805, p.group)
        elif p.ref in CAPS_0402:
            n.c(p.ref, CAPS_0402[p.ref], p.pins["1"], p.pins["2"], p.group)
        else:
            n.parts.append(p)
    return n


def base(label: str) -> Netlist:
    n = kleine(WITHOUT)
    n.add("J1", "Connector_Generic:Conn_01x02", PADS2_B, label, "Lötpads unten: 12 V + GND",
          {"1": "VIN_RAW", "2": GND}, "input", hand=True)
    return n


def inductor(n: Netlist):
    n.add("L1", "Device:L", "pegel:L_4030_HandSolder", "22uH", "Sunlord SWPA4030S220MT (22 µH, LCSC C83472)",
          {"1": "BUCK_SW", "2": "V5"}, "buck", lcsc="C83472")


def diodes(n: Netlist, tvs: str, tvs_lcsc: str):
    # D2: Verpolschutz, nachts kein Strom ins Panel. AO3401A wie am 5-V-Lader ginge nicht, er hält nur 12 V am Gate.
    n.add("D2", "Device:D_Schottky", "Diode_SMD:D_SOD-323", "B5819WS", "B5819WS (40 V 1 A)",
          {"1": "VIN", "2": "VIN_RAW"}, "input", lcsc="C64886")
    n.add("D1", "Device:D_TVS", "Diode_SMD:D_SMF", tvs, tvs + " (200 W)", {"1": "VIN", "2": GND}, "input",
          lcsc=tvs_lcsc)
    n.add("D3", "Device:D_Schottky", "Diode_SMD:D_SOD-323", "B5819WS", "B5819WS (40 V 1 A)",
          {"1": "BUCK_SW", "2": GND}, "buck", lcsc="C64886")


def mains() -> Netlist:
    """Thermolader 12 V Netzteil (Stapel, unten): 9–15 V vom Netzteil, Li-Ionen am Lader des XIAO.

Hinter V5 ist alles der Thermolader 5 V (thermolader5.py). Davor ein TPS54331 (bis 28 V, absolut 30 V) auf
4,88 V (4,7 … 5,1 V). Nicht für Solarpanels: deren Leerlauf liegt bei Frost über seiner Grenze.
    """
    N = base("12V NETZTEIL")
    r, c, add = N.r, N.c, N.add

    # --- Eingang: SMF15A klemmt bei 24,4 V --------------------------------------------------------
    diodes(N, "SMF15A", "C19077509")
    c("C3", "10uF 50V 0805", "VIN", GND, "input")
    c("C5", "100nF 50V 0402", "VIN", GND, "input")

    # --- Wandler: TI SLVS839H ---------------------------------------------------------------------
    g = "buck"
    add("U2", "Regulator_Switching:TPS54331D", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "TPS54331", "TI TPS54331DR",
        {"1": "BUCK_BOOT", "2": "VIN", "3": "", "4": "BUCK_SS", "5": "BUCK_FB", "6": "BUCK_COMP", "7": GND,
         "8": "BUCK_SW"}, g, lcsc="C9865")            # EN offen = an
    inductor(N)
    c("C6", "100nF 50V 0402", "BUCK_BOOT", "BUCK_SW", g)
    c("C7", "47uF 6.3V 0805", "V5", GND, g)
    c("C9", "10nF 0402", "BUCK_SS", GND, g)            # Sanftanlauf 4 ms
    r("R10", "51k", "V5", "BUCK_FB", R0402, g)         # 0,8 V · (1 + 51k/10k) = 4,88 V
    r("R11", "10k", "BUCK_FB", GND, R0402, g)
    # Regelkreis (Gl. 16–28): C7 und C1 zusammen 10–30 µF wirksam, 1 mA … 0,6 A: 6–29 kHz, Phasenreserve >= 71 Grad
    r("R12", "8.2k", "BUCK_COMP", "COMP_RC", R0402, g)
    c("C10", "10nF 0402", "COMP_RC", GND, g)
    c("C11", "47pF 0402", "BUCK_COMP", GND, g)
    return N


def solar() -> Netlist:
    """Thermolader 12 V Solar (Stapel, unten): Panel der 12-V-Klasse (36 Zellen, Leerlauf bis 25 V), Li-Ionen am Lader des XIAO.

Hinter V5 ist alles der Thermolader 5 V (thermolader5.py). Davor ein TPS5430 (bis 36 V, absolut 40 V) auf
4,92 V und die Panelregelung Q5. Nicht für 12-V-Netzteile: unter ~14 V am Eingang lädt der XIAO hier nicht.
    """
    N = base("12V SOLAR")
    r, c, add = N.r, N.c, N.add

    # --- Eingang: ein 25-V-Panel hat bei -25 C ~29 V, SMF28A bricht erst ab 31,1 V durch ---------------
    diodes(N, "SMF28A", "C41376091")
    c("C3", "10uF 50V 0805", "VIN", GND, "input")      # bei 25 V noch ~3 µF, die Panelregelung bleibt ab 2,5 µF ruhig
    c("C5", "100nF 50V 0402", "VIN", GND, "input")

    # --- Wandler: TI SLVS632L, nur Keramik am Ausgang ----------------------------------------------
    g = "buck"
    add("U2", "Regulator_Switching:TPS5430DDA", "Package_SO:TI_SO-PowerPAD-8_ThermalVias", "TPS5430", "TI TPS5430DDAR",
        {"1": "BUCK_BOOT", "2": "", "3": "", "4": "BUCK_FB", "5": "", "6": GND, "7": "VIN", "8": "BUCK_SW", "9": GND},
        g, lcsc="C9864")                              # ENA offen = an (kein Teiler erlaubt)
    inductor(N)
    c("C6", "10nF 0402", "BUCK_BOOT", "BUCK_SW", g)    # muss 10 nF sein
    c("C7", "100uF 6.3V", "V5", GND, g)
    c("C8", "100uF 6.3V", "V5", GND, g)
    r("R10", "10k", "V5", "BUCK_FB", R0402, g)         # 1,221 V · (1 + 10k/3,3k) = 4,92 V
    r("R11", "3.3k", "BUCK_FB", GND, R0402, g)
    # Netz für Keramik (Abschnitt 7.2.3.2.2): 45–200 µF wirksam, L ±20 %: 6–33 kHz, Phasenreserve >= 49 Grad,
    # auch solange die Panelregelung leitet
    c("C9", "2.2nF 0402", "V5", "BUCK_FB", g)
    r("R12", "510", "BUCK_FB", "FB_RC", R0402, g)
    c("C10", "100nF 0402", "FB_RC", GND, g)
    c("C11", "150pF 0402", "BUCK_FB", GND, g)

    # --- Panelregelung: V5 folgt dem Panel ----------------------------------------------------------
    # V5 ~ 2,77 V + 0,106 · VIN, höchstens 4,92 V. Sinkt das Panel auf ~15 V, ist V5 bei 4,31 V: dort nimmt der
    # BQ25101 im XIAO den Ladestrom zurück (IN-DPM), das Panel bleibt nahe am besten Punkt. Kein Kondensator an die
    # Basis: er kostet bis zu 20 Grad Phasenreserve.
    g = "panel"
    add("Q5", "Device:Q_PNP", SOT23, "MMBT5401", "MMBT5401", {"1": "PV_DIV", "2": "PV_E", "3": "BUCK_FB"}, g,
        lcsc="C8326")
    r("R13", "56k", "VIN", "PV_DIV", R0402, g)
    r("R14", "15k", "PV_DIV", GND, R0402, g)
    r("R15", "10k", "V5", "PV_E", R0402, g)
    return N
