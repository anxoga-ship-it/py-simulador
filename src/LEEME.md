# Fuentes del Simulador Patrón de Yate

`index.html` (en la raíz) es la app completa y lleva dentro todas las preguntas (línea `const DATA = ...`).

## Regenerar las preguntas
```
python3 src/build_datos.py "<ruta>/Patron de Yate/Claude/banco"
```
Lee `preguntas_py.json` (Marina Mercante) y `ccaa/preguntas_py_<ccaa>.json` y reescribe la línea de datos.
Después, sube la versión de caché en `sw.js` (`py-vN`) para que el iPad se actualice.
Los ids se toman del banco, así que el progreso guardado se conserva mientras el banco no cambie los ids.

## Qué entra
- Marina Mercante: todas, salvo las que tuvieron varias respuestas válidas.
- Comunidades: solo con respuesta oficial (plantilla u hoja oficial) y no anuladas; duplicados de una misma comunidad fusionados.
- Las que usan el anuario de mareas u otro anexo (`anexo`) no salen en el examen mezclado ni en el bloque de carta; sí en práctica y en el examen real.
- Avisos que se muestran en la pregunta: texto de escaneo (`ocr`), figura original no incluida (`img`), anexo, nota de la extracción.

## Criterios (RD 875/2014; BOE-A-2026-510 anexo III.C; DOG 24/02/2026)
40 preguntas, 2 h. Aprobado: 28 aciertos, máx. 5 fallos en Teoría de navegación y 3 en Carta.
Módulo genérico (Seguridad + Meteorología, 45 min) y de navegación (Teoría + Carta, 1 h 15): 5 de 10 por materia, Carta 7 de 10.
Galicia: la pregunta de carta se anula si no se reflejan trazados o cálculos.
