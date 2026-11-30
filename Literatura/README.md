# Literatura para el boletín empresarial

Corte: 24 de noviembre de 2026. El boletín cita 20 trabajos, todos con copia local en pdf/. Revisión dirigida, no sistemática ni exhaustiva.

La columna Citada indica si el trabajo aparece en el boletín y la columna Alcance de lectura, qué se leyó de cada fuente. En cuatro casos la copia local es la versión de documento de trabajo y en uno (Harris y Moffat) la versión aceptada del autor; se cita la versión publicada.

| Referencia | País | Citada | Alcance de lectura |
|---|---|---|---|
| [melitz2015](fichas/melitz2015.md) | Eslovenia | Sí | Texto completo, apéndice y cuadros 2-5 |
| [ifc2022](fichas/ifc2022.md) | Chile | Sí | Sección 3.1 y cuadro 3.1 |
| [cesar2020](fichas/cesar2020.md) | Chile | Sí | Apéndice A, descomposición y cuadro A5 (copia de autor) |
| [brown2018](fichas/brown2018.md) | Chile; Colombia; México; Perú | No | Solo resumen editorial y notas públicas; acceso completo restringido |
| [wb2024](fichas/wb2024.md) | Colombia | Sí | Sección 4.3, figuras 4.6-4.8, resultados de servicios y anexo 9; no libro completo |
| [imf2025](fichas/imf2025.md) | Brasil; Colombia; México y comparadores | Sí | Capítulo 2, sección 2.2 y figura 2.3; anexo en línea no revisado |
| [benhassine2019](fichas/benhassine2019.md) | Francia | Sí | Cuadro 2, figuras II-III y nota 16 |
| [song2021](fichas/song2021.md) | Corea del Sur | Sí | Método y cuadros 1-3 |
| [eslava2004](fichas/eslava2004.md) | Colombia | Sí | Resumen e introducción; copia local: documento de trabajo NBER 10367 (2004) |
| [eslava2006](fichas/eslava2006.md) | Colombia | Sí | Texto completo; secciones III-IV y cuadros 5-6 |
| [foster2001](fichas/foster2001.md) | Estados Unidos | Sí | Conclusiones del capítulo (sección 8.7) |
| [pancost2022](fichas/pancost2022.md) | Estados Unidos | Sí | Resumen e introducción |
| [olley1996](fichas/olley1996.md) | Estados Unidos | Sí | Resumen e introducción; copia local: documento de trabajo NBER 3977 (1992) |
| [griliches1995](fichas/griliches1995.md) | Israel | Sí | Resumen e introducción; copia local: documento de trabajo NBER 4059 (1992), titulado Productivity and Firm Turnover in Israeli Industry |
| [bartelsman2013](fichas/bartelsman2013.md) | Varios países | Sí | Resumen; copia local: documento de trabajo NBER 15490 (2009) |
| [mexico2021](fichas/mexico2021.md) | México | Sí | Capítulo 3, figura 3.3 y texto asociado |
| [colombia2024](fichas/colombia2024.md) | Colombia | Sí | Capítulo Unpacking Low Productivity in Colombia, secciones A-B |
| [portugal2022](fichas/portugal2022.md) | Portugal | Sí | Sección sobre dinamismo empresarial (párrafo 15) y notas técnicas |
| [harris2019](fichas/harris2019.md) | Reino Unido | Sí | Versión aceptada del autor: secciones 4-5 y cuadros 2-4 |
| [opce2024](fichas/opce2024.md) | España | No | Recuadro 4.2 y portada; no se extraen resultados agregados |
| [fentanes2024](fichas/fentanes2024.md) | México | Sí | Texto: sección 6 y cuadros 6-8 |
| [ecuador2024](fichas/ecuador2024.md) | Ecuador | Sí | Gráfico 7 y texto que lo acompaña; no informe completo |

## Organización

`referencias.json` es el catálogo maestro; `referencias.bib` permite reutilizar las citas. `fichas/` registra hallazgos y límites. `pdf/` guarda las copias locales, excluidas de Git; `descargas.json` registra URL, fecha y huella SHA-256. Para recuperarlas: `python scripts/melitz_polanec/literatura.py --download`. No se intenta eludir accesos de pago ni bloqueos a descargas automáticas.

## Pendientes de conseguir a mano

No se cita hasta tener el PDF: Brown et al. (2018), de acceso restringido. Los PDF del FMI y de Durham se descargaron a mano porque esos sitios rechazan descargas automáticas. El informe OPCE (2024) tiene copia local, pero no se cita.

## Cómo usar la comparación

Comparar primero método, medida, pesos, unidad, periodo, horizonte, precios y cobertura. El boletín contrasta mecanismos y signos, no construye un ranking internacional. El resultado del Banco Mundial para Colombia está pendiente de reconciliación. Para Chile, IFC atribuye los cálculos a García-Marín, cuyo informe técnico no se consultó.
