"""Genera catálogo, fichas y BibTeX; --download guarda copias locales de acceso abierto."""
from pathlib import Path
import json,sys,urllib.request,hashlib
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'Literatura'
refs=json.loads((OUT/'referencias.json').read_text(encoding='utf-8'))
(OUT/'fichas').mkdir(exist_ok=True)
for r in refs:
    t=f"# {r['autores']} ({r['anio']})\n\n**{r['titulo']}**\n\n"
    for k in ['publicacion','tipo','pais','periodo','metodo','medida','lectura','localizador','hallazgo','uso','url']:
        t+=f"- **{k.capitalize()}:** {r[k]}\n"
    t+='\nConsulta: noviembre de 2026. Síntesis propia; no transcripción.\n'
    (OUT/'fichas'/f"{r['id']}.md").write_text(t,encoding='utf-8')
ncit=sum(r['citada'] for r in refs)
lines=['# Literatura para el boletín empresarial','', f'Corte: 24 de noviembre de 2026. El boletín cita {ncit} trabajos, todos con copia local en pdf/. Revisión dirigida, no sistemática ni exhaustiva.','', 'La columna Citada indica si el trabajo aparece en el boletín y la columna Alcance de lectura, qué se leyó de cada fuente. En cuatro casos la copia local es la versión de documento de trabajo y en uno (Harris y Moffat) la versión aceptada del autor; se cita la versión publicada.','', '| Referencia | País | Citada | Alcance de lectura |','|---|---|---|---|']
for r in refs: lines.append(f"| [{r['id']}](fichas/{r['id']}.md) | {r['pais']} | {'Sí' if r['citada'] else 'No'} | {r['lectura']} |")
lines+=['','## Organización','', '`referencias.json` es el catálogo maestro; `referencias.bib` permite reutilizar las citas. `fichas/` registra hallazgos y límites. `pdf/` guarda las copias locales, excluidas de Git; `descargas.json` registra URL, fecha y huella SHA-256. Para recuperarlas: `python scripts/melitz_polanec/literatura.py --download`. No se intenta eludir accesos de pago ni bloqueos a descargas automáticas.','', '## Pendientes de conseguir a mano','', 'No se cita hasta tener el PDF: Brown et al. (2018), de acceso restringido. Los PDF del FMI y de Durham se descargaron a mano porque esos sitios rechazan descargas automáticas. El informe OPCE (2024) tiene copia local, pero no se cita.','', '## Cómo usar la comparación','', 'Comparar primero método, medida, pesos, unidad, periodo, horizonte, precios y cobertura. El boletín contrasta mecanismos y signos, no construye un ranking internacional. El resultado del Banco Mundial para Colombia está pendiente de reconciliación. Para Chile, IFC atribuye los cálculos a García-Marín, cuyo informe técnico no se consultó.']
(OUT/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
bib=[]
for r in refs:
    kind='article' if r['tipo'].startswith('Artículo') else 'techreport'
    author=' and '.join(r['autores'].split('; ')) if ';' in r['autores'] else '{'+r['autores']+'}'
    bib.append('@'+kind+'{'+r['id']+',\n  author = {'+author+'},\n  title = {'+r['titulo']+'},\n  year = {'+str(r['anio'])+'},\n  note = {'+r['publicacion']+'},\n  url = {'+r['url']+'}\n}')
(OUT/'referencias.bib').write_text('\n\n'.join(bib)+'\n',encoding='utf-8')
if '--download' in sys.argv:
    (OUT/'pdf').mkdir(exist_ok=True); manifest=[]
    for r in refs:
        if not r['descarga']: continue
        p=OUT/'pdf'/f"{r['id']}.pdf"
        try:
            if not p.exists():
                req=urllib.request.Request(r['descarga'],headers={'User-Agent':'Mozilla/5.0'})
                data=urllib.request.urlopen(req,timeout=60).read()
                if not data.startswith(b'%PDF'): raise ValueError('Respuesta no PDF')
                p.write_bytes(data)
            manifest.append(dict(id=r['id'],url=r['descarga'],fecha='2026-11-24',archivo=str(p.relative_to(OUT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
            print(r['id'],'OK')
        except Exception as e: manifest.append(dict(id=r['id'],url=r['descarga'],error=str(e))); print(r['id'],str(e))
    (OUT/'descargas.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
