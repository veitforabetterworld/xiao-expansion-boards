# xiao-expansion-boards

Platinen für Seeed-XIAO-Boards (gleiche Leisten und Belegung, z. B. XIAO nRF52840, nRF54L15, ESP32-C3/-C6/-S3):

- **Lader** für Li-Ionen- und LiFePO4-Akkus aus USB-/Solar-5-V, 12-V-Netzteil, 12-V-Solarpanel oder kleinen Solarzellen, mit Frostschutz bzw. Temperatursicherung
- **RS485-Adapter** mit geschaltetem 5-, 12- oder 24-V-Ausgang für ein RS485-Gerät
- **Trägerplatinen** 100 × 70 mm mit Schraubklemmen und ein **druckbares, wärmegedämmtes Gehäuse** dazu

Entwickelt und geprüft mit dem XIAO nRF52840 und dem Wio-SX1262 (LoRa). Welcher XIAO wozu passt:

- **Li-Ionen-Lader** (`*-battery`, `xiao-sender-5v`): Der Akku hängt an den BAT-Pads des XIAO. Die fehlen beim XIAO RP2040 und SAMD21.
- **LiFePO4-Lader** (`*-lifepo4`, `xiao-charger-12v-carrier`, `xiao-sender-12v`): Der Akku speist den XIAO über den 3V3-Pin, ohne eigenen Wandler. Das verträgt nur der XIAO nRF52840 (auch Sense): Sein Regler SGM2040 sperrt Rückstrom (0,4 µA). Nicht verwenden mit XIAO nRF52840 Plus (TLV733P), ESP32-C3 (TLV757P) und SAMD21 (XC6206, speist auch den 5V-Pin). Bei den übrigen erst den Schaltplan prüfen.

## Platinen

Die Stapel-Platinen sitzen unter dem XIAO: unten ein Lader, darüber eine RS485-Platine, oben der XIAO. Alle sind geroutet.

### Lader (Stapel unten)

| Laden aus | Li-Ion | LiFePO4 |
|---|---|---|
| **5 V** · 0,4 W<br>USB-C-Netzteil oder 5-V-Solarpanel | <img src="bilder/xiao-charger-5v-battery.png" width="100"><br>[`xiao-charger-5v-battery`](xiao-charger-5v-battery/)<br>21 × 17,8 mm | <img src="bilder/xiao-charger-5v-lifepo4.png" width="100"><br>[`xiao-charger-5v-lifepo4`](xiao-charger-5v-lifepo4/)<br>26 × 17,8 mm |
| **12-V-Netzteil** · 0,4 W<br>9–15 V | <img src="bilder/xiao-charger-12v-mains-battery.png" width="100"><br>[`xiao-charger-12v-mains-battery`](xiao-charger-12v-mains-battery/)<br>22 × 17,8 mm | <img src="bilder/xiao-charger-12v-mains-lifepo4.png" width="100"><br>[`xiao-charger-12v-mains-lifepo4`](xiao-charger-12v-mains-lifepo4/)<br>27 × 17,8 mm |
| **12-V-Solarpanel** · 0,4 W<br>36 Zellen, Leerlauf ≤ 25 V | <img src="bilder/xiao-charger-12v-solar-battery.png" width="100"><br>[`xiao-charger-12v-solar-battery`](xiao-charger-12v-solar-battery/)<br>23,8 × 17,8 mm | <img src="bilder/xiao-charger-12v-solar-lifepo4.png" width="100"><br>[`xiao-charger-12v-solar-lifepo4`](xiao-charger-12v-solar-lifepo4/)<br>28,9 × 17,8 mm |
| **Kleine Solarzellen** · NEH2000BY, 0,04–2 mW<br>1–3 × SM141K04LV, Raumlicht | – | <img src="bilder/xiao-charger-solar-lifepo4.png" width="100"><br>[`xiao-charger-solar-lifepo4`](xiao-charger-solar-lifepo4/)<br>21 × 17,8 mm |
| **Solarzellen, mehr Leistung** · NEH7100, 0,015–50 mW<br>1–3 × SM141K04LV | – | <img src="bilder/xiao-charger-solar-neh7100.png" width="100"><br>[`xiao-charger-solar-neh7100`](xiao-charger-solar-neh7100/)<br>21 × 17,8 mm<br>⚠️ ungetestet |

