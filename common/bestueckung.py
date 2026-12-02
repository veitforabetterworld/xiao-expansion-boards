"""Bestückungsvariante einer Platine erzeugen: Layout der Basis, Werte aus design.py der Variante.

Aufruf (pft.py gen, KiCad-Python): python3 common/bestueckung.py <basis> <variante>
Liest <basis>/<basis>.kicad_pcb, setzt Wert jedes Bauteils aus <variante>/design.py (PARTS) und ersetzt
Texte laut TEXTE in design.py ({alt: neu}). Schreibt <variante>/<variante>.kicad_pcb (nicht in Git).
"""

import os
import runpy
import sys

import pcbnew

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
basis, variante = sys.argv[1:3]
sys.path.insert(0, os.path.join(REPO, "common"))
g = runpy.run_path(os.path.join(REPO, variante, "design.py"))
werte = {p.ref: p.value for p in g["PARTS"]}
texte = g.get("TEXTE", {})

b = pcbnew.LoadBoard(os.path.join(REPO, basis, basis + ".kicad_pcb"))
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref not in werte:
        raise SystemExit(f"{ref} fehlt in {variante}/design.py")
    fp.SetValue(werte[ref])
dr = b.Drawings()
for i in range(len(dr)):
    d = dr[i].Cast()
    if d.GetClass() == "PCB_TEXT" and d.GetText() in texte:
        d.SetText(texte[d.GetText()])
pcbnew.SaveBoard(os.path.join(REPO, variante, variante + ".kicad_pcb"), b)
