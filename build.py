#!/usr/bin/env python3
"""Gera index.html a partir de content.json.

    python3 build.py           gera o site
    python3 build.py --serve   gera e abre em http://localhost:8000
"""
import html, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def e(value):
    return html.escape(str(value or ""), quote=True)


def paragraphs(text):
    return "".join(f"<p>{e(p.strip())}</p>" for p in (text or "").split("\n\n") if p.strip())


def image(src, alt="", extra=""):
    if not src:
        return ""
    src = src.lstrip("/")
    if not (ROOT / src).is_file():
        sys.exit(f"Imagem em falta: {src}")
    return f'<img src="{e(src)}" alt="{e(alt)}" loading="lazy"{extra}>'


def heading(block):
    return f"<h3>{e(block['titulo'])}</h3>" if block.get("titulo") else ""


def caption(block):
    return f'<p class="caption">{e(block["legenda"])}</p>' if block.get("legenda") else ""


def render_block(block):
    kind = block.get("_block")
    if kind == "imagem":
        height = int(block.get("altura_telemovel") or 0)
        attrs = f' class="crop" style="--h:{height}px"' if height else ""
        return (f'<div class="block">{heading(block)}<figure>{image(block.get("imagem"), block.get("alt"), attrs)}'
                f"</figure>{caption(block)}</div>")
    if kind == "ecras":
        cls = "phones framed" if block.get("moldura") else "phones"
        screens = "".join(f'<div class="phone">{image(s.get("imagem"), s.get("alt"))}</div>'
                          for s in block.get("ecras") or [])
        return (f'<div class="block">{heading(block)}<div class="{cls}" style="--bg:{e(block.get("fundo") or "#f1f1f1")}">'
                f"{screens}</div>{caption(block)}</div>")
    if kind == "destaques":
        items = "".join(f'<div><h4>{e(i.get("titulo"))}</h4><p>{e(i.get("texto"))}</p></div>'
                        for i in block.get("itens") or [])
        return f'<div class="block two-col features">{heading(block)}<div class="items">{items}</div></div>'
    if kind == "grelha":
        items = "".join(f'<div>{image(i.get("imagem"), i.get("titulo"))}<h4>{e(i.get("titulo"))}</h4>'
                        f'<p>{e(i.get("texto"))}</p></div>' for i in block.get("itens") or [])
        return f'<div class="block grid">{items}</div>'
    sys.exit(f"Tipo de bloco desconhecido: {kind}")


def build():
    data = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
    site, projects = data["site"], data["projetos"]
    name, email = e(site["nome"]), e(site["email"])
    url = f"https://{site['dominio']}/"

    menu = "".join(f'<li><a href="#{e(p["ancora"])}">{e(p["nome_menu"])}<sup>{n:02d}</sup></a></li>'
                   for n, p in enumerate(projects, 1))
    contents = "".join(f'<li><a href="#{e(p["ancora"])}"><span>{n:02d}</span> {e(p["nome_menu"])}</a></li>'
                       for n, p in enumerate(projects, 1))
    sections = ""
    for n, p in enumerate(projects, 1):
        side = image(p.get("imagem_lateral"), p["titulo"], ' class="side"')
        sections += (f'<section class="project" id="{e(p["ancora"])}"><div class="two-col intro">'
                     f'<h2><span>{n:02d}</span> {e(p["titulo"])}</h2><div class="text">{paragraphs(p.get("texto"))}{side}</div></div>'
                     + "".join(render_block(b) for b in p.get("blocos") or []) + "</section>")

    robots = "" if site.get("indexar") else '<meta name="robots" content="noindex">'
    foot = data["rodape"]
    page = f"""<!doctype html>
<html lang="{e(site.get('idioma') or 'en')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(site['titulo'])}</title>
<meta name="description" content="{e(site['descricao'])}">
{robots}
<meta property="og:title" content="{e(site['titulo'])}">
<meta property="og:description" content="{e(site['descricao'])}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(url)}media/partilha.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="media/favicon.png">
<link rel="stylesheet" href="tema/style.css">
</head>
<body id="top">
<header class="nav">
  <div class="bar">
    <a class="name" href="#top">{name}</a>
    <a class="mail" href="mailto:{email}">{e(foot['contacto'])} {email}</a>
    <button class="toggle" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
  </div>
  <nav id="menu" aria-label="Projects">
    <ul>{menu}</ul>
    <a class="mail" href="mailto:{email}">{e(foot['contacto'])}<span>:</span> <br>{email}</a>
  </nav>
</header>
<div class="page">
<main>
  <div class="hero">{image(data['capa']['imagem'], data['capa'].get('alt'), ' fetchpriority="high"').replace(' loading="lazy"', '')}</div>
  <section class="about two-col"><h1>{e(data['sobre']['titulo'])}</h1><div class="text">{paragraphs(data['sobre']['texto'])}</div></section>
  <section class="contents two-col"><h2>{e(data['indice_titulo'])}</h2><ol>{contents}</ol></section>
  {sections}
</main>
<footer>
  <div class="sign"><p>{name}</p><a href="mailto:{email}">{e(foot['contacto'])} {email}</a><a href="#top">{e(foot['topo'])}</a></div>
  <div class="legal"><span>&copy; {name}</span><span>{e(foot['direitos'])}</span></div>
</footer>
</div>
<script src="tema/script.js"></script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "CNAME").write_text(site["dominio"] + "\n", encoding="utf-8")
    print("index.html atualizado")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools, http.server, webbrowser
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
        with http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler) as server:
            webbrowser.open("http://localhost:8000")
            print("A servir em http://localhost:8000 (Ctrl+C para parar)")
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