- **Li-Ion:** TP4054 mit 100 mA, der Akku hängt parallel an den BAT-Pads des XIAO.
- **LiFePO4:** MCP73123 mit 130 mA bzw. NEH2000BY bzw. NEH7100 bei den Solarzellen. Der Akku speist den XIAO über den 3V3-Pin, deshalb nur mit dem XIAO nRF52840.
- **Temperatur:** Die Lader mit 5 V und 12 V heizen den Akku bei Frost und sperren das Laden bei Frost und Hitze. Die beiden Solarzellen-Lader sperren nur das Laden, sie haben keine Heizung.
- **Leistung:** ungefähre Ladeleistung bei 4,0 V (Li-Ion) bzw. 3,4 V (LiFePO4). Beim NEH2000BY und NEH7100 der Eingangsbereich des Chips laut Datenblatt, nicht an der Platine gemessen.

### RS485 (Stapel Mitte)

Schaltet über D0 die Versorgung für ein RS485-Gerät, ausgelegt auf 13 mA. Gleiches Layout, die Varianten unterscheiden sich nur in der Bestückung.

| Platine | Versorgung des Geräts | Strom aus 3V3 bei 13 mA | Bauform (mm) |
|---|---|---|---|
| <img src="bilder/xiao-rs485.png" width="100"><br>[`xiao-rs485`](xiao-rs485/) | 12 V | ~61 mA | 21 × 17,8 |
| <img src="bilder/xiao-rs485-5v.png" width="100"><br>[`xiao-rs485-5v`](xiao-rs485-5v/) | 5 V | ~23 mA | 21 × 17,8 |
| <img src="bilder/xiao-rs485-24v.png" width="100"><br>[`xiao-rs485-24v`](xiao-rs485-24v/) | 24 V (25,9 V) | ~120 mA | 21 × 17,8 |

### Ältere Trägerplatinen

100 × 70 mm bzw. 58 × 46 mm mit Schraubklemmen. `xiao-charger-12v-carrier` trägt eine RS485-Platine und den XIAO, die beiden Sender haben alles auf einer Platine.

| Platine | Funktion | Eingang | Akku · Lader | Bauform (mm) | Stand |
|---|---|---|---|---|---|
| <img src="bilder/xiao-charger-12v-carrier.png" width="100"><br>[`xiao-charger-12v-carrier`](xiao-charger-12v-carrier/) | Lader, Frostschutz | 12 V Panel/Netzteil | LiFePO4 · eigener<br>1,7 W | 100 × 70 | ✅ geroutet |
| <img src="bilder/xiao-sender-12v.png" width="100"><br>[`xiao-sender-12v`](xiao-sender-12v/) | Lader, Frostschutz, RS485 + 12 V | 12 V Panel/Netzteil | LiFePO4 · eigener<br>1,7 W | 100 × 70 | 🧊 eingefroren |
| <img src="bilder/xiao-sender-5v.png" width="100"><br>[`xiao-sender-5v`](xiao-sender-5v/) | Lader, Frostschutz, RS485 + 12 V | 5 V | Li-Ion · XIAO<br>0,2–0,4 W | 58 × 46 | 🧊 eingefroren |

Ladeleistung bei `xiao-sender-5v` je nach P0.13 des XIAO nRF52840. Eingefroren: Die Platine wird nur noch von Hand gepflegt.

## Verdrahtung

Alle Platinen stecken über die XIAO-Leisten J5/J6 (USB-C nach rechts) aufeinander bzw. tragen den XIAO. Außen kommt nur dran, was die Tabellen nennen.

**`xiao-rs485`, `xiao-rs485-5v`, `xiao-rs485-24v`**

