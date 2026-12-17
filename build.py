"""Genera la web estática del directorio de concursos a partir de data/fichas.json.

Uso: python3 build.py [--base-url https://usuario.github.io/repo]
Escribe el resultado en docs/ (carpeta que sirve GitHub Pages).
"""
import argparse
import html
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "fichas.json"
OUT = ROOT / "docs"

SITE_NAME = "Concursos para el aula"
SITE_DESC = ("Calendario verificado de olimpiadas, concursos y premios para alumnado de "
             "ESO, Bachillerato y FP en España, con enlace a la fuente oficial de cada uno.")

ESTADOS = {
    "abierta": ("Abierta", "ok"),
    "proxima": ("Próxima", "next"),
    "pendiente": ("Por confirmar", "warn"),
    "cerrada": ("Cerrada", "off"),
}

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def e(text):
    return html.escape(str(text), quote=True)


def fecha_larga(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def page(title, description, body, base, canonical, depth=0):
    prefix = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(base + canonical)}">
<link rel="stylesheet" href="{prefix}style.css">
</head>
<body>
<header class="top"><a class="brand" href="{prefix}index.html">{e(SITE_NAME)}</a></header>
<main>
{body}
</main>
<footer>
<p>Cada ficha se comprueba contra su fuente oficial antes de publicarse, y la fecha de la última comprobación figura en ella. Las convocatorias cambian: confirma siempre el plazo en la fuente antes de inscribirte.</p>
</footer>
</body>
</html>
"""


def proxima_fecha(f, hoy):
    futuras = [x["iso"] for x in f["fechas"] if x.get("iso") and x["iso"] >= hoy]
    return min(futuras) if futuras else "9999-12-31"


def badge(estado):
    label, cls = ESTADOS[estado]
    return f'<span class="badge {cls}">{e(label)}</span>'


def card(f):
    etapas = " ".join(f'<span class="tag">{e(x)}</span>' for x in f["etapas"])
    hitos = "".join(f"<li><b>{e(x['hito'])}:</b> {e(x['fecha'])}</li>" for x in f["fechas"])
    return f"""<article class="card" data-etapas="{e('|'.join(f['etapas']))}" data-estado="{e(f['estado'])}">
<div class="card-head">{badge(f['estado'])}<span class="area">{e(f['area'])}</span></div>
<h2><a href="concursos/{e(f['id'])}.html">{e(f['titulo'])}</a></h2>
<p class="meta">{etapas} <span class="tag light">{e(f['modalidad'])}</span></p>
<ul class="dates">{hitos}</ul>
</article>"""


def ficha_page(f, base):
    hitos = "".join(f"<tr><th scope='row'>{e(x['hito'])}</th><td>{e(x['fecha'])}</td></tr>" for x in f["fechas"])
    etapas = ", ".join(f["etapas"])
    body = f"""<p class="crumb"><a href="../index.html">← Todos los concursos</a></p>
<article class="ficha">
<p>{badge(f['estado'])} <span class="estado-texto">{e(f['estado_texto'])}</span></p>
<h1>{e(f['titulo'])}</h1>
<p class="lead">{e(f['area'])} · {e(etapas)} · {e(f['modalidad'])} · {e(f['ambito'])}</p>
<h2>Fechas clave</h2>
<table class="fechas">{hitos}</table>
<h2>Quién puede participar</h2>
<p>{e(f['quien'])}</p>
<h2>Cómo inscribirse</h2>
<p>{e(f['como'])}</p>
<h2>Premios</h2>
<p>{e(f['premios'])}</p>
<aside class="tip"><h2>Consejo para el docente</h2><p>{e(f['consejo'])}</p></aside>
<p class="source">Organiza: {e(f['organizador'])}.<br>
Fuente oficial: <a href="{e(f['fuente_oficial'])}" rel="noopener">{e(f['fuente_nombre'])}</a>.<br>
Comprobado el {e(fecha_larga(f['comprobado']))}.</p>
</article>"""
    desc = f"{f['titulo']}: fechas, requisitos, inscripción y premios. {f['estado_texto']}."
    return page(f"{f['titulo']} — fechas y requisitos | {SITE_NAME}", desc, body, base,
                f"/concursos/{f['id']}.html", depth=1)


def index_page(fichas, base, hoy):
    orden = {"abierta": 0, "proxima": 1, "pendiente": 2, "cerrada": 3}
    fichas = sorted(fichas, key=lambda f: (orden[f["estado"]], proxima_fecha(f, hoy), f["titulo"]))
    etapas = sorted({x for f in fichas for x in f["etapas"]},
                    key=lambda x: ["Primaria", "ESO", "Bachillerato", "FP"].index(x)
                    if x in ["Primaria", "ESO", "Bachillerato", "FP"] else 9)
    botones = '<button class="chip active" data-etapa="">Todas</button>' + "".join(
        f'<button class="chip" data-etapa="{e(x)}">{e(x)}</button>' for x in etapas)
    cards = "\n".join(card(f) for f in fichas)
    actualizado = fecha_larga(max(f["comprobado"] for f in fichas))
    body = f"""<section class="hero">
<h1>Olimpiadas, concursos y premios para tu alumnado</h1>
<p>{e(SITE_DESC)}</p>
<p class="small">Curso 2026-2027 · {len(fichas)} convocatorias · actualizado el {e(actualizado)}</p>
</section>
<nav class="filters" aria-label="Filtrar por etapa">{botones}</nav>
<section class="grid" id="lista">
{cards}
</section>
<p class="empty" id="vacio" hidden>No hay convocatorias para esa etapa todavía.</p>
<script>
document.querySelectorAll('.chip').forEach(function (b) {{
  b.addEventListener('click', function () {{
    document.querySelectorAll('.chip').forEach(function (x) {{ x.classList.remove('active'); }});
    b.classList.add('active');
    var et = b.dataset.etapa, n = 0;
    document.querySelectorAll('.card').forEach(function (c) {{
      var show = !et || c.dataset.etapas.split('|').indexOf(et) >= 0;
      c.hidden = !show; if (show) n++;
    }});
    document.getElementById('vacio').hidden = n > 0;
  }});
}});
</script>"""
    return page(f"{SITE_NAME}: olimpiadas y concursos para ESO y Bachillerato 2026-2027",
                SITE_DESC, body, base, "/")


def sitemap(fichas, base):
    urls = [f"{base}/"] + [f"{base}/concursos/{f['id']}.html" for f in fichas]
    items = "".join(f"<url><loc>{e(u)}</loc></url>" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="https://USUARIO.github.io/REPO")
    ap.add_argument("--hoy", default=date.today().isoformat())
    args = ap.parse_args()
    base = args.base_url.rstrip("/")

    fichas = json.loads(DATA.read_text(encoding="utf-8"))
    ids = [f["id"] for f in fichas]
    assert len(ids) == len(set(ids)), "Hay ids repetidos"
    for f in fichas:
        assert f["estado"] in ESTADOS, f"Estado desconocido en {f['id']}"
        assert f["fuente_oficial"].startswith("https://"), f"Fuente sin https en {f['id']}"

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "concursos").mkdir(parents=True)
    shutil.copy(ROOT / "assets" / "style.css", OUT / "style.css")
    (OUT / ".nojekyll").write_text("")
    (OUT / "index.html").write_text(index_page(fichas, base, args.hoy), encoding="utf-8")
    for f in fichas:
        (OUT / "concursos" / f"{f['id']}.html").write_text(ficha_page(f, base), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap(fichas, base), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
    print(f"Generadas {len(fichas)} fichas en {OUT}")


if __name__ == "__main__":
    main()
