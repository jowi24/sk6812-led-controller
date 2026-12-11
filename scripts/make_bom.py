#!/usr/bin/env python3
"""BOM fuer die Bestueckung direkt aus dem Schaltplan erzeugen.

Quelle sind die Felder im Schaltplan (Value, Footprint, Manufacturer, MPN, LCSC, DNP).
Ausgabe: hardware/fab/sk6812-led-controller-bom.csv, nur ASCII, eine Zeile pro Bauteiltyp,
Spalten wie in der PCBWay-BOM-Vorlage. Testpunkte (reine Pads) werden weggelassen.
DNP-Teile stehen nicht in der Hauptliste, sondern in einem eigenen Block
"DO NOT INSTALL" am Ende mit Qty 0 (PCBWay fragt sonst nach).
LCSC-Nummern stehen als Zweitquelle in der Notiz-Spalte.
In der Notiz-Spalte steht ausserdem, ob PCBWay das Teil ersetzen darf (SUBST).

Aufruf: python3 scripts/make_bom.py
"""
import csv, io, re, subprocess, sys, tempfile, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCH = os.path.join(ROOT, 'hardware', 'sk6812-led-controller.kicad_sch')
OUT = os.path.join(ROOT, 'hardware', 'fab', 'sk6812-led-controller-bom.csv')

