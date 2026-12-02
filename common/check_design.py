"""Zusatzprüfung für pcb-fab-tools: vergleicht eine .kicad_pcb mit der Soll-Netzliste design.py daneben
(Bauteile, Werte, Netze). Ändert nichts.

    python common/check_design.py <platine>/<platine>.kicad_pcb      (KiCad-Python; pft.py check ruft es auf)

Exit-Code 1 und je Abweichung eine Zeile, wenn etwas nicht passt.
"""

import os
import runpy
import sys

import pcbnew


def differences(pcb_path):
    ordner = os.path.dirname(os.path.abspath(pcb_path))
    sys.path.insert(0, ordner)
    design = runpy.run_path(os.path.join(ordner, "design.py"))
    board = pcbnew.LoadBoard(pcb_path)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    parts = {p.ref: p for p in design["PARTS"]}
    bad = [f"{ref}: auf der Platine, aber nicht in design.py" for ref in sorted(set(fps) - set(parts))]
    for ref, p in parts.items():
        fp = fps.get(ref)
        if fp is None:
            bad.append(f"{ref}: fehlt auf der Platine")
            continue
        if fp.GetValue() != p.value:
            bad.append(f"{ref}: Wert {fp.GetValue()} statt {p.value}")
        for num, net in p.pins.items():
            if not net:
                continue
            pads = [pad for pad in fp.Pads() if pad.GetNumber() == num]
            if not pads or any(pad.GetNetname() != net for pad in pads):
                bad.append(f"{ref}.{num}: nicht an {net}")
    return bad


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    bad = differences(sys.argv[1])
    for line in bad:
        print(line)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