| Anschluss | Was dran kommt |
|---|---|
| J3 A / B | RS485-Bus A und B |
| J3 GND / 12V (5V, 24V) | Versorgung des RS485-Geräts, geschaltet über D0, ausgelegt auf 13 mA |

`-5v` und `-24v` sind Bestückungsvarianten: gleiches Layout, andere Werte (R9/R10, C10, D5, bei 24 V auch C4). Die `.kicad_pcb` erzeugt `common/bestueckung.py` aus `xiao-rs485` (`pft.py gen`), bearbeitet wird nur `xiao-rs485`.

- **5 V** (4,93 V): für 5-V-Geräte (nicht für reine 3,3-V-Geräte); 5–30-V-Sensoren laufen damit sparsamer. Bei 13 mA zieht der Wandler etwa 23 mA aus 3V3 statt 61 mA.
- **24 V** (25,9 V, höchstens etwa 26,8 V): für Geräte mit 18–30 V. Bei 13 mA zieht der Wandler etwa 120 mA aus 3V3. Mit dem Funk zusammen reicht der Regler des XIAO (280 mA) nur knapp, deshalb erst senden, wenn der Ausgang wieder aus ist.
- **12 V:** Die meisten Pegel- und Drucksonden laufen mit 9–36 V.

**`xiao-charger-5v-battery`, `xiao-charger-12v-mains-battery`, `xiao-charger-12v-solar-battery`** (Lötpads auf der Unterseite)

| Anschluss | Was dran kommt |
|---|---|
| J1 + / − | 5 V aus USB-C-Netzteil oder 5-V-Solarpanel (`5v`), 9–15-V-Netzteil (`mains`) oder 12-V-Solarpanel, 36 Zellen, Leerlauf ≤ 25 V (`solar`) |
| J4 NTC | NTC 10 kΩ B3950, am Akku befestigt, Polung egal |
| J2 + / − | Li-Ionen-Akku 1S |
| BAT+ am XIAO | Draht zu J2 + (Akku parallel am XIAO) |

**`xiao-charger-5v-lifepo4`, `xiao-charger-12v-mains-lifepo4`, `xiao-charger-12v-solar-lifepo4`** (Lötpads auf der Unterseite)

| Anschluss | Was dran kommt |
|---|---|
| J1 + / − | wie bei den Li-Ionen-Ladern darüber |
| J4 NTC | NTC 10 kΩ B3950, am Akku befestigt, Polung egal |
| J2 + / − | LiFePO4 1S (3,2 V) |

BAT am XIAO bleibt frei, der XIAO läuft aus dem Akku über den 3V3-Pin. Nur mit XIAO nRF52840 (Sense), siehe oben.

- **Lader:** MCP73123, 3,6 V ± 0,5 %, 130 mA (R16 = 10 kΩ, kleinster Ladestrom des Bausteins). Er lädt erst ab 4,15 V an V5 (Unterspannungsabschaltung).
- **Temperatur:** wie bei den Li-Ionen-Ladern: Q2 trennt den Lader unter ~2,5 °C (wieder ab ~4,6 °C), dann heizen R19–R23 aus dem Eingang; Q3 trennt über ~42 °C (wieder unter ~37 °C). LiFePO4 darf von 0 bis 45 °C geladen werden.
- **USB:** wie bei `xiao-charger-solar-lifepo4`: Mit USB legt der SGM2040 3,3 V an den Akku und lädt ihn ungeregelt, wenn er darunter liegt. Zum Flashen den Akku abklemmen oder USB nur kurz anstecken. Den Akku nie an die BAT-Pads des XIAO löten.
- **Spannungsgrenzen:** Voll geladen liegen bis 3,62 V am 3V3-Pin. Der nRF52840 ist bis 3,6 V spezifiziert, absolut bis 3,9 V.
- **Länge:** 5,08 mm länger als die Li-Ionen-Lader, für MCP73123, Q2 und Q3 rechts neben dem LM393.

