"""Kollisionspruefungen fuer gehaeuse.py: jede Pruefung muss leer sein (nur Flaechenkontakt erlaubt).

    python enclosure-100x70/pruefen.py                      # beide Hoehen und Dichtungen, t = 5, 10, 25, 40
    python enclosure-100x70/pruefen.py sender integriert 25 # nur diese Hoehe / Dichtung / Wandstaerke

Braucht platine_bauteile.json (gen_platine.py). Die Teile werden ohne Kammern geprueft (gleiche Aussen- und
Innenflaechen); dass die Kammern ueberall mindestens k_min Material zu Luft haben, pruefen die kammern_*.
"""
import os
import sys
import time

from build123d import Pos, extrude  # noqa: F401

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gehaeuse import Gehaeuse, platte  # noqa: E402

GRENZE = 0.01   # mm³ bzw. mm²


def vol(p):
    return 0.0 if p is None else abs(p.volume)


def schnitt(a, b):
    if a is None or b is None:
        return 0.0
    return vol(a & b)


def pruefungen(g):
    w, b, d = g.wand(False), g.boden(False), g.deckel(False)
    alle = w + b + d
    platine, zelle = g.platine_dummy(), g.zelle()
    yield "Teile gegen Platine und Zelle", lambda: schnitt(alle, platine + zelle)
    yield "Wand beim Aufsetzen", lambda: schnitt(w, g.einbau_sweep())
    yield "Gewindeschaft innen", lambda: schnitt(g.verschraubung_innen(), alle + platine + zelle)
    yield "Verschraubung aussen gegen Boden/Deckel", lambda: schnitt(g.verschraubung_aussen(), b + d)
    yield "Boden gegen Wand", lambda: schnitt(b, w)
    yield "Deckel gegen Wand", lambda: schnitt(d, w)
    yield "Zelle gegen Wand, Deckel, Platine", lambda: schnitt(zelle, w + d + platine)
    yield "Dichtnut unter Boden/Deckel", lambda: abs((g.nut(g.gw) - g.outer()).area)
    if g.dichtung_art == "integriert":
        tpu = g.wand_tpu()
        nut = platte(g.nut(g.gw), g.tb - 5, g.H - g.tb + 10)
        yield "TPU gegen PETG der Wand", lambda: schnitt(tpu, w)
        yield "Dichtlippen ausserhalb der TPU-Nut", lambda: vol((g.lippe(True) + g.lippe(False)) - nut)
        yield "Dichtlippe drueckt ins TPU (Soll > 0)", lambda: 0.0 if schnitt(g.lippe(True), tpu) > 1 else GRENZE * 2
    if g.k_n:
        yield "Kammern Wand", lambda: schnitt(g.kammern_wand(), g.wand_nicht_material(g.k_min))
        yield "Kammern Boden", lambda: schnitt(g.kammern_boden(), g.boden_nicht_material(g.k_min))
        yield "Kammern Deckel", lambda: schnitt(g.kammern_deckel(), g.deckel_nicht_material(g.k_min))


def main(argv):
    varianten = [a for a in argv if a in ("sender", "stapel")] or ["sender", "stapel"]
    dichtungen = [a for a in argv if a in ("schnur", "integriert")] or ["schnur", "integriert"]
    staerken = [float(a) for a in argv if a not in ("sender", "stapel", "schnur", "integriert")] or [5, 10, 25, 40]
    fehler = n = 0
    t0 = time.time()
    for v in varianten:
        for d in dichtungen:
            for t in staerken:
                g = Gehaeuse(v, t, dichtung=d)
                for name, f in pruefungen(g):
                    n += 1
                    x = f()
                    if x > GRENZE:
                        fehler += 1
                        print(f"FEHLER {v} {d} t={t:g}: {name}: {x:.3f}", flush=True)
                print(f"{v} {d} t={t:g}: geprueft", flush=True)
    print(f"{n} Pruefungen, {fehler} Fehler, {time.time() - t0:.0f} s")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