# Beschreibung pro MPN (ASCII, mit Spezifikation)
DESC = {
    'CL10A105KB8NNNC': 'Capacitor MLCC 1uF 50V X5R 10%',
    'CL21A106KAYNNNE': 'Capacitor MLCC 10uF 25V X5R 10%',
    'CC0603KRX7R9BB104': 'Capacitor MLCC 100nF 50V X7R 10%',
    'CL10B473KB8NNNC': 'Capacitor MLCC 47nF 50V X7R 10%',
    'NXA 16V330 8*11.5': 'Capacitor aluminium electrolytic 330uF 16V 105C, D8x11.5mm, pitch 3.5mm',
    'BXA35V47M6.3*6 6.3TP': 'Capacitor aluminium electrolytic SMD 47uF 35V 105C, D6.3x6mm, ESR 0.44 Ohm',
    'CL21B105KBFNNNE': 'Capacitor MLCC 1uF 50V X7R 10%',
    'CL32B106KBJNNNE': 'Capacitor MLCC 10uF 50V X7R 10%',
    'CL10C101JB8NNNC': 'Capacitor MLCC 100pF 50V C0G 5%',
    'GRM32ER61C476KE15L': 'Capacitor MLCC 47uF 16V X5R 10%',
    'CL31A226KAHNNNE': 'Capacitor MLCC 22uF 25V X5R 10%',
    'SMBJ22A': 'TVS diode unidirectional 22V standoff, 600W',
    'KT-0603G': 'LED green 0603',
    'BZT52C5V1-7-F': 'Zener diode 5.1V 500mW',
    'PESD5V0S1BA,115': 'ESD protection diode bidirectional 5V',
    'PESD24VS1UA,115': 'ESD protection diode unidirectional 24V, 23pF (USB-C CC)',
    'TYPE-C-31-M-12': 'USB Type-C receptacle 16 pin, USB 2.0, SMD',
    'KF128-5.08-3P-AA': 'Screw terminal block 3 pin, pitch 5.08mm',
    'KF128-5.08-2P-AA': 'Screw terminal block 2 pin, pitch 5.08mm',
    'MWSA1004S-2R2MT': 'Power inductor 2.2uH 20%, Isat 16.5A, Irms 12A, 7mOhm, shielded',
    'MMBT3904(RANGE:100-300)': 'NPN transistor 40V 200mA',
    'AOD4185': 'P-channel MOSFET -40V -40A, 15mOhm',
    '0603WAF100JT5E': 'Resistor 10 Ohm 0.1W',
    '0603WAF1002T5E': 'Resistor 10k Ohm 1% 0.1W',
    '0603WAF3300T5E': 'Resistor 330 Ohm 1% 0.1W',
    '0603WAF1001T5E': 'Resistor 1k Ohm 1% 0.1W',
    '0603WAF3003T5E': 'Resistor 300k Ohm 1% 0.1W',
    '0603WAF4302T5E': 'Resistor 43k Ohm 1% 0.1W',
    '0603WAF6802T5E': 'Resistor 68k Ohm 1% 0.1W',
    '0603WAF2203T5E': 'Resistor 220k Ohm 1% 0.1W',
    '0603WAF3002T5E': 'Resistor 30k Ohm 1% 0.1W',
    '0603WAF4701T5E': 'Resistor 4.7k Ohm 1% 0.1W',
    '0603WAF1003T5E': 'Resistor 100k Ohm 1% 0.1W',
    '0603WAF6041T5E': 'Resistor 6.04k Ohm 1% 0.1W (HUSB238 VSET 9V)',
    '0603WAF1052T5E': 'Resistor 10.5k Ohm 1% 0.1W (HUSB238 ISET 2A)',
    'TS-1187A-B-A-B': 'Tactile switch SPST 5.1x5.1mm SMD',
    'ESP32-C3-WROOM-02-N4': 'WiFi/BLE module ESP32-C3, 4MB flash, PCB antenna',
    'AP2112K-3.3TRG1': 'LDO regulator 3.3V 600mA',
    'SN74AHCT1G125DBVR': 'Single buffer tri-state, TTL inputs, 5V',
    'USBLC6-2SC6': 'ESD protection array 2 lines, USB',
    'HUSB238_002DD': 'USB PD sink controller 5-20V, I2C',
    'TPS51396ARJER': 'Synchronous buck converter 4.5-24V in, 8A',
    '-': 'Pin header 1x4, pitch 2.54mm, vertical (UART, optional)',
}
# Bauform aus dem KiCad-Footprint
PKG = [
    (r'_(0603|0805|1206|1210)_', lambda m: m.group(1)),
    (r'CP_Radial_D8\.0mm_P3\.50mm_Horizontal', 'Radial D8mm P3.5mm'),
    (r'CP_Radial_D8\.0mm_P3\.50mm', 'Radial D8mm P3.5mm'),
    (r'D_SMB', 'SMB (DO-214AA)'), (r'D_SOD-123', 'SOD-123'), (r'D_SOD-323', 'SOD-323'),
    (r'TYPE-C-31-M-12', 'USB-C 16P SMD'),
    (r'MKDS-1,5-(\d)-5\.08', lambda m: f'Terminal block 1x{m.group(1)} P5.08mm'),
    (r'KF128-5\.08_1x0(\d)', lambda m: f'Terminal block 1x{m.group(1)} P5.08mm'),
    (r'PinHeader_1x04_P2\.54mm', 'Pin header 1x04 P2.54mm'),
    (r'MWSA1004S', '11x10mm SMD'),
    (r'SOT-23-6', 'SOT-23-6'), (r'SOT-23-5', 'SOT-23-5'), (r'SOT-23', 'SOT-23'), (r'TO-252', 'TO-252 (DPAK)'),
    (r'TS-1187A', 'SMD 5.1x5.1mm'),
    (r'ESP32-C3-WROOM-02', 'Module 18x20mm SMD'),
    (r'DFN-10-1EP_3x3mm', 'DFN-10 3x3mm'),
    (r'CP_Elec_6\.3x', 'SMD D6.3mm'),
    (r'VQFN-20', 'VQFN-20 3x3mm (RJE)'),
]
THT = ('Capacitor_THT', 'CP_Radial', 'TerminalBlock', 'PinHeader')

def package(fp):
    for pat, rep in PKG:
        m = re.search(pat, fp)
        if m:
            return rep(m) if callable(rep) else rep
    sys.exit(f'Unbekannter Footprint: {fp}')

def natkey(ref):
    m = re.match(r'([A-Z]+)(\d+)', ref)
    return (m.group(1), int(m.group(2)))

with tempfile.TemporaryDirectory() as td:
    raw = os.path.join(td, 'raw.csv')
    subprocess.run(['kicad-cli', 'sch', 'export', 'bom', '-o', raw,
                    '--fields', 'Reference,Value,Footprint,Manufacturer,MPN,LCSC,${DNP}',
                    '--labels', 'Reference,Value,Footprint,Manufacturer,MPN,LCSC,DNP',
                    '--group-by', '', '--ref-range-delimiter', '', SCH],
                   check=True, capture_output=True)
    rows = list(csv.DictReader(open(raw, encoding='utf-8')))