**`xiao-charger-12v-carrier`, `xiao-sender-12v`** (Schraubklemmen 5,08 mm)

| Anschluss | Was dran kommt |
|---|---|
| J1 SOLAR/12V | 12-V-Solarpanel (Leerlauf ≤ 25 V) oder 12-V-Netzteil |
| JP2 NETZTEIL | Steckbrücke gesteckt bei Netzteil, offen bei Solarpanel |
| J2 AKKU | LiFePO4 1S (3,2 V), rückstellende Sicherung (z. B. RUEF300) im Pluskabel direkt am Akku |
| J4 H+ / H− | Heizwiderstand 68 Ω 10 W am Akku |
| J4 NTC / NTC | NTC 10 kΩ B3950 am Akku |
| J3 V+ / V− / A / B | nur `xiao-sender-12v`: 12 V (≤ 30 mA, geschaltet über D0), GND, RS485 A und B |

BAT am XIAO bleibt hier frei, der XIAO läuft aus dem Akku über den 3V3-Pin.

**`xiao-charger-solar-lifepo4`** (Lötpads auf der Unterseite, Proof of Concept für einen Sensor mit Raumlicht-Ladung)

| Anschluss | Was dran kommt |
|---|---|
| J1 SOLAR + / − | 1–3 Solarzellen ANYSOLAR SM141K04LV parallel (Leerlauf in der Sonne ≤ 2,76 V) |
| J2 AKKU + / − | LiFePO4-Zelle IFR14500 (3,2 V) |

BAT am XIAO bleibt frei, der XIAO läuft aus dem Akku über den 3V3-Pin (geschaltet über Q3).

