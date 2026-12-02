"""enclosure-100x70 – Aussengehaeuse fuer die Platinen 100 x 70 mm mit einer LiFePO4-Zelle IFR32700 (build123d).

Drei Teile, alle ohne Stuetzen druckbar:
  - Boden (Wandseite): traegt die Platine (4 Dome), die eingeklipste Zelle und die Wandlaschen; Druck stehend
  - Wand: Rahmen mit den Kabelverschraubungen; Druck aufrecht (hinterer Rand aufs Bett)
  - Deckel (Front): Platte; Druck stehend
Boden und Deckel je mit 4 M3-Zylinderschrauben aus Taschen an die Wand geschraubt (Einschmelzmuttern in den Ecken
des Wandrahmens, ausserhalb der Dichtung), beide Fugen mit einer TPU-Dichtschnur in der Nut des Wandrands gedichtet.
Kabelverschraubungen (lib/printable-cable-gland): 2 x M16 links (Solar/Netzteil, + und - getrennt), 1 x M20 rechts
(RS485 + 12 V); das Innengewinde ist in die Wand gedruckt, keine Kontermutter. Akku, Heizung, NTC und USB bleiben
innen; zum Programmieren den Deckel abnehmen.

Zwei Hoehen (variante): "sender" fuer xiao-sender-12v (XIAO direkt auf der Platine), "stapel" fuer
xiao-charger-12v-carrier mit xiao-rs485 und XIAO darauf. Nur die Wand haengt davon ab.
Daemmung (t): Wand, Boden und Deckel t mm stark; die Zahl der geschlossenen Luftkammern hintereinander folgt aus t
(25 mm: 7 Kammern, unter ~5,4 mm keine). Rechnung: python daemmung.py <t>.
Koordinaten: Platine x 0..100, y 0..70 (y nach oben, AKKU-Klemme oben), z = 0 Wandseite.
Material: PETG (boden, wand, deckel, gewindetest), TPU 95A (dichtung).

    python enclosure-100x70/gehaeuse.py -o build/step/boden.step teil='"boden"' t=25
    python tools/kicad/pft.py step              # alle Teile aus platinen.toml nach build/step/
    python enclosure-100x70/pruefen.py          # Kollisionspruefungen

Teile: wand, boden, deckel, dichtung (nur dichtung="schnur"), gewindetest, verschraubungen (Kabelverschraubungen
2 x M16, 1 x M20), baugruppe (Ansicht). Parameter: variante, t, dichtung ("schnur" | "integriert"), trennwand,
steg, filament (1 = nur die PETG-, 2 = nur die TPU-Objekte, als Einzelmaterial-Druck). Ausgabe je -o: .step (Geometrie) oder .3mf (mit Material je Teil und Slicer-Einstellungen).
"""
import json
import math
import os
import sys

from build123d import (Align, Box, Circle, Compound, Cone, Cylinder, Kind, Part, Polygon, Pos, Rectangle,
                       RectangleRounded, RegularPolygon, Rot, SlotCenterToCenter, Sketch, export_step, extrude,
                       offset)

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "lib", "printable-cable-gland"))
import cable_gland as cg  # noqa: E402

MIN = (Align.MIN, Align.MIN, Align.MIN)
MIN2 = (Align.MIN, Align.MIN)
ZMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def zyl(r, z0, h, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, h, align=ZMIN)


def platte(sk, z0, h):
    """2D-Grundriss sk von z0 bis z0 + h extrudieren."""
    return Pos(0, 0, z0) * extrude(sk, h)


def rr(x0, y0, w, h, r):
    """Rechteck ab linker unterer Ecke, Ecken mit Radius r (r <= 0: scharf)."""
    if r <= 0.01:
        return Pos(x0, y0) * Rectangle(w, h, align=MIN2)
    return Pos(x0, y0) * RectangleRounded(w, h, r, align=MIN2)


def tropfen(r):
    """Kreis mit 45-Grad-Dach in lokal +x (Kabelbohrung waagrecht gedruckt)."""
    s = r / math.sqrt(2)
    return Circle(r) + Polygon((0, 0), (s, -s), (r * math.sqrt(2), 0), (s, s), align=None)


