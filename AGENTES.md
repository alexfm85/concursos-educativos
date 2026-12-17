# Cómo trabaja la tarea nocturna

Este repositorio es el directorio «Concursos para el aula». Lo mantienen dos agentes cada noche. Alex solo tiene que revisar de vez en cuando.

## 1. Agente redactor
1. Lee `data/fichas.json` y `data/pendientes.md` (ideas de convocatorias por añadir).
2. Elige **una** convocatoria nueva, o una ficha existente cuyo `comprobado` tenga más de 30 días o con estado `pendiente` o `proxima` cuya fecha se acerque.
3. Busca la convocatoria **oficial** (BOE, boletín autonómico, ministerio, sociedad científica, universidad u organizador). Las webs de terceros solo sirven como pista, nunca como fuente.
4. Escribe la ficha con el mismo formato que las demás. Si un dato no está confirmado, lo dice («por confirmar», «en la edición anterior…»). Nunca inventa fechas.
5. La deja en `data/borrador.json`. No toca `fichas.json`.

## 2. Agente revisor (independiente)
- No ve el razonamiento del redactor, solo el borrador.
- Abre cada fuente y comprueba fechas, etapas, edades, premios, organizador y enlaces.
- Veredicto: APROBADA, CORREGIR (con los cambios exactos y la fuente) o RECHAZADA.

## 3. Publicación
- APROBADA, o CORREGIR con los cambios aplicados y vueltos a revisar: pasa a `fichas.json`, se ejecuta `python3 build.py --base-url https://alexfm85.github.io/concursos-educativos`, se sube a `main` y después se ejecuta `./deploy.sh`, que publica `docs/` en la rama `gh-pages` (la que sirve GitHub Pages).
- RECHAZADA: se anota en `data/rechazadas.md` con el motivo. No se publica nada.
- Como mucho **una ficha nueva por noche**, y más actualizaciones solo si hay cambios reales. Nada de páginas de relleno: Google castiga el contenido a escala.

## 4. Límites
- Los agentes no envían correos ni publican en redes. Si hace falta contactar con alguien (por ejemplo, un organizador), redactan un borrador para Alex.
- Cada ficha enlaza a su fuente oficial y muestra la fecha en que se comprobó.
