# obrapp · Proyectos de obra

App para llevar tus obras desde el teléfono, la tableta o la computadora:

- **Mis proyectos:** cada obra con sus datos, foto de portada y avance.
- **Bitácora de obra:** notas diarias, trabajos, fotos y planos marcados.
- **Presupuesto:** conceptos del Tabulador General de Precios Unitarios CDMX (octubre 2026), por etapas y partidas.
- **Números generadores:** un generador por concepto, con croquis.
- **Biblioteca de planos:** imágenes o PDF.
- **Libro PDF:** presupuesto, catálogo de conceptos, generadores y planos en un solo PDF, para imprimir o mandar por WhatsApp.

Funciona sin internet una vez instalada. Todo se guarda en el equipo; para pasarlo a otro equipo usa **Respaldar** y **Restaurar** en Mis proyectos.

## Estructura

```
index.html            Menú de proyectos
manifest.json, sw.js  Instalación como app y uso sin internet
comun/obrapp.js       Datos compartidos entre módulos y barra de regreso
bitacora/             Bitácora de obra
presupuesto/          Presupuesto, generadores, planos y libro PDF
  data/               Tabulador CDMX en JSON
  lib/                Librerías (Excel, PDF) para usar sin internet
  herramientas/       Scripts para convertir un tabulador nuevo desde el PDF
icons/                Íconos de la app
```

## Publicar una versión nueva

1. Sube los archivos que cambiaron.
2. En `sw.js` cambia `VERSION` (por ejemplo `obrapp-v2`), para que los equipos instalados descarguen la versión nueva.
3. Antes de actualizar, respalda tus proyectos desde la app.