class Gehaeuse:
    def __init__(self, variante="sender", t=25.0, kammern=True, trennwand=0.4, steg=0.84, dichtung="schnur"):
        assert variante in ("sender", "stapel"), "variante: sender oder stapel"
        assert t >= 5, "t mindestens 5 mm (Dichtnut im Wandrand)"
        assert dichtung in ("schnur", "integriert"), "dichtung: schnur oder integriert"
        # schnur: lose TPU-Dichtschnur in der Wandnut, lose Flachdichtungen unter den Verschraubungen.
        # integriert (Zweimaterialdruck PETG + TPU, z. B. Bambu H2D): Wandnut mit TPU gefuellt, Boden und Deckel
        # druecken mit einer PETG-Dichtlippe hinein; TPU-Ring aussen um jedes Gewinde statt Flachdichtung.
        self.dichtung_art = dichtung
        self.variante, self.t = variante, float(t)
        t = self.t

        # ---------------- Hauptmasse (mm) ----------------
        self.ix0, self.ix1 = -14.0, 114.0     # Innenraum x: je 14 mm fuer Kabel neben den Klemmen
        self.iy0, self.iy1 = -2.0, 112.0      # Innenraum y: Platine unten, Zelle oben
        self.iw, self.ih = self.ix1 - self.ix0, self.iy1 - self.iy0
        self.tb = self.tl = t                 # Boden, Deckel (ueberall gleich dicke Daemmung)
        self.ri = 1.0                         # Aussenkontur = Innenkontur + t
        self.ins_d, self.ins_l = 4.0, 6.4     # Einschmelzmutter M3 (z. B. M3 x 5,7, Aussen-D 4,6)
        self.gw, self.gd, self.g_in = 2.0, 2.0, 0.8   # Dichtungsnut
        self.sw, self.sh = 1.8, 2.6           # TPU-Dichtschnur (0,6 mm Verpressung)
        self.g_fillet = 1.5                   # Dichtbahn an den Ecken gerundet
        self.lippe_b, self.lippe_h = 1.0, 0.6     # integriert: PETG-Dichtlippe an Boden/Deckel, 0,6 mm ins TPU
        self.ring_tief, self.ring_vor = 1.0, 0.5  # integriert: TPU-Ring um die Gewinde, 1 mm versenkt, 0,5 mm vor

        # ---------------- Luftkammern ----------------
        # Schichtfolge von innen nach aussen: k_si | Kammer k_d | Trennwand k_s | ... | Kammer k_d | k_so
        self.k_s = trennwand  # Trennwand: 1 Linie (stehend gedruckt, also senkrecht); braucht Arachne im Slicer,
                              # der klassische Wandgenerator laesst Waende unter Linienbreite weg (3MF setzt Arachne)
        self.k_si = 1.2       # Innenhaut
        self.k_so = 1.6       # Aussenhaut (wasserdicht: 4 Linien / 8 Lagen)
        k_d_ziel = 2.6        # Kammern etwa so tief (unter ~6 mm leitet die Luft nur, jede Trennwand schirmt Strahlung)
        self.k_n = max(0, math.floor((t - self.k_si - self.k_so + self.k_s) / (k_d_ziel + self.k_s)))
        self.k_d = (t - self.k_si - self.k_so - (self.k_n - 1) * self.k_s) / self.k_n if self.k_n else 0.0
        assert self.k_n == 0 or self.k_d >= 2, "Kammern zu duenn"
        self.mit_k = kammern and self.k_n > 0
        self.k_rib = steg     # Stege zwischen den Trennwaenden: 2 Linien, druckt mit jedem Wandgenerator
        self.k_pitch_f = 50.0  # Stegabstand in Boden/Deckel: nur Stege, die stehend gedruckt senkrecht stehen
        self.k_pitch_w = 0.0  # Stege in der Wand (0 = keine: Trennwaende sind geschlossene Ringe)
        self.k_sleeve = 1.2   # Massivmaterial um Bohrungen, Nuten, Taschen (schliesst die Kammern)
        self.k_back = 1.2     # Massivschicht an den Dichtflaechen der Wand
        self.k_min = 1.0      # Pruefmass: Mindestwand zwischen Kammer und Luft

        # ---------------- Platine ----------------
        self.pcb_w, self.pcb_h, self.pcb_t = 100.0, 70.0, 1.6
        self.pcb_holes = [(4, 4), (96, 4), (4, 66), (96, 66)]
        self.standoff_h, self.standoff_d = 6.0, 6.5
        self.pcb_z = self.tb + self.standoff_h
        self.pcb_top = self.pcb_z + self.pcb_t
        bau_h = 29.2 if variante == "stapel" else 19.1   # hoechstes Bauteil ueber der Platine

        # ---------------- Zelle IFR32700 ----------------
        self.cell_d, self.cell_l, self.cell_x0 = 32.2, 71.0, 16.5
        self.cell_y = self.pcb_h + 6 + self.cell_d / 2
        self.cradle_base = 1.5
        self.cell_z = self.tb + self.cradle_base + self.cell_d / 2
        self.cradle_x = [self.cell_x0 + 10, self.cell_x0 + self.cell_l - 10]
        self.cradle_w, self.cradle_t, self.cradle_open = 10.0, 2.5, 0.4
        self.id = max(self.cradle_base + self.cell_d + 2.3, math.ceil(self.standoff_h + self.pcb_t + bau_h + 2))
        self.H = self.tb + self.id            # Innenseite Deckel; Dichtflaechen der Wand bei z = tb und z = H

        # ---------------- Verschraubung Boden/Deckel ----------------
        s = 6.0
        self.ohr_r = 5.5
        self.deck_pts = [(self.ix0 - s, self.iy0 - s), (self.ix1 + s, self.iy0 - s),
                         (self.ix0 - s, self.iy1 + s), (self.ix1 + s, self.iy1 + s)]
        self.pocket_d, self.pocket_floor = 6.2, 4.0
        self.pocket_h = max(0.0, t - self.pocket_floor)
        self.lug_l, self.lug_w, self.lug_hole, self.lug_slot, self.lug_r, self.lug_fillet = 16, 22, 4.8, 3, 3, 2
        self.lug_t = 5.0
        self.lug_x = (self.ix0 + self.ix1) / 2
        self.lug_slots = [(self.iy1 + t + self.lug_l / 2, 45), (self.iy0 - t - self.lug_l / 2, -45)]

        # ---------------- Durchfuehrungen ----------------
        # Innengewinde direkt in der Wand, von aussen so tief wie das Einschraubgewinde des Koerpers + 1 mm;
        # dahinter nur eine Kabelbohrung (oben 45-Grad-Dach). Aussen dichtet die Flachdichtung unter dem Bund.
        self.gland_z = self.tb + 18
        self.gland_cl = 0.4
        self.glands = [("L", 39.5, "M16"), ("L", 65.5, "M16"), ("R", 18.0, "M20")]
        assert self.glands[1][1] - self.glands[0][1] >= cg.spacing("M16"), "Solar-Verschraubungen zu dicht"
        self.antenne = False                   # True: Loch fuer SMA-Einbaubuchse oben rechts (externe Antenne)
        self.ant_d, self.ant_x, self.ant_z, self.ant_pocket = 7.0, 96.0, self.tb + 18, 8.4
        self.ant_wall = min(3.0, t)

        self.ohren = any(math.hypot(px - cx, py - cy) + self.ohr_r > t + self.ri - 0.5
                         for (px, py), (cx, cy) in zip(self.deck_pts, self._eckmitten()))

    # ---------------- Durchfuehrungs-Masse ----------------
    def gland_c(self, g):
        return cg.cfg(size=g[2], clearance=self.gland_cl)

    def gland_L(self, g):          # Gewindelaenge in der Wand
        c = self.gland_c(g)
        return min(self.t, c["L_e"] - c["gasket_t"] + 1)

    def gland_bore(self, g):       # Kabelbohrung hinter dem Gewinde
        return self.gland_c(g)["bore"] + 1

    def gland_innen(self, g):      # so weit ragt der Koerper bei duenner Wand innen vor
        c = self.gland_c(g)
        return max(0.0, c["L_e"] - c["gasket_t"] - self.t)

    # ---------------- 2D ----------------
    def _eckmitten(self):
        r = self.ri
        return [(self.ix0 + r, self.iy0 + r), (self.ix1 - r, self.iy0 + r),
                (self.ix0 + r, self.iy1 - r), (self.ix1 - r, self.iy1 - r)]

    def inner(self, d=0.0):
        """Innenkontur um d nach aussen versetzt."""
        return rr(self.ix0 - d, self.iy0 - d, self.iw + 2 * d, self.ih + 2 * d, self.ri + d)

    def outer(self, d=0.0):
        """Aussenkontur (Innenkontur + t, bei duenner Wand mit Augen um die Schrauben), um d versetzt."""
        s = self.inner(self.t + d)
        if not self.ohren:
            return s
        for p in self.deck_pts:
            s += Pos(*p) * Circle(self.ohr_r + d)
        return offset(offset(s, 2, kind=Kind.ARC), -2, kind=Kind.ARC)   # Augen mit Hohlkehle anschliessen

    def dicht(self, d):
        """Dichtbereich (Oeffnung, Ecken R g_fillet) um d nach aussen versetzt."""
        return rr(self.ix0 - d, self.iy0 - d, self.iw + 2 * d, self.ih + 2 * d, self.g_fillet + d)

    def nut(self, w, e=0.0):
        """Dichtnut der Breite w im Wandrand, um e vergroessert."""
        c = self.g_in + self.gw / 2
        return self.dicht(c + w / 2 + e) - self.dicht(c - w / 2 - e)

    def band(self, a, b):
        return self.inner(b) - self.inner(a)

    def kragen(self):              # Zentrierkragen an Boden und Deckel rundum entlang der Wand
        return self.inner(-0.4) - self.inner(-1.8)

    def boden2d(self):
        s = self.outer()
        for y in (self.iy0 - self.t - self.lug_l, self.iy1 + self.t - 0.01):
            s += rr(self.lug_x - self.lug_w / 2, y, self.lug_w, self.lug_l + 0.01, 0)
        s = offset(offset(s, self.lug_fillet, kind=Kind.INTERSECTION), -self.lug_fillet, kind=Kind.ARC)
        return offset(offset(s, -self.lug_r, kind=Kind.INTERSECTION), self.lug_r, kind=Kind.ARC)

    def rippen(self, k):
        """Stege in Boden/Deckel: laufen in Modell-x (= Druck-z bei stehend), also senkrecht im Druck; von Lage
        zu Lage um eine halbe Teilung versetzt -> kein durchgehender Steg durch die Daemmung."""
        off = (k % 2) * self.k_pitch_f / 2
        s = None
        for i in range(-8, 21):
            r = Pos(-200, i * self.k_pitch_f + off - self.k_rib / 2) * Rectangle(600, self.k_rib, align=MIN2)
            s = r if s is None else s + r
        return s

    def k_a(self, k):              # Abstand Kammer k von der Innenflaeche
        return self.k_si + k * (self.k_d + self.k_s)

    # ---------------- Wandrahmen ----------------
    def wand_lage(self, wand, pos, z):
        """Lokaler Rahmen einer Wand: Ursprung auf der Innenflaeche, +z nach aussen; lokal +x zeigt bei "L" nach
        oben (Druck-z), bei "R" und "O" nach unten -> Formen mit Dach in lokal +x werden mit oben() gedreht."""
        if wand == "L":
            return Pos(self.ix0, pos, z) * Rot(0, -90, 0)
        if wand == "R":
            return Pos(self.ix1, pos, z) * Rot(0, 90, 0)
        return Pos(pos, self.iy1, z) * Rot(-90, 0, 0) * Rot(0, 0, 90)

    @staticmethod
    def oben(wand):
        return Rot(0, 0, 0 if wand == "L" else 180)

    def verschraubung_loch(self, g, e=0.0):
        """Bohrung fuer eine Kabelverschraubung: Gewindebohrung von aussen (Laenge gland_L), dahinter
        Kabelbohrung. e > 0: Huelle um e vergroessert (Sperrbereich der Kammern, Pruefkoerper)."""
        c = self.gland_c(g)
        L = self.gland_L(g)
        zt = self.t - L
        r_maj = cg.thread_bore_d(g[2], self.gland_cl) / 2
        if e == 0:
            teile = zyl(r_maj, zt, L + 1)
        else:
            teile = zyl(r_maj + 0.3 + e, zt - c["P"] - e, L + c["P"] + 1 + 2 * e)
        if zt > 0:
            teile += platte(self.oben(g[0]) * tropfen(self.gland_bore(g) / 2 + e), -1 - e, zt + 1.01 + 2 * e)
        return self.wand_lage(g[0], g[1], self.gland_z) * teile

    def verschraubung_gewinde(self, g):
        """Gewindegaenge, die in die Gewindebohrung eingesetzt werden (Wand: erst Bohrung ab, dann Gaenge dazu)."""
        L = self.gland_L(g)
        return self.wand_lage(g[0], g[1], self.gland_z) * (Pos(0, 0, self.t - L) * cg.internal_thread(g[2], L, self.gland_cl))

    def dichtring(self, g, e=0.0, tief=None):
        """integriert: TPU-Ring aussen um das Gewinde (ersetzt die Flachdichtung unter dem Bund), lokal z = t
        Aussenflaeche. tief: wie weit in die Wand (Standard ring_tief); vorne steht er ring_vor ueber."""
        r_i = cg.thread_bore_d(g[2], self.gland_cl) / 2 + 0.5
        r_a = cg.flange_af(g[2]) / 2 - 0.2
        tief = self.ring_tief if tief is None else tief
        ring = zyl(r_a + e, self.t - tief - e, tief + self.ring_vor + 2 * e) - zyl(max(0.1, r_i - e), self.t - tief - e - 1, tief + self.ring_vor + 2 * e + 2)
        return self.wand_lage(g[0], g[1], self.gland_z) * ring

    def verschraubung_fase(self, g):
        """45-Grad-Einlauffase aussen am Gewinde (nach dem Einsetzen der Gaenge abziehen); Kegel wie in der
        Bibliothek genau bis zur Aussenflaeche, sonst vernetzen Gewinde und Fase nicht dicht."""
        c = self.gland_c(g)
        L = self.gland_L(g)
        kegel = cg._int_chamfers(self.t - L, L, c["D"], c["P"], c["depth"], self.gland_cl, cb=False, ct=True)[0]
        return self.wand_lage(g[0], g[1], self.gland_z) * kegel

    def antennen_loch(self, e=0.0):
        """SMA-Einbaubuchse: Loch durch die Aussenhaut, Sechskanttasche SW 8 von innen (Mutter aussen)."""
        t = self.t
        loch = zyl(self.ant_d / 2 + e, -1 - e, t + 2 + 2 * e)
        sk = RegularPolygon(self.ant_pocket / math.cos(math.radians(30)) / 2 + e, 6)
        loch += platte(sk, -1 - e, t - self.ant_wall + 1 + 2 * e)
        return self.wand_lage("O", self.ant_x, self.ant_z) * loch

    # ---------------- Wand ----------------
    def wand_luft(self, e=0.0):
        """Alle Hohlraeume der Wand (Nuten, Bohrungen), um e vergroessert. e = 0: wird abgezogen;
        e = k_sleeve: Sperrbereich fuer die Kammern; e = k_min: Pruefkoerper."""
        tb, H, gd = self.tb, self.H, self.gd
        luft = platte(self.nut(self.gw, e), tb - 1, gd + 1 + e)
        luft += platte(self.nut(self.gw, e), H - gd - e, gd + 1 + e)
        for (x, y) in self.deck_pts:
            luft += zyl(self.ins_d / 2 + e, tb - 1, self.ins_l + 1 + e, x, y)
            luft += zyl(self.ins_d / 2 + e, H - self.ins_l - e, self.ins_l + 1 + e, x, y)
        for g in self.glands:
            luft += self.verschraubung_loch(g, e)
            if self.dichtung_art == "integriert":
                luft += self.dichtring(g, e)
        if self.antenne:
            luft += self.antennen_loch(e)
        return luft

    def kammern_wand(self):
        """Geschlossene Luftkammern: k_n verschachtelte Ringe um den Innenraum, an beiden Raendern mit k_back zu."""
        k = None
        h = self.H - self.tb - 2 * self.k_back
        for i in range(self.k_n):
            a = self.k_a(i)
            sk = self.band(a, a + self.k_d)
            if self.k_pitch_w > 0:
                off = (i % 2) * self.k_pitch_w / 2
                x = self.ix0 + self.k_pitch_w / 2 + off
                while x <= self.ix1 - 3:
                    sk -= Pos(x - self.k_rib / 2, self.iy0 - self.t - 2) * Rectangle(self.k_rib, self.ih + 2 * self.t + 4, align=MIN2)
                    x += self.k_pitch_w
                y = self.iy0 + self.k_pitch_w / 2 + off
                while y <= self.iy1 - 3:
                    sk -= Pos(self.ix0 - self.t - 2, y - self.k_rib / 2) * Rectangle(self.iw + 2 * self.t + 4, self.k_rib, align=MIN2)
                    y += self.k_pitch_w
            p = platte(sk, self.tb + self.k_back, h)
            k = p if k is None else k + p
        return k - self.wand_luft(self.k_sleeve)

    def wand(self, mit_kammern=None):
        mit_kammern = self.mit_k if mit_kammern is None else mit_kammern
        w = platte(self.outer() - self.inner(), self.tb, self.H - self.tb)
        w -= self.wand_luft(0)
        if mit_kammern:
            w -= self.kammern_wand()
        for g in self.glands:
            w += self.verschraubung_gewinde(g)
            w -= self.verschraubung_fase(g)
        return w

    def dichtung(self):
        """schnur: lose TPU-Dichtschnur fuer die Wandnut (2 x drucken)."""
        return platte(self.nut(self.sw), 0, self.sh)

    def wand_tpu(self):
        """integriert: TPU in beiden Wandnuten (buendig mit dem Rand) und die Ringe um die Gewinde."""
        tpu = platte(self.nut(self.gw), self.tb, self.gd) + platte(self.nut(self.gw), self.H - self.gd, self.gd)
        for g in self.glands:
            tpu += self.dichtring(g)
        return tpu

    def lippe(self, unten):
        """integriert: PETG-Dichtlippe an Boden (unten) bzw. Deckel, drueckt lippe_h tief ins TPU der Wandnut."""
        z0 = self.tb if unten else self.H - self.lippe_h
        return platte(self.nut(self.lippe_b), z0 - (0.01 if unten else 0), self.lippe_h + 0.01)

    # ---------------- Boden ----------------
    def akkuhalter(self):
        """Sattel mit Rastoeffnung oben, Zelle wird eingedrueckt."""
        R, ct, cw = self.cell_d / 2, self.cradle_t, self.cradle_w
        h = None
        for x in self.cradle_x:
            x0 = x - cw / 2
            s = Pos(x0, self.cell_y - R - ct, self.tb - 0.01) * Box(cw, self.cell_d + 2 * ct, self.cell_z - self.tb + 0.01, align=MIN)
            s += Pos(x0, self.cell_y, self.cell_z) * Rot(0, 90, 0) * Cylinder(R + ct, cw, align=ZMIN)
            s -= Pos(x0 - 1, self.cell_y, self.cell_z) * Rot(0, 90, 0) * Cylinder(R, cw + 2, align=ZMIN)
            s -= Pos(x0 - 1, self.cell_y - (R + ct + 1), self.cell_z + self.cradle_open * R) * Box(cw + 2, 2 * (R + ct + 1), R + ct, align=MIN)
            h = s if h is None else h + s
        return h

    def boden_luft(self, e=0.0):
        luft = None
        for (x, y) in self.pcb_holes:
            c = zyl(self.ins_d / 2 + e, self.pcb_z - self.ins_l - e, self.ins_l + 1 + e, x, y)
            luft = c if luft is None else luft + c
        for (x, y) in self.deck_pts:
            luft += zyl(1.7 + e, -1 - e, self.tb + 2 + 2 * e, x, y)
            if self.pocket_h > 0:
                luft += zyl(self.pocket_d / 2 + e, -1 - e, 1 + self.pocket_h + 2 * e, x, y)   # auch nach oben um e
        return luft

    def plattenlagen(self, zi, richtung, grund, massiv):
        """Kammerlagen einer Platte; zi = Innenflaeche, richtung = +1 nach +z; massiv: nur in Lage 0 voll."""
        k = None
        for i in range(self.k_n):
            a = self.k_a(i)
            sk = grund - self.rippen(i)
            if i == 0:
                sk -= massiv
            z0 = zi + a if richtung > 0 else zi - a - self.k_d
            p = platte(sk, z0, self.k_d)
            k = p if k is None else k + p
        return k

    def kammern_boden(self):
        k = self.plattenlagen(self.tb, -1, self.outer(-self.k_so), self.nut(self.gw, 1.5))
        return k - self.boden_luft(self.k_sleeve)

    def boden(self, mit_kammern=None):
        mit_kammern = self.mit_k if mit_kammern is None else mit_kammern
        b = platte(self.outer(), 0, self.tb)
        b += platte(self.boden2d(), 0, self.lug_t)
        b += platte(self.kragen(), self.tb - 0.01, 2.01)
        for (x, y) in self.pcb_holes:
            b += zyl(self.standoff_d / 2, self.tb - 0.01, self.standoff_h + 0.01, x, y)
        b += self.akkuhalter()
        if self.dichtung_art == "integriert":
            b += self.lippe(True)
        b -= self.boden_luft(0)
        for (y, w) in self.lug_slots:
            b -= Pos(self.lug_x, y, -1) * extrude(Rot(0, 0, w) * SlotCenterToCenter(self.lug_slot, self.lug_hole), self.lug_t + 2)
        if mit_kammern:
            b -= self.kammern_boden()
        return b

    # ---------------- Deckel ----------------
    def deckel_luft(self, e=0.0):
        luft = None
        for (x, y) in self.deck_pts:
            c = zyl(1.7 + e, self.H - 1 - e, self.tl + 2 + 2 * e, x, y)
            if self.pocket_h > 0:
                c += zyl(self.pocket_d / 2 + e, self.H + self.pocket_floor - e, self.tl + 2 + e, x, y)
            luft = c if luft is None else luft + c
        return luft

    def kammern_deckel(self):
        k = self.plattenlagen(self.H, 1, self.outer(-self.k_so), self.nut(self.gw, 1.5))
        return k - self.deckel_luft(self.k_sleeve)

    def deckel(self, mit_kammern=None):
        mit_kammern = self.mit_k if mit_kammern is None else mit_kammern
        d = platte(self.outer(), self.H, self.tl)
        d += platte(self.kragen(), self.H - 2, 2.01)
        if self.dichtung_art == "integriert":
            d += self.lippe(False)
        d -= self.deckel_luft(0)
        if mit_kammern:
            d -= self.kammern_deckel()
        return d

    # ---------------- Pruefstueck ----------------
    def gewindetest(self):
        """Beide Gewinde in Druckausrichtung der Wand (Achse waagrecht), so lang wie in der Wand."""
        teile = None
        for i, size in enumerate(("M16", "M20")):
            c = cg.cfg(size=size, clearance=self.gland_cl)
            L = c["L_e"] - c["gasket_t"] + 1
            w = c["flange_af"] + 4
            x = i * (cg.spacing("M16") + 10)
            r_maj = cg.thread_bore_d(size, self.gland_cl) / 2
            achse = Pos(x, 0, w / 2) * Rot(-90, 0, 0)       # lokal z -> global +y (waagrecht)
            k = Pos(x - w / 2, 0, 0) * Box(w, L, w, align=MIN)
            k -= achse * zyl(r_maj, -0.5, L + 1)
            k += achse * cg.internal_thread(size, L, self.gland_cl)
            teile = k if teile is None else teile + k
        return teile

    # ---------------- Platzhalter, Ansicht ----------------
    def bauteile(self):
        """Huellquader der Bauteile aus platine_bauteile.json (gen_platine.py), z = 0 Oberseite Platine."""
        p = os.path.join(HIER, "platine_bauteile.json")
        if not os.path.isfile(p):
            raise SystemExit(f"{p} fehlt: python enclosure-100x70/gen_platine.py")
        return json.load(open(p, encoding="utf-8"))[self.variante]

    def platine_dummy(self):
        d = Pos(0, 0, self.pcb_z) * Box(self.pcb_w, self.pcb_h, self.pcb_t, align=MIN)
        for _, lo, hi in self.bauteile():
            d += Pos(lo[0], lo[1], self.pcb_top + lo[2]) * Box(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], align=MIN)
        return d

    def zelle(self):
        return Pos(self.cell_x0, self.cell_y, self.cell_z) * Rot(0, 90, 0) * Cylinder(self.cell_d / 2, self.cell_l, align=ZMIN)

    def einbau_sweep(self):
        """Raum, den die Wand beim Aufsetzen von vorn ueber Platine und Zelle ueberstreicht (0,3 mm Luft)."""
        zt = self.H + self.tl
        s = Pos(-0.3, -0.3, self.tb) * Box(self.pcb_w + 0.6, self.pcb_h + 0.6, zt, align=MIN)
        for _, lo, hi in self.bauteile():
            s += Pos(lo[0] - 0.3, lo[1] - 0.3, self.tb) * Box(hi[0] - lo[0] + 0.6, hi[1] - lo[1] + 0.6, zt, align=MIN)
        s += Pos(self.cell_x0 - 0.3, self.cell_y - self.cell_d / 2 - self.cradle_t - 0.3, self.tb) * Box(
            self.cell_l + 0.6, self.cell_d + 2 * self.cradle_t + 0.6, zt, align=MIN)
        return s

    def verschraubung_aussen(self):
        """Huelle der eingebauten Verschraubung aussen (1 mm Schluesselraum)."""
        h = None
        for g in self.glands:
            e = self.wand_lage(g[0], g[1], self.gland_z) * (Pos(0, 0, self.t) * cg.envelope(g[2], side="outside", wrench=1))
            h = e if h is None else h + e
        return h

    def verschraubung_innen(self):
        """Gewindeschaft, der bei duenner Wand innen vorsteht."""
        h = None
        for g in self.glands:
            if self.gland_innen(g) > 0:
                c = self.wand_lage(g[0], g[1], self.gland_z) * zyl(self.gland_c(g)["D"] / 2, -self.gland_innen(g), self.gland_innen(g))
                h = c if h is None else h + c
        return h

    def aussen(self, z0, z1, e):
        return Pos(-300, -300, -50) * Box(700, 700, 300, align=MIN) - platte(self.outer(-e), z0 + e, z1 - z0 - 2 * e)

    def wand_nicht_material(self, e):
        return (platte(self.inner(e), self.tb - 2, self.H - self.tb + 4) + self.aussen(self.tb, self.H, e)
                + self.wand_luft(e))

    def boden_nicht_material(self, e):
        return self.aussen(0, self.tb, e) + self.boden_luft(e)

    def deckel_nicht_material(self, e):
        return self.aussen(self.H, self.H + self.tl, e) + self.deckel_luft(e)

    def baugruppe(self):
        teile = [self.boden(), Pos(0, 0, 15) * self.dichtung(), Pos(0, 0, 30) * self.wand(),
                 Pos(0, 0, 45 + self.H - self.tb) * self.dichtung(), Pos(0, 0, 60) * self.deckel(), self.zelle()]
        for g in self.glands:
            teile.append(Pos(0, 0, 30) * self.wand_lage(g[0], g[1], self.gland_z) * (Pos(0, 0, self.t) * cg.mounted(g[2])))
        return Compound(children=teile)

    # ---------------- Druckausrichtung ----------------
    def stehend(self, p):
        """Boden und Deckel stehend auf der linken Kante (Kammern senkrecht, Bruecken nur ueber k_d)."""
        return Pos(0, 0, self.t - self.ix0) * Rot(0, -90, 0) * p

    def objekte(self, name):
        """Druckobjekte eines Teils in Druckausrichtung: [{name, teile: [{name, form, filament}], einstellungen}].
        Filament 1 = PETG, 2 = TPU 95A. Arachne, weil die 0,4-mm-Trennwaende sonst wegfallen."""
        arachne = {"wall_generator": "arachne"}
        integriert = self.dichtung_art == "integriert"

        def obj(n, teile, einst=None, anzahl=1):
            return [{"name": n if anzahl == 1 else f"{n} {i + 1}", "teile": teile, "einstellungen": einst or {}}
                    for i in range(anzahl)]

        if name == "wand":
            lage = Pos(0, 0, -self.tb)
            teile = [{"name": "Wand PETG", "form": lage * self.wand(), "filament": 1}]
            if integriert:
                teile.append({"name": "Dichtung TPU", "form": lage * self.wand_tpu(), "filament": 2})
            return obj(f"Wand {self.variante}", teile, arachne)
        if name == "boden":
            return obj("Boden", [{"name": "Boden PETG", "form": self.stehend(self.boden()), "filament": 1}], arachne)
        if name == "deckel":
            return obj("Deckel", [{"name": "Deckel PETG", "form": self.stehend(self.deckel()), "filament": 1}], arachne)
        if name == "dichtung":
            return obj("Dichtschnur", [{"name": "Dichtschnur TPU", "form": self.dichtung(), "filament": 2}], anzahl=2)
        if name == "gewindetest":
            return obj("Gewindetest Wand", [{"name": "Gewindetest PETG", "form": self.gewindetest(), "filament": 1}])
        if name == "verschraubungen":
            o = []
            for size, n in (("M16", 2), ("M20", 1)):
                koerper = [{"name": f"{size} Koerper PETG", "form": cg.body(size), "filament": 1}]
                if integriert:
                    koerper.append({"name": f"{size} Dichthuelse TPU", "form": cg.seal_inplace(size), "filament": 2})
                o += obj(f"{size} Koerper", koerper, anzahl=n)
                o += obj(f"{size} Hutmutter", [{"name": f"{size} Hutmutter PETG", "form": cg.cap(size), "filament": 1}], anzahl=n)
                if not integriert:
                    o += obj(f"{size} Dichthuelse", [{"name": f"{size} Dichthuelse TPU", "form": cg.seal(size), "filament": 2}], anzahl=n)
                    o += obj(f"{size} Flachdichtung", [{"name": f"{size} Flachdichtung TPU", "form": cg.gasket(size), "filament": 2}], anzahl=n)
            return o
        if name == "baugruppe":
            return obj("Baugruppe", [{"name": "Baugruppe", "form": self.baugruppe(), "filament": 1}])
        raise SystemExit(f"unbekanntes Teil: {name}")


