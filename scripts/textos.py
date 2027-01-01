#!/usr/bin/env python3
"""Todos los textos de la app en una sola hoja, para traducir o corregir.

Los archivos locales/es.json y locales/en.json son la FUENTE. Este script:

  exportar    -> crea textos_para_traducir.csv (ábrelo en Excel, Numbers o Google Sheets)
  importar    -> lee ese CSV y actualiza locales/*.json
  sincronizar -> copia los textos de los JSON a los otros dos lugares donde la app
                 los usa (diccionario de i18n.py y diccionario de respaldo del HTML)
  verificar   -> revisa que los tres lugares digan lo mismo

Uso (desde la carpeta del repo):
    python scripts/textos.py exportar
    python scripts/textos.py importar [archivo.csv]
    python scripts/textos.py sincronizar
    python scripts/textos.py verificar
"""
import csv
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LOC = RAIZ / "locales"
HTML = RAIZ / "ui" / "index.html"
I18N = RAIZ / "i18n.py"
CSV_DEF = RAIZ / "textos_para_traducir.csv"
LANGS = ("es", "en")

SECCIONES = [
    ("hdr_", "Encabezados de la tabla"), ("st_", "Estados de cada fila"), ("act_", "Menú y barra de acciones"),
    ("btn_", "Botones"), ("clip_", "Panel de recorte"), ("err_", "Mensajes de error"),
    ("opt_", "Opciones de calidad"), ("deps_", "Instalación de ffmpeg / yt-dlp"),
    ("ffmpeg_", "Instalación de ffmpeg"), ("upd_", "Actualización de yt-dlp"), ("rollback_", "Respaldo de yt-dlp"),
    ("queue_", "Avisos de cola"), ("about_", "Ventana Acerca de"), ("legal_", "Aviso legal"),
    ("empty_", "Pantalla vacía"), ("keep_", "Recordar la cola al cerrar"), ("menu_", "Menú superior"), ("batch_", "Pegar varios links"), ("autoclean_", "Limpiar al llenar"), ("restart_", "Aviso de reinicio"), ("sel_", "Selección"),
]


def seccion(clave: str) -> str:
    for pref, nombre in SECCIONES:
        if clave.startswith(pref):
            return nombre
    return "Otros"


def leer_json(lg):
    return json.loads((LOC / f"{lg}.json").read_text(encoding="utf-8"))


def escribir_json(lg, d):
    (LOC / f"{lg}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def exportar():
    es, en = leer_json("es"), leer_json("en")
    with open(CSV_DEF, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["clave (no tocar)", "sección", "es (español)", "en (english)", "notas"])
        for k in es:
            w.writerow([k, seccion(k), es[k], en.get(k, ""), ""])
    print(f"Listo: {CSV_DEF}  ({len(es)} textos)")
    print("Reglas para quien traduce: no cambies la columna 'clave'; deja intactos los {nombres entre llaves}, los <strong> y los saltos de línea.")


def _placeholders(t):
    return sorted(re.findall(r"\{\w+\}", t))


def importar(ruta):
    ruta = Path(ruta) if ruta else CSV_DEF
    es, en = leer_json("es"), leer_json("en")
    cambios, avisos = 0, []
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        for fila in csv.reader(f):
            if not fila or fila[0].startswith("clave"):
                continue
            k, nuevo_es, nuevo_en = fila[0], fila[2], fila[3]
            if k not in es:
                avisos.append(f"clave desconocida, se ignora: {k}")
                continue
            for lg, nuevo, d in (("es", nuevo_es, es), ("en", nuevo_en, en)):
                if nuevo != d.get(k):
                    if _placeholders(nuevo) != _placeholders(d[k]):
                        avisos.append(f"{k} ({lg}): cambian las {{llaves}}; se ignora este cambio")
                        continue
                    d[k] = nuevo
                    cambios += 1
    escribir_json("es", es)
    escribir_json("en", en)
    for a in avisos:
        print("AVISO:", a)
    print(f"{cambios} texto(s) actualizados en locales/. Ahora corre: python scripts/textos.py sincronizar")


def _fallback_html(h):
    m = re.search(r"const FALLBACK = (\{.*?\});\n", h, re.S)
    return m, json.loads(m.group(1))


def sincronizar():
    es, en = leer_json("es"), leer_json("en")
    jsons = {"es": es, "en": en}
    # 1) diccionario de respaldo del HTML
    h = HTML.read_text(encoding="utf-8")
    m, fb = _fallback_html(h)
    for lg in LANGS:
        for k in fb[lg]:
            fb[lg][k] = jsons[lg][k]
    h = h[: m.start(1)] + json.dumps(fb, ensure_ascii=False) + h[m.end(1):]
    HTML.write_text(h, encoding="utf-8")
    # 2) diccionario interno de i18n.py (la 1ª ocurrencia de cada clave es es, la 2ª es en)
    s = I18N.read_text(encoding="utf-8")
    import importlib.util
    spec = importlib.util.spec_from_file_location("i18n_actual", I18N)
    actual = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(actual)
    claves = set(re.findall(r'^        "(\w+)": ', s, re.M))
    for k in sorted(claves):
        # solo se toca lo que realmente cambió (así i18n.py no se reformatea entero)
        if all(actual.STRINGS[lg].get(k) == jsons[lg].get(k) for lg in LANGS):
            continue
        pat = re.compile(r'(        "%s": )(?:"(?:[^"\\]|\\.)*"|\((?:\s*"(?:[^"\\]|\\.)*"\s*)+\))(,\n)' % re.escape(k))
        ms = list(pat.finditer(s))
        if len(ms) != 2 or k not in es:
            continue
        for mm, lg in reversed(list(zip(ms, LANGS))):
            s = s[: mm.start()] + mm.group(1) + json.dumps(jsons[lg][k], ensure_ascii=False) + mm.group(2) + s[mm.end():]
    I18N.write_text(s, encoding="utf-8")
    print("Sincronizado: i18n.py y el diccionario de respaldo del HTML ahora copian a locales/*.json")


def verificar():
    es, en = leer_json("es"), leer_json("en")
    jsons = {"es": es, "en": en}
    ok = True
    h = HTML.read_text(encoding="utf-8")
    _, fb = _fallback_html(h)
    for lg in LANGS:
        dif = [k for k in fb[lg] if fb[lg][k] != jsons[lg].get(k)]
        if dif:
            ok = False
            print(f"HTML ({lg}) distinto de locales/{lg}.json:", dif)
    import importlib.util
    spec = importlib.util.spec_from_file_location("i18n_check", I18N)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for lg in LANGS:
        dif = [k for k, v in mod.STRINGS[lg].items() if k in jsons[lg] and jsons[lg][k] != v]
        if dif:
            ok = False
            print(f"i18n.py ({lg}) distinto de locales/{lg}.json:", dif)
    print("Los tres lugares coinciden." if ok else "Hay diferencias: corre 'sincronizar'.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "exportar":
        exportar()
    elif cmd == "importar":
        importar(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "sincronizar":
        sincronizar()
    elif cmd == "verificar":
        verificar()
    else:
        print(__doc__)