- **Lader:** NEH2000BY, Spannungsverdoppler mit MPPT für 35 µW bis 2 mW. Ladeschluss über S-1000C33: Laden aus ab 3,37–3,57 V, wieder an unter 3,27–3,33 V.
- **Tiefentladeschutz:** S-1000C28 trennt den XIAO unter 2,77–2,83 V und schaltet ihn ab 2,86–3,03 V wieder zu. So bleibt der Akku über der Startspannung des NEH2000BY (2,5 V typisch, 2,7 V maximal).
- **Temperatursicherung (optional):** TMP390A2 (U4) sperrt das Laden unter 0 °C (wieder ab 5 °C) und über 50 °C (wieder unter 45 °C), Genauigkeit ±1,5 °C. Der XIAO läuft weiter, denn LiFePO4 darf von −20 bis 60 °C entladen werden. Bei Frost oder Hitze ziehen die Open-Drain-Ausgänge TEMP_OK auf GND, dann legt Q4 DISABLE an VBAT. U2 treibt DISABLE über R4 (2 MΩ), damit Q4 sich gegen U2 durchsetzt. Gemessen wird die Temperatur der Platine, deshalb die Zelle dicht an die Platine legen.
- **Ohne Temperatursicherung:** U4, R1, R2, R3 und Q4 in KiCad als DNP markieren (Footprint-Eigenschaft „Nicht bestücken“), dann fehlen sie in BOM und CPL. R4 bleibt bestückt und verbindet U2 allein mit DISABLE. Der Eingang hat laut Datenblatt keinen Pull-Widerstand.
- **Ruhestrom der Platine:** mit Sicherung 1,8 µA typisch, höchstens 4,1 µA (NEH2000BY 625/1150 nA, je S-1000 350/900 nA, TMP390 500/1000 nA, Leckstrom an R3 höchstens 100 nA). Ohne Sicherung 1,3 µA typisch, höchstens 3,0 µA. Bei 3,2 V sind das 5,8 µW bzw. 4,2 µW. Bei Frost oder Hitze fließen zusätzlich 1,6 µA durch R3 und, solange der Akku nicht voll ist, 1,6 µA durch R4. Eine SM141K04LV liefert bei 300 lx geschätzt 20–30 µW.
- **Abweichung vom Datenblatt:** TI empfiehlt für den TMP390 Pull-ups von 1–20 kΩ und 100 nF direkt am Chip. R3 hat 2 MΩ, damit bei Frost oder Hitze nicht 330 µA fließen. Der Ausgangsleckstrom (höchstens 0,1 µA) senkt TEMP_OK dabei um höchstens 0,2 V, Q4 bleibt aus. Die 100 nF fehlen aus Platzgründen, U4 hängt über rund 12 mm Leiterbahn an C1 (2,2 µF).
- **Reihenfolge:** zuerst den Akku anlöten, dann die Solarzellen. Ohne Akku dürfen am Solareingang höchstens 2 V anliegen (Datenblatt NEH2000BY).
- **Akku beim Einbau:** mindestens 3,0 V. Darunter startet der Lader eventuell nicht (über 2,7 V startet er sicher), und der XIAO bleibt bis 2,86–3,03 V abgeschaltet.
- **Nur passende Zellen:** Der Leerlauf der Zellen muss unter VBAT + 0,3 V bleiben, bei einem Akku mit 2,8 V also unter 3,1 V. Keine 5-V-Zellen anschließen.
- **USB:** Der XIAO nRF52840 erzeugt 3,3 V mit einem SGM2040; ältere Schaltpläne zeigen einen TLV733P. Der SGM2040 sperrt Rückstrom (0,4 µA, wenn VOUT > VIN), deshalb ist die Speisung über 3V3 ohne USB in Ordnung. Mit USB legt der Regler 3,3 V an den Akku. Liegt der Akku darunter, lädt ihn der Regler ungeregelt bis zu seiner Strombegrenzung und wird dabei heiß. Zum Flashen deshalb den Akku abklemmen oder USB nur kurz und mit vollem Akku anstecken. Den Akku nie an die BAT-Pads des XIAO löten: Dessen Lader lädt auf 4,2 V.
- **Spannungsgrenzen:** Der Ladeschluss liegt bei höchstens 3,57 V, unter den 3,6 V, die der nRF52840 als VDD verträgt.
- **Bestückung:** Basic bei JLCPCB sind C1/C2 (C23630), R3/R4 2M 0603 (C22976) und Q1–Q4; Extended sind auch C3 5,6 nF (C1628, Wert laut Datenblatt NEH2000BY), TMP390A2DRLR (C5219772, vorrätig), R1 4,42k (C52269) und R2 21,5k (C25872, beide E96 für die Temperaturschwellen, kein Basic-Ersatz); NEH2000BY, S-1000C33 (SNT-4A) und S-1000C28 (SOT-23-5, den SNT-4A führt JLCPCB nicht) sind Extended und waren am 30.11.2026 nicht vorrätig (Vorbestellung). Den NEH2000BYJ gibt es auch bei DigiKey. Das 3D-Modell des SNT-4A (U2) ist selbst erzeugt ([`common/pegel.3dshapes/snt4a.py`](common/pegel.3dshapes/snt4a.py)); die Drehung von U2 in der JLC-Vorschau prüfen.

**`xiao-charger-solar-neh7100`** (Lötpads auf der Unterseite, **noch nicht gebaut und nicht getestet**)

| Anschluss | Was dran kommt |
|---|---|
| J1 SOLAR + / − | 1–3 Solarzellen ANYSOLAR SM141K04LV parallel |
| J2 AKKU + / − | LiFePO4-Zelle IFR14500 (3,2 V) |

Wie `xiao-charger-solar-lifepo4`, aber mit dem Lader NEH7100 (wie bei sumpsense) für einen größeren Leistungsbereich. USB-Hinweise, Reihenfolge beim Anlöten und die Einschränkung auf den XIAO nRF52840 gelten wie dort.

