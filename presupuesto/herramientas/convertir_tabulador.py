"""Convierte el PDF del Tabulador General de Precios Unitarios de la CDMX
al archivo JSON que usa la app (data/tabulador-....json).

Uso (necesita pdftotext, de poppler-utils):
    python herramientas/convertir_tabulador.py tabulador.pdf data/tabulador-cdmx-AAAA-MM.json "octubre 2026" "27.51 %"

Después cambia TAB_URL en index.html y el nombre del archivo en sw.js (y sube VERSION).
"""
import json
import re
import subprocess
import sys

SKIP = re.compile(
    r'(SECRETARÍA DE OBRAS|DIRECCIÓN GENERAL DE PROY|ESTRATÉGICOS Y SERV|DIRECCIÓN DE INGENIER|'
    r'NORMAS Y REGISTROS|^TABULADOR GENERAL|^LOS ESTUDIOS DE AJUSTE|^PÚBLICAS DE LA CIUDAD|'
    r'^DEL \d+\.\d+ ?%|Clave\s+Concepto de Obra|Página \d+$|^Plaza de la Constituci|'
    r'^de la Ciudad de México, Alcald|^06000, T\.|^MESM/)')
KEY = re.compile(r'^\s{0,3}([A-Z][0-9A-Z*]{0,11})(?:\s{2,}|\s(?=[A-ZÁÉÍÓÚÑa-z"(]))(.*)$')
UNIDADES = {'cala adi': 'cala adicional', 'estudió': 'estudio'}
TAIL = re.compile(r'^(.*?)\s{2,}(\S(?:.*?\S)?)\s{2,}([\d,]+\.\d{2})\s*$')


def leer(pdf):
    txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True, check=True).stdout
    rows, cur = [], None
    for ln in txt.split('\n'):
        s = ln.rstrip()
        if not s.strip() or SKIP.search(s.strip()):
            continue
        m = KEY.match(s)
        if m and len(s) - len(s.lstrip()) <= 3:
            cur = {'clave': m.group(1), 'txt': [m.group(2).strip()], 'unidad': '', 'pu': None}
            rows.append(cur)
        elif cur is not None:
            cur['txt'].append(s.strip())
        else:
            continue
        last = cur['txt'][-1]
        tm = TAIL.match(last) or re.match(r'^()(\S+)\s{2,}([\d,]+\.\d{2})$', last)
        if tm and cur['pu'] is None:
            cur['txt'][-1] = tm.group(1).strip()
            cur['unidad'] = tm.group(2).rstrip('.')
            cur['pu'] = float(tm.group(3).replace(',', ''))
    for r in rows:
        r['concepto'] = re.sub(r'\s+', ' ', ' '.join(x for x in r.pop('txt') if x)).strip()
        u = r['unidad']
        if len(u.split()) > 2:  # texto justificado que se pegó a la unidad
            w = u.split()
            primera, _, resto = r['concepto'].partition(' ')
            r['concepto'] = f"{primera} {' '.join(w[:-1])} {resto}".strip()
            r['unidad'] = w[-1]
        r['unidad'] = UNIDADES.get(r['unidad'], r['unidad'])
    return rows


SECCIONES = {'BAS': 'Básicos', 'ATI': 'Tabulador atípico', 'RM': 'Reciclado de materiales'}


def estructurar(rows):
    """Asigna capítulo y encabezado de grupo a cada concepto con precio."""
    caps, seccion, pila, salida = {}, None, [], []
    base = lambda c: c.rstrip('*')
    for r in rows:
        c = r['clave']
        if c in SECCIONES:
            seccion = c
            caps[c] = SECCIONES[c]
            pila = []
            r['tipo'] = 'Capítulo'
            r['cap'] = c
            salida.append(r)
            continue
        if seccion is None and len(c) == 1:
            caps[c] = r['concepto']
            r['tipo'] = 'Capítulo'
            r['cap'] = c
            pila = []
            salida.append(r)
            continue
        while pila and not base(c).startswith(base(pila[-1]['clave'])):
            pila.pop()
        # En Básicos y Atípico solo las claves con * son de la sección; las demás van a su capítulo por letra
        r['cap'] = seccion if seccion == 'RM' or (seccion and '*' in c) else c[0]
        if r['pu'] is None:
            r['tipo'] = 'Encabezado'
            pila.append(r)
        else:
            r['tipo'] = 'Concepto'
            r['grupo'] = next((p['concepto'] for p in reversed(pila) if len(base(p['clave'])) >= 3), '')
        salida.append(r)
    return caps, salida


def main(pdf, salida, mes, indirecto):
    caps, rows = estructurar(leer(pdf))
    grupos, gi, conceptos = [], {}, []
    for r in rows:
        if r['tipo'] != 'Concepto':
            continue
        g = r['grupo']
        if g not in gi:
            gi[g] = len(grupos)
            grupos.append(g)
        conceptos.append([r['clave'], r['cap'], gi[g], r['concepto'], r['unidad'], r['pu']])
    out = {'nombre': f'Tabulador General de Precios Unitarios CDMX · {mes}', 'indirecto': indirecto,
           'capitulos': caps, 'grupos': grupos, 'conceptos': conceptos}
    with open(salida, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(conceptos)} conceptos con precio guardados en {salida}')
    return caps, rows


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
