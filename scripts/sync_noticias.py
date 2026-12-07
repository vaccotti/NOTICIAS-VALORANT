#!/usr/bin/env python3
"""Copia las noticias publicadas de eon.fans al repo público NOTICIAS-VALORANT.

- Origen: checkout de vaccotti/eon-fans (src/content/noticias/*.md y src/assets/noticias/).
- Se copian solo los .md que no son borrador y que figuran en el listado público
  https://eon.fans/noticias/ (y sus páginas siguientes), más las imágenes que referencian.
- Se mantiene la estructura src/content/noticias + src/assets/noticias para que las rutas
  relativas de `imagen:` sigan funcionando.
- El destino se espeja: una nota retirada del sitio también se borra del repo público.
- Aborta sin cambiar nada si el listado del sitio no se puede leer, o si el sitio muestra notas que no están
  en el checkout de eon-fans (checkout desactualizado).

Uso: python3 scripts/sync_noticias.py <dir_origen_eon-fans> <dir_destino>
"""
import os
import re
import shutil
import sys
import urllib.request

SITE_LIST = "https://eon.fans/noticias/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
COL = os.path.join("src", "content", "noticias")
AST = os.path.join("src", "assets", "noticias")
EXT_MD = (".md", ".mdx")
EXT_IMG = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status != 200:
            raise RuntimeError(f"{url} -> HTTP {r.status}")
        return r.read().decode("utf-8", "replace")


def slugs_publicados():
    """Slugs enlazados desde el listado público /noticias/ y sus páginas siguientes."""
    vistos, pendientes, slugs = set(), [SITE_LIST], set()
    while pendientes:
        url = pendientes.pop()
        if url in vistos:
            continue
        vistos.add(url)
        html = fetch(url)
        for href in re.findall(r'href="(/noticias/[^"#?]+)"', html):
            if href.rstrip("/") == "/noticias" or href.endswith("rss.xml"):
                continue
            m = re.fullmatch(r"/noticias/(\d+)/", href)
            if m:
                pendientes.append("https://eon.fans" + href)
                continue
            m = re.fullmatch(r"/noticias/([^/]+)/", href)
            if m:
                slugs.add(m.group(1))
    return slugs


def frontmatter(texto):
    if not texto.startswith("---"):
        return ""
    partes = texto.split("\n---", 1)
    return partes[0][3:] if len(partes) == 2 else ""


def es_borrador(fm):
    for clave in ("draft", "borrador"):
        if re.search(rf"^\s*{clave}\s*:\s*(true|yes|si|sí)\s*$", fm, re.I | re.M):
            return True
    if re.search(r"^\s*(publicado|published)\s*:\s*(false|no)\s*$", fm, re.I | re.M):
        return True
    return False


def imagen_referenciada(fm):
    m = re.search(r'^\s*imagen\s*:\s*["\']?([^"\'\n]+?)["\']?\s*$', fm, re.M)
    return m.group(1).strip() if m else None


def dentro(base, ruta):
    base = os.path.realpath(base)
    ruta = os.path.realpath(ruta)
    return os.path.commonpath([base, ruta]) == base


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    origen, destino = sys.argv[1], sys.argv[2]
    col_o, ast_o = os.path.join(origen, COL), os.path.join(origen, AST)
    col_d, ast_d = os.path.join(destino, COL), os.path.join(destino, AST)
    if not os.path.isdir(col_o):
        sys.exit(f"No existe {col_o}")

    en_repo = {}
    borradores = []
    for nombre in sorted(os.listdir(col_o)):
        if not nombre.endswith(EXT_MD):
            continue
        with open(os.path.join(col_o, nombre), encoding="utf-8") as f:
            fm = frontmatter(f.read())
        slug = os.path.splitext(nombre)[0]
        if es_borrador(fm):
            borradores.append(slug)
            continue
        en_repo[slug] = (nombre, fm)

    en_sitio = slugs_publicados()
    if not en_sitio:
        sys.exit("El listado público de eon.fans no devolvió notas; no se modifica el repo público.")

    faltan_en_repo = sorted(en_sitio - set(en_repo) - set(borradores))
    if faltan_en_repo:
        sys.exit("El sitio muestra notas que no están en el checkout de eon-fans "
                 f"(checkout viejo o listado inesperado): {faltan_en_repo}")

    no_publicadas = sorted(set(en_repo) - en_sitio)
    elegidas = sorted(set(en_repo) & en_sitio)

    os.makedirs(col_d, exist_ok=True)
    os.makedirs(ast_d, exist_ok=True)

    imagenes = set()
    for slug in elegidas:
        nombre, fm = en_repo[slug]
        shutil.copyfile(os.path.join(col_o, nombre), os.path.join(col_d, nombre))
        ref = imagen_referenciada(fm)
        if not ref:
            continue
        src = os.path.normpath(os.path.join(col_o, ref))
        if not dentro(ast_o, src):
            sys.exit(f"{nombre}: la imagen {ref} está fuera de {AST}; revisar.")
        if not os.path.isfile(src):
            sys.exit(f"{nombre}: falta la imagen {ref}")
        rel = os.path.relpath(src, ast_o)
        os.makedirs(os.path.dirname(os.path.join(ast_d, rel)), exist_ok=True)
        shutil.copyfile(src, os.path.join(ast_d, rel))
        imagenes.add(rel)

    # Espejo: borrar del destino lo que ya no corresponde.
    nombres_ok = {en_repo[s][0] for s in elegidas}
    borrados = []
    for raiz, _, archivos in os.walk(col_d):
        for a in archivos:
            if a.endswith(EXT_MD) and (raiz != col_d or a not in nombres_ok):
                os.remove(os.path.join(raiz, a))
                borrados.append(os.path.relpath(os.path.join(raiz, a), destino))
    for raiz, _, archivos in os.walk(ast_d):
        for a in archivos:
            rel = os.path.relpath(os.path.join(raiz, a), ast_d)
            if a.lower().endswith(EXT_IMG) and rel not in imagenes:
                os.remove(os.path.join(raiz, a))
                borrados.append(os.path.relpath(os.path.join(raiz, a), destino))

    print(f"Notas copiadas: {len(elegidas)}")
    for s in elegidas:
        print(f"  + {s}")
    print(f"Imágenes copiadas: {len(imagenes)}")
    if borradores:
        print("Borradores omitidos: " + ", ".join(borradores))
    if no_publicadas:
        print("En el repo pero no en el listado público (omitidas): " + ", ".join(no_publicadas))
    if borrados:
        print("Borrados del repo público: " + ", ".join(borrados))


if __name__ == "__main__":
    main()