- **Lader:** NEH7100BUHP, Konfiguration fest verdrahtet wie bei sumpsense: Ladeschluss 3,5 V, LDO im Bypass.
- **Tiefentladeschutz:** S-1000C28 schaltet LDOEN und soll den XIAO unter 2,77–2,83 V trennen (wieder an ab 2,86–3,03 V).
- **Temperatursicherung (optional):** TMP390A2 sperrt das Laden unter 0 °C und über 50 °C über DISABLE; R4 (1 MΩ) zieht DISABLE sonst auf GND. Ohne Sicherung U4, R1, R2, R3 und Q4 als DNP markieren.
- **Am Muster prüfen:** ob der XIAO bei DISABLE = high versorgt bleibt, ob LDOEN den Ausgang im Bypass trennt, und die Pin-Konfiguration HC4..HC0. Ruhestrom nicht gemessen.
- **Layout:** automatisch mit eigenem Router erstellt; DRC in KiCad ohne Fehler und ohne offene Verbindungen, eine Warnung (U1-Footprint lokal angepasst).
- **Bestellen:** Verfügbarkeit von NEH7100 und S-1000C28 vorher prüfen, in der JLC-Vorschau die Drehung der ICs und von Q4 kontrollieren.
- **Bild:** vereinfachte Zeichnung aus der `.kicad_pcb`, kein KiCad-3D-Rendering.

**`xiao-sender-5v`**

| Anschluss | Was dran kommt |
|---|---|
| J1 + / − | 5 V (USB-C-Netzteil oder 5-V-Solarpanel) |
| J3 A / B / GND / 12V | RS485-Bus und 12-V-Versorgung des RS485-Geräts |
| L1 / VBAT | Draht an BAT+ des XIAO, Li-Ionen-Akku an BAT des XIAO |
| TP1 | Draht an Pad P0.09 / NFC1 auf der Rückseite des XIAO (Heizung ein) |

## Gehäuse

[`enclosure-100x70/`](enclosure-100x70/) ([`gehaeuse.py`](enclosure-100x70/gehaeuse.py), build123d) ist ein wärmegedämmtes Gehäuse für die 100 × 70-mm-Platinen und eine LiFePO4-Zelle IFR32700. Es hat drei Teile, alle ohne Stützen druckbar: Boden (trägt Platine und Zelle, stehend gedruckt), Wand (mit den Kabelverschraubungen, aufrecht gedruckt) und Deckel (stehend gedruckt). Boden und Deckel sind mit je 4 M3-Schrauben in Einschmelzmuttern in den Ecken des Wandrahmens verschraubt. Öffnungen gibt es nur für die Kabelverschraubungen, für USB den Deckel abnehmen.

- **Höhe:** `wand_sender-12v` (36 mm) für `xiao-sender-12v`, `wand_carrier-stapel` (39 mm) für `xiao-charger-12v-carrier` mit `xiao-rs485` und XIAO darauf. Boden und Deckel passen zu beiden.
- **Dämmung:** Wandstärke `t` in [`platinen.toml`](platinen.toml) (Standard 25 mm mit 7 geschlossenen Luftkammern, ab 5 mm massiv ohne Kammern). Wärmerechnung: `python3 enclosure-100x70/daemmung.py <t>`. Die Trennwände der Kammern sind eine Linie (0,4 mm) und brauchen im Slicer den Wandgenerator **Arachne**; die 3MF-Dateien setzen ihn. Die Stege sind zwei Linien (0,84 mm).
- **Dichtung:** zwei Varianten:

| Variante | Dateien | Dichtung | Drucker |
|---|---|---|---|
| lose | `wand_*`, `boden`, `deckel`, `verschraubungen_petg` (PETG); `dichtung` (2 ×), `verschraubungen_tpu` (TPU) | TPU-Dichtschnur in der Wandnut, Flachdichtung und Dichthülse je Verschraubung einzeln; jede Datei nur ein Material | jeder |
| integriert | `tpu_wand_*`, `tpu_boden`, `tpu_deckel`, `tpu_verschraubungen` | TPU in der Wandnut mitgedruckt, Boden und Deckel drücken mit einer Dichtlippe hinein; TPU-Ring außen um jedes Gewinde; Dichthülse in den Verschraubungskörper gedruckt | zwei Materialien, z. B. Bambu H2D |