FILAMENTE = [{"typ": "PETG", "farbe": "#2B2B2B"}, {"typ": "TPU", "farbe": "#D0D0D0"}]


def step_schreiben(datei, objekte):
    """Alle Objekte nebeneinander (x) als ein STEP, Teile mit Namen."""
    kinder, x = [], 0.0
    for o in objekte:
        formen = [t["form"] for t in o["teile"]]
        bb = Compound(children=formen).bounding_box()
        for t in o["teile"]:
            f = Pos(x - bb.min.X, -bb.min.Y, 0) * t["form"]
            f.label = f"{o['name']}: {t['name']}"
            kinder.append(f)
        x += bb.size.X + 10
    export_step(Compound(children=kinder), datei)


def argumente(argv):
    """-o datei.step [-o datei.3mf] name=wert … (Werte als JSON, wie pft.py step sie uebergibt)."""
    ausgabe, werte = [], {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "-o":
            ausgabe.append(argv[i + 1])
            i += 2
            continue
        k, _, v = a.partition("=")
        try:
            werte[k] = json.loads(v)
        except json.JSONDecodeError:
            werte[k] = v
        i += 1
    if not ausgabe:
        raise SystemExit(__doc__)
    return ausgabe, werte


if __name__ == "__main__":
    ausgabe, w = argumente(sys.argv[1:])
    teil = w.pop("teil", "baugruppe")
    nur = w.pop("filament", None)   # 1 = nur PETG-Objekte, 2 = nur TPU-Objekte, je als Filament 1 (Einzelmaterial)
    g = Gehaeuse(variante=w.pop("variante", "sender"), t=w.pop("t", 25), kammern=w.pop("kammern", True),
                 trennwand=w.pop("trennwand", 0.4), steg=w.pop("steg", 0.84), dichtung=w.pop("dichtung", "schnur"))
    if w:
        raise SystemExit(f"unbekannte Parameter: {', '.join(w)}")
    objekte = g.objekte(teil)
    filamente = FILAMENTE
    if nur is not None:
        objekte = [o for o in objekte if all(t["filament"] == nur for t in o["teile"])]
        if not objekte:
            raise SystemExit(f"{teil}: kein Objekt nur aus Filament {nur}")
        for o in objekte:
            for t in o["teile"]:
                t["filament"] = 1
        filamente = [FILAMENTE[nur - 1]]
    for o in objekte:
        for t in o["teile"]:
            if isinstance(t["form"], Part) and not t["form"].is_valid:
                print(f"WARNUNG: {o['name']}/{t['name']} ist kein gueltiger Volumenkoerper", file=sys.stderr)
    for datei in ausgabe:
        os.makedirs(os.path.dirname(os.path.abspath(datei)), exist_ok=True)
        if datei.lower().endswith(".3mf"):
            try:
                from pcb_fab_tools import dreimf
            except ImportError:
                sys.path.insert(0, os.path.join(os.path.dirname(HIER), "tools", "kicad"))
                from pcb_fab_tools import dreimf
            dreimf.schreiben(datei, objekte, filamente)
        else:
            step_schreiben(datei, objekte)
