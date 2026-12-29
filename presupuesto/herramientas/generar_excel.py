"""Genera el Excel del tabulador (hojas Conceptos, Tabulador, Capítulos, Notas) a partir del PDF.
Uso: python herramientas/generar_excel.py tabulador.pdf "salida.xlsx" "octubre 2026" "27.51 %"
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from convertir_tabulador import leer, estructurar
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo

pdf, salida, mes, indirecto = sys.argv[1:5]
caps, rows = estructurar(leer(pdf))
F = Font(name='Arial', size=10); B = Font(name='Arial', size=10, bold=True); W = Font(name='Arial', size=10, bold=True, color='FFFFFF')
hdr = PatternFill('solid', fgColor='1F4E78'); capf = PatternFill('solid', fgColor='D9E1F2'); subf = PatternFill('solid', fgColor='F2F2F2')
wrap = Alignment(wrap_text=True, vertical='top'); top = Alignment(vertical='top')
wb = Workbook()
ws = wb.active; ws.title = 'Conceptos'
ws.append(['Clave', 'Capítulo', 'Nombre del capítulo', 'Grupo (encabezado)', 'Concepto', 'Unidad', 'P.U. ($)'])
con = [r for r in rows if r['tipo'] == 'Concepto']
for r in con:
    ws.append([r['clave'], r['cap'], caps.get(r['cap'], ''), r['grupo'], r['concepto'], r['unidad'], r['pu']])
for row in ws.iter_rows(min_row=2):
    for c in row: c.font = F; c.alignment = wrap if c.column in (3, 4, 5) else top
    row[6].number_format = '#,##0.00'
for i, w in enumerate([11, 9, 28, 45, 70, 10, 12], 1): ws.column_dimensions[chr(64 + i)].width = w
t = Table(displayName='Conceptos', ref=f'A1:G{len(con) + 1}'); t.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=True); ws.add_table(t)
ws.freeze_panes = 'A2'
for c in ws[1]: c.font = W
wt = wb.create_sheet('Tabulador')
wt.append(['Clave', 'Concepto de obra', 'Unidad', 'P.U. ($)', 'Tipo'])
for c in wt[1]: c.font = W; c.fill = hdr
for r in rows:
    wt.append([r['clave'], r['concepto'], r['unidad'] or None, r['pu'], r['tipo']])
    row = wt[wt.max_row]
    for c in row: c.font = F if r['tipo'] == 'Concepto' else B; c.alignment = wrap if c.column == 2 else top
    if r['tipo'] == 'Capítulo':
        for c in row: c.fill = capf
    elif r['tipo'] == 'Encabezado' and len(r['clave'].rstrip('*')) == 2:
        for c in row: c.fill = subf
    row[3].number_format = '#,##0.00'
for k, w in zip('ABCDE', [11, 90, 10, 12, 12]): wt.column_dimensions[k].width = w
wt.freeze_panes = 'A2'; wt.auto_filter.ref = f'A1:E{wt.max_row}'
wc = wb.create_sheet('Capítulos')
wc.append(['Capítulo', 'Nombre', 'Núm. conceptos'])
for c in wc[1]: c.font = W; c.fill = hdr
for i, (k, v) in enumerate(caps.items(), start=2):
    wc.append([k, v, f'=COUNTIF(Conceptos!$B:$B,A{i})'])
    for c in wc[i]: c.font = F; c.alignment = wrap
n = len(caps) + 2
wc.append(['Total', None, f'=SUM(C2:C{n - 1})'])
for c in wc[n]: c.font = B
wc.column_dimensions['A'].width = 10; wc.column_dimensions['B'].width = 80; wc.column_dimensions['C'].width = 16
wn = wb.create_sheet('Notas')
for a, b in [
    ('Fuente', f'Tabulador General de Precios Unitarios del Gobierno de la Ciudad de México, edición 2026, actualización {mes} (Secretaría de Obras y Servicios).'),
    ('Indirecto integrado', f'{indirecto} según el encabezado del PDF. Los P.U. son los publicados en el tabulador.'),
    ('Hoja Conceptos', 'Solo conceptos con precio, uno por fila, con su capítulo y el encabezado de grupo al que pertenecen. Es la hoja que lee la app.'),
    ('Hoja Tabulador', 'Todo el contenido en el orden del PDF, incluidos capítulos y encabezados sin precio.'),
    ('Secciones especiales', 'BAS (Básicos: morteros, concretos, trabajos de levantamiento) y ATI (Tabulador atípico) usan claves con asterisco (*). RM es Reciclado de materiales.'),
    ('Revisión', 'Convertido automáticamente del PDF. Coteja contra el PDF cualquier precio antes de usarlo en un presupuesto oficial.'),
    ('Detalles del PDF', 'Algunas claves vienen así en el original: N120J (los conceptos debajo usan NI20J…); los encabezados GQ12C, JH12B, NI y OD13 no tienen conceptos con precio.')]:
    wn.append([a, b])
for row in wn.iter_rows(): row[0].font = B; row[1].font = F; row[1].alignment = wrap; row[0].alignment = top
wn.column_dimensions['A'].width = 22; wn.column_dimensions['B'].width = 100
wb.save(salida)
print(len(con), 'conceptos en', salida)