Druckteile nach `build/step/` (Geometrie) und `build/3mf/` (mit Material je Teil, Filament 1 = PETG, 2 = TPU 95A, und Slicer-Einstellungen); Slicer wie PrusaSlicer, OrcaSlicer und Bambu Studio öffnen beides:

```bash
python3 tools/kicad/pft.py step
```

Kabelverschraubungen ([`printable-cable-gland`](enclosure-100x70/lib/printable-cable-gland/), Satz in `verschraubungen_petg` + `verschraubungen_tpu` bzw. `tpu_verschraubungen`): Körper und Hutmutter in PETG, Dichthülse und Flachdichtung in TPU, **ohne Kontermutter**. Das Innengewinde ist in die Wand gedruckt; außen dichtet die Flachdichtung bzw. der mitgedruckte TPU-Ring unter dem Bund. `gewindetest_wand` zeigt vorher, ob das Wandgewinde mit deinem Drucker passt.

| Anzahl | Größe | Kabel-Ø | Wofür |
|---|---|---|---|
| 2 | M16 | 5–6,5 mm | links: Solarpanel bzw. Netzteil, + und − getrennt; bei einem zweiadrigen Kabel die zweite verschließen |
| 1 | M20 | 6,5–9 mm | rechts: RS485 + 12 V |

Kollisionsprüfungen gegen die echten Bauteile (beide Höhen und Dichtungen, t = 5/10/25/40 mm; braucht die STEP-Dateien der Platinen):

```bash
python3 tools/kicad/pft.py export xiao-sender-12v xiao-charger-12v-carrier xiao-rs485
```

```bash
python3 enclosure-100x70/gen_platine.py
```

```bash
python3 enclosure-100x70/pruefen.py
```

## Abhängigkeiten

- **KiCad 10** mit `kicad-cli`, KiCad-Python (`pcbnew`) und den 3D-Modellen
- **Python 3.11+**
- Submodule [pcb-fab-tools](https://github.com/veitforabetterworld/pcb-fab-tools) (`tools/kicad`) und printable-cable-gland (Gehäuse)
- nur für das Gehäuse: die Python-Pakete `build123d` und `bd_warehouse` (`pip install --user build123d bd_warehouse`); für die Kollisionsprüfungen zusätzlich `cascadio` und `trimesh`
- nur für die Rechnungen in `verify/`: **ngspice**, `numpy`, `matplotlib`

Nach dem Klonen und nach jedem Pull holt `setup.sh` die Submodule, richtet den Commit-Hook ein (prüft geänderte Platinen) und zeigt, welche Werkzeuge fehlen:

```bash
git clone --recurse-submodules https://github.com/veitforabetterworld/xiao-expansion-boards.git
```

```bash
./setup.sh
```

KiCad an ungewöhnlichem Ort: `KICAD_CLI`, `KICAD_PYTHON` bzw. `KICAD10_3DMODEL_DIR` setzen.

## Fertigungsdaten erzeugen

Die `.kicad_pcb` sind die Originale und werden in KiCad bearbeitet. `design.py` je Platine ist Soll-Netzliste und Stückliste. Alles Erzeugte landet in `build/` und nicht in Git.

Prüfen (DRC mit neu gefüllten Zonen und Abgleich mit `design.py`), ohne Namen für alle Platinen:

```bash
python3 tools/kicad/pft.py check xiao-rs485
```

Gerber-ZIP, BOM und CPL für JLCPCB, Handbestückungsliste, Bestückungsplan und STEP nach `build/<platine>/`:

```bash
python3 tools/kicad/pft.py export xiao-rs485
```

README-Bild neu rendern (eins pro Platine in `bilder/`):

```bash
python3 tools/kicad/pft.py render xiao-rs485
```

Gehäuse-STEP nach `build/step/`: siehe [Gehäuse](#gehäuse).

## Lizenz

[PolyForm Noncommercial 1.0.0](LICENSE)
