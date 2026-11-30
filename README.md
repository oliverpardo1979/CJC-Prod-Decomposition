# Descomposición de la productividad laboral en Colombia

## Fase actual: primer borrador completo (24 de noviembre de 2026)

`main.tex` es el boletín completo (documento principal de Overleaf): resumen ejecutivo, nueve secciones (productividad e inversión, tejido empresarial, descomposición, tipo de reasignación, innovación y financiación, competencia y fricciones, comparación internacional, opciones de política, alcance) y dos anexos (método y revisión de literatura). Las secciones están en `Paper/sections/melitz_polanec/S1_*.tex` a `S9_*.tex`; `Introduccion.tex`, `Hallazgos.tex` y `Cierre.tex` quedan como versiones anteriores sin usar.

Fuentes nuevas: GEIH 2025, anexos de la EMICRON 2024 y del IMIE 2025, microdatos de la EDIT X (industria 2019--2020), Indicadores del Desarrollo Mundial del Banco Mundial e informes de contexto (OCDE, KPMG, B-READY, índice logístico, Banco de la República). Los PDF citados están en `Literatura/pdf/` (no se versionan).

Compilar dos veces con `pdflatex -interaction=nonstopmode -halt-on-error main.tex`. `informe_agregado.tex` mantiene independiente el informe agregado original.

Véase [la guía de reproducción de resultados](scripts/melitz_polanec/README.md). Los microdatos no se incorporan al repositorio.
