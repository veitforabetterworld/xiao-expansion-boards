#!/usr/bin/env bash
# Nach dem Klonen und nach jedem Pull ausführen: holt die Submodule, richtet den Commit-Hook ein
# und prüft, ob die Werkzeuge da sind. Ändert nichts außerhalb des Repos.
set -euo pipefail
cd "$(dirname "$0")"

git submodule sync --recursive --quiet
git submodule update --init --recursive
python3 tools/kicad/pft.py hook

python3 - <<'EOF'
import importlib.util, os, shutil, subprocess, sys
sys.path.insert(0, "tools/kicad")
from pcb_fab_tools import kicad

def zeile(ok, was, info):
    print(f"  {'✅' if ok else '❌'} {was:<28} {info}")

print("\nWerkzeuge:")
zeile(sys.version_info >= (3, 11), "Python 3.11+", sys.version.split()[0])
try:
    cli = kicad.cli()
    v = subprocess.run([*cli, "version"], capture_output=True, text=True).stdout.strip()
    zeile(v.startswith("10."), "KiCad 10 (kicad-cli)", v or " ".join(cli))
except SystemExit as e:
    zeile(False, "KiCad 10 (kicad-cli)", str(e))
py = kicad.python()
zeile(py is not None, "KiCad-Python (pcbnew)", " ".join(py) if py else "KICAD_PYTHON setzen")
m = kicad.modelle()
zeile(m is not None, "KiCad-3D-Modelle", m or "für Bilder/STEP: KICAD10_3DMODEL_DIR setzen")
spice = shutil.which("ngspice")
zeile(bool(spice), "ngspice (nur verify/)", spice or "nicht gefunden")
for mod in ("build123d", "bd_warehouse"):
    zeile(importlib.util.find_spec(mod) is not None, f"{mod} (Gehäuse-STEP)", "")
for mod in ("cascadio", "trimesh"):
    zeile(importlib.util.find_spec(mod) is not None, f"{mod} (Gehäuse-Prüfung)", "")
for mod in ("numpy", "matplotlib"):
    zeile(importlib.util.find_spec(mod) is not None, f"{mod} (nur verify/)", "")
EOF