groups = {}
for r in rows:
    ref = r['Reference']
    if ref.startswith('TP'):          # Testpunkte sind nur Pads
        continue
    dnp = 'DNP' if r['DNP'].strip() else ''
    mpn = r['MPN'] or ('-' if dnp else '')   # unbestueckte Teile duerfen ohne MPN sein
    if not mpn:
        sys.exit(f'{ref}: MPN fehlt')
    key = (mpn, dnp)
    g = groups.setdefault(key, {'refs': [], 'r': r, 'mpn': mpn, 'dnp': dnp})
    g['refs'].append(ref)

# Ersatz durch PCBWay: erlaubt nur fuer unkritische Standardteile mit gleicher Spezifikation.
# Alles andere (ICs, Spule, Leistungs-MOSFET, Schutzdioden, Elkos wegen ESR/Bauform,
# Stecker und Taster wegen Footprint) ist fest.
SUBST = [
    (r'^(CL\d|CC0603|GRM)', 'Substitute allowed: same value, voltage, dielectric, tolerance and size'),
    (r'^0603WAF', 'Substitute allowed: any 0603 thick film resistor, same value and tolerance'),
    (r'^KT-0603G$', 'Substitute allowed: any 0603 green LED'),
    (r'^BZT52C5V1', 'Substitute allowed: any 5.1V 500mW zener, SOD-123'),
    (r'^MMBT3904', 'Substitute allowed: any MMBT3904 / 2N3904, SOT-23'),
]
NO_SUBST = 'No substitution'

def subst(mpn):
    for pat, text in SUBST:
        if re.search(pat, mpn):
            return text
    return NO_SUBST

def notes(fp, lcsc, dnp, mpn):
    n = []
    if dnp:
        n.append('DO NOT INSTALL')
    else:
        n.append(subst(mpn))
    if 'Horizontal' in fp:
        n.append('Mount horizontally (lying flat)')
    if lcsc:
        n.append(f'Alt. source: LCSC {lcsc}')
    return '; '.join(n)

out = []
for g in sorted(groups.values(), key=lambda g: (g['dnp'] != '', natkey(min(g['refs'], key=natkey)))):
    r = g['r']; fp = r['Footprint']
    if g['mpn'] not in DESC:
        sys.exit(f"Beschreibung fehlt fuer {g['mpn']}")
    refs = sorted(g['refs'], key=natkey)
    out.append({
        'Designator': ','.join(refs),
        'Qty': 0 if g['dnp'] else len(refs),
        'Manufacturer': r['Manufacturer'] or 'generic',
        'Mfg Part #': g['mpn'],
        'Description / Value': DESC[g['mpn']],
        'Package/Footprint': package(fp),
        'Mounting Type': 'THT' if any(t in fp for t in THT) else 'SMD',
        'Your Instructions / Notes': notes(fp, r['LCSC'], g['dnp'], g['mpn']),
        'dnp': g['dnp'],
    })
fit = [o for o in out if not o['dnp']]
dnp = [o for o in out if o['dnp']]

cols = ['Item #', 'Designator', 'Qty', 'Manufacturer', 'Mfg Part #', 'Description / Value',
        'Package/Footprint', 'Mounting Type', 'Your Instructions / Notes']
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\r\n', extrasaction='ignore')
w.writeheader()
for i, row in enumerate(fit, 1):
    w.writerow({'Item #': i, **row})
if dnp:
    w.writerow({})
    w.writerow({'Item #': 'DO NOT INSTALL (not part of assembly, footprint stays empty)'})
    for i, row in enumerate(dnp, 1):
        w.writerow({'Item #': f'DNP{i}', **row})
text = buf.getvalue()
bad = sorted({c for c in text if ord(c) > 127})
if bad:
    sys.exit(f'Nicht-ASCII-Zeichen in der BOM: {bad}')
open(OUT, 'w', encoding='ascii', newline='').write(text)
print(f'{OUT}: {len(fit)} Zeilen, {sum(o["Qty"] for o in fit)} Bauteile bestueckt, '
      f'{sum(len(o["Designator"].split(",")) for o in dnp)} DNP')
