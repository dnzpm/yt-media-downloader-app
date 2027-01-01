#!/usr/bin/env python3
"""
Ventana nativa macOS (pywebview) conectada al motor core.py.
Título: YT-MEDIA-DOWNLOADER
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import threading
import uuid
from pathlib import Path
from typing import Any, Optional

import webview

from i18n import t as _tr, catalogo_idioma, idiomas_disponibles
from version import APP_VERSION
from core import (
    FORMATO_DEFECTO,
    consultar_info_completa,
    ejecutar_descarga,
    extraer_url,
    extraer_urls,
    normalizar_url,
    peso_legible,
    ruta_temporal_descarga,
    tiene_ytdlp,
)

BASE_DIR = Path(__file__).resolve().parent
UI_FILE = BASE_DIR / "ui" / "index.html"

CONFIG_DIR = Path.home() / "Library" / "Application Support" / "YT-MEDIA-DOWNLOADER"
CONFIG_FILE = CONFIG_DIR / "config.json"

GITHUB_USER_URL = "https://github.com/dnzpm"
REPO_URL = "https://github.com/dnzpm/yt-media-downloader-app"

LEGAL_TEXT = 'YT-MEDIA-DOWNLOADER\nIndependent graphical user interface for managing and downloading multimedia content.\n\n1. Nature of the Tool\nYT-MEDIA-DOWNLOADER is a desktop graphical wrapper that acts solely as a visual bridge to command-line tools, installed on your computer or managed by the application. This application does not include search engines for copyrighted material or host any servers, and its author does not host, distribute, or control third-party audiovisual content.\n\n2. Local Legal Compliance and Use at Your Own Risk\nLaws regarding intellectual property, copyright, private copying, and technological protection measures vary by country or territory. It is the sole responsibility of the user to know and comply with the laws in force in their jurisdiction before downloading, converting, or storing any file, limiting usage to self-owned content, public domain works, open-licensed media, or material with explicit authorization from the rights holder.\nThis software is provided "AS IS" and "AS AVAILABLE", without warranties of any kind. The end user assumes full and exclusive responsibility for:\n- Content and platforms: Any copyright or intellectual property infringement, or violation of third-party platform Terms of Service (including, without limitation, YouTube).\n- System stability and device performance: Any malfunction, freeze, crash, unexpected shutdown, high CPU/RAM usage, overheating, data loss, or storage saturation occurring on their operating system before, during, or after running the application.\n\n3. Third-Party Credits and Licenses\nThis project is made possible by the developers and open-source communities behind the following software:\n- yt-dlp (github.com/yt-dlp/yt-dlp): Multimedia extraction engine. Source code licensed under the Unlicense (public domain). Compiled binaries (yt-dlp_macos) bundle third-party libraries under GPLv3+, MIT, BSD-3-Clause, and MPLv2 licenses, detailed in THIRD_PARTY_LICENSES.txt in the official repository.\n- FFmpeg (ffmpeg.org): Uses binaries from the FFmpeg project (a trademark of Fabrice Bellard) under LGPLv2.1+ and/or GPLv3+ licenses depending on the build. The complete source code is available in its official repositories.\n- Martin Riedl (ffmpeg.martin-riedl.de): Publishes the macOS FFmpeg builds the application downloads. Source at gitlab.com/martinr92/ffmpeg.\n- pywebview (github.com/r0x0r/pywebview): Copyright © 2014–present Roman Sirokov. Licensed under the 3-Clause BSD License.\n- PyObjC (github.com/ronaldoussoren/pyobjc): Connects the application to macOS dialogs and menus. MIT License.\n- certifi (github.com/certifi/python-certifi): Certificates for secure connections. MPL-2.0 License.\n- Python (python.org): Developed by the Python Software Foundation under the PSF License.\n- PyInstaller (github.com/pyinstaller/pyinstaller): Bundled under GPLv2+ with a bootloader exception.\n\n4. Trademarks\n"FFmpeg" is a trademark of Fabrice Bellard. "macOS" is a trademark of Apple Inc. "YouTube" and other supported platforms belong to their respective owners and are mentioned solely for descriptive compatibility purposes.\n\n========================\n\nYT-MEDIA-DOWNLOADER\nInterfaz gráfica independiente para la gestión y descarga de contenido multimedia.\n\n1. Naturaleza de la Herramienta\nYT-MEDIA-DOWNLOADER es una interfaz gráfica de escritorio (wrapper) que actúa únicamente como puente visual hacia herramientas de línea de comandos, instaladas en tu equipo o gestionadas por la aplicación. Esta aplicación no incluye buscadores de contenido protegido ni servidores propios, y su autor no aloja, distribuye ni controla material audiovisual de terceros.\n\n2. Cumplimiento Legal por País y Uso Bajo Propio Riesgo\nLas leyes sobre propiedad intelectual, derechos de autor, copia privada y medidas técnicas de protección varían según cada país o territorio. Es obligación exclusiva del usuario conocer y respetar la legislación vigente en su jurisdicción antes de descargar, convertir o almacenar cualquier archivo, limitando su uso a contenido propio, de dominio público, bajo licencias abiertas o con autorización expresa del titular.\nEste software se entrega "TAL CUAL" ("AS IS") y "SEGÚN DISPONIBILIDAD", sin garantías de ningún tipo. El usuario final asume total y exclusiva responsabilidad por:\n- Contenido y plataformas: Cualquier infracción a derechos de autor, propiedad intelectual o incumplimiento de los Términos de Servicio de plataformas de terceros (incluyendo, entre otras, YouTube).\n- Estabilidad y funcionamiento en su equipo: Cualquier fallo, bloqueo ("cuelgue"), cierre inesperado, alto consumo de CPU/RAM, temperatura, pérdida de datos o saturación de almacenamiento ocurrida en su sistema operativo antes, durante o después de ejecutar la aplicación.\n\n3. Créditos y Licencias de Terceros\nEste proyecto funciona gracias al trabajo de los creadores y comunidades de las siguientes herramientas de código abierto:\n- yt-dlp (github.com/yt-dlp/yt-dlp): Motor de extracción multimedia. Código fuente bajo licencia Unlicense (dominio público). Los ejecutables compilados (yt-dlp_macos) integran dependencias de terceros bajo licencias GPLv3+, MIT, BSD-3-Clause y MPLv2, detalladas en THIRD_PARTY_LICENSES.txt del repositorio oficial.\n- FFmpeg (ffmpeg.org): Utiliza binarios de FFmpeg (marca registrada de Fabrice Bellard) bajo licencias LGPLv2.1+ y/o GPLv3+ según la compilación. Su código fuente completo está disponible en sus repositorios oficiales.\n- Martin Riedl (ffmpeg.martin-riedl.de): Publica las compilaciones de FFmpeg para macOS que descarga la aplicación. Código en gitlab.com/martinr92/ffmpeg.\n- pywebview (github.com/r0x0r/pywebview): Copyright © 2014–presente Roman Sirokov. Licencia BSD de 3 cláusulas.\n- PyObjC (github.com/ronaldoussoren/pyobjc): Conecta la aplicación con los avisos y menús de macOS. Licencia MIT.\n- certifi (github.com/certifi/python-certifi): Certificados para conexiones seguras. Licencia MPL-2.0.\n- Python (python.org): Desarrollado por la Python Software Foundation bajo licencia PSF.\n- PyInstaller (github.com/pyinstaller/pyinstaller): Empaquetado bajo licencia GPLv2+ con excepción de bootloader.\n\n4. Marcas Registradas\n"FFmpeg" es una marca registrada de Fabrice Bellard. "macOS" es una marca registrada de Apple Inc. "YouTube" y demás plataformas compatibles pertenecen a sus respectivos propietarios y se mencionan únicamente con fines descriptivos.'

def detectar_idioma_sistema() -> str:
    """Detecta idioma del sistema: 'es_AR' -> 'es', 'en_US' -> 'en'. Fallback: 'es'."""
    import locale
    try:
        loc = locale.getdefaultlocale()[0] or "es"
        lang = loc.split("_")[0].lower()
        return lang if lang in idiomas_disponibles() else "es"
    except Exception:
        return "es"


def _idioma_efectivo() -> str:
    """Idioma activo: config.lang si esta, sino deteccion del sistema."""
    try:
        cfg = _leer_config()
        lang = str(cfg.get("lang") or "").strip().lower()
        if lang in idiomas_disponibles():
            return lang
    except Exception:
        pass
    return detectar_idioma_sistema()


def _leer_config() -> dict[str, Any]:
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def _guardar_config(updates: dict[str, Any]) -> None:
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        data = _leer_config()
        data.update(updates)
        tmp_file = CONFIG_FILE.with_suffix(".json.tmp")
        tmp_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp_file.replace(CONFIG_FILE)
    except Exception:
        pass


def _cargar_carpeta_config() -> Path:
    default_folder = Path.home() / "Downloads"
    data = _leer_config()
    raw = data.get("folder")
    if isinstance(raw, str) and raw.strip():
        candidata = Path(raw).expanduser()
        if candidata.exists() and candidata.is_dir():
            return candidata
    return default_folder


def _guardar_carpeta_config(folder: Path) -> None:
    _guardar_config({"folder": str(folder)})


def _cargar_auto_config() -> bool:
    data = _leer_config()
    if "auto" in data:
        return bool(data["auto"])
    return True


TEMAS = ("auto", "light", "dark")


def _cargar_tema_config() -> str:
    """Apariencia elegida: auto (sigue al Mac), light o dark."""
    t = str(_leer_config().get("theme") or "auto")
    return t if t in TEMAS else "auto"


def _mac_en_oscuro() -> bool:
    try:
        r = subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"],
                           capture_output=True, text=True, timeout=2)
        return r.returncode == 0 and "dark" in (r.stdout or "").lower()
    except Exception:
        return False


def _aplicar_apariencia_macos(tema: str) -> None:
    """Barra de título, menús y alertas acompañan al tema. Llamar desde el hilo principal."""
    try:
        from AppKit import NSApp, NSAppearance
        nombre = {"light": "NSAppearanceNameAqua", "dark": "NSAppearanceNameDarkAqua"}.get(tema)
        NSApp().setAppearance_(NSAppearance.appearanceNamed_(nombre) if nombre else None)
    except Exception as exc:
        print(f"[apariencia] {exc}", file=sys.stderr)


def _cargar_auto_clean_config() -> bool:
    return bool(_leer_config().get("auto_clean", False))


def _cargar_keep_queue_config() -> bool:
    data = _leer_config()
    if "keep_queue" in data:
        return bool(data["keep_queue"])
    return False


def _cargar_cola_config() -> list[dict[str, Any]]:
    if not _cargar_keep_queue_config():
        return []
    data = _leer_config()
    raw = data.get("queue_items")
    if not isinstance(raw, list):
        return []
    limpia: list[dict[str, Any]] = []
    for it in raw:
        if not isinstance(it, dict) or not it.get("url"):
            continue
        item = dict(it)
        if not item.get("norm"):
            try:
                item["norm"] = normalizar_url(item["url"])
            except Exception:
                item["norm"] = item["url"]
        if item.get("status") in ("descargando", "consultando"):
            item["status"] = "listo"
        item["frac"] = 1.0 if item.get("status") == "descargado" else 0.0
        item["eta"] = None
        limpia.append(item)
    return limpia


def _es_url_youtube(url: str) -> bool:
    # Match exacto de dominio (la versión anterior usaba substring y daba
    # falsos positivos con dominios tipo "notyoutube.com"). También se
    # prepende scheme si falta para que urlparse() devuelva netloc.
    from urllib.parse import urlparse
    u = (url or "").strip()
    if u and "://" not in u:
        u = "https://" + u
    try:
        host = urlparse(u).netloc.lower()
    except Exception:
        return False
    if not host:
        return False
    host = host.removeprefix("www.")
    return (
        host == "youtu.be"
        or host.endswith(".youtu.be")
        or host == "youtube.com"
        or host.endswith(".youtube.com")
    )


def _confirmar_enlace_no_youtube(url: str) -> bool:
    """Estética B2 (NSAlert con ícono app arriba). Retorna True si el usuario elige Aceptar."""
    lang = _idioma_efectivo()
    elegido = _alerta_nativa(
        titulo=_tr("non_yt_title", lang=lang),
        mensaje=_tr("non_yt_msg", lang=lang, url=url),
        botones=[_tr("btn_cancel", lang=lang), _tr("btn_accept", lang=lang)],
        icono=True,
        default_idx=0,     # Cancelar
        cancel_idx=0,      # Esc = Cancelar
    )
    return elegido == _tr("btn_accept", lang=lang)


def _leer_portapapeles_macos() -> str:
    try:
        r = subprocess.run(["pbpaste"], capture_output=True, text=True, timeout=2)
        if r.returncode == 0:
            return (r.stdout or "").strip()
    except Exception:
        pass
    return ""


def _mover_a_papelera(p: Path) -> None:
    """Manda el archivo a la Papelera (se puede recuperar), en vez de borrarlo para siempre."""
    ruta = str(p).replace("\\", "\\\\").replace('"', '\\"')
    script = f'tell application "Finder" to delete POSIX file "{ruta}"'
    subprocess.run(["osascript", "-e", script], check=True, capture_output=True, timeout=30)


def _mostrar_dialogo_macos(titulo: str, texto: str, url_opcional: str | None = None) -> None:
    """Diálogo informativo con estética unificada (NSAlert nativo).
    Auto-scroll si el texto es muy largo (por ejemplo, Aviso Legal)."""
    if url_opcional:
        botones = ["Abrir enlace", "Cerrar"]
        default_idx = 1   # Cerrar por defecto
    else:
        botones = ["Cerrar"]
        default_idx = 0

    elegido = _alerta_nativa(
        titulo=titulo,
        mensaje=texto,
        botones=botones,
        icono=True,
        default_idx=default_idx,
        cancel_idx=default_idx,
        scroll=len(texto) > 400,
    )
    if url_opcional and elegido == "Abrir enlace":
        subprocess.run(["open", url_opcional], check=False)


QUEUE_WARN_AT = 11
MAX_QUEUE_ITEMS = 20
MAX_BATCH = 11   # links que se pueden pegar de una vez


def _textos_centrados(alert, titulo: str, mensaje: str, contenido=None, ancho: int = 260) -> None:
    """Pone título y mensaje como textos propios, centrados. Los de NSAlert los alinea macOS
    según el largo (unos al centro, otros a la izquierda) y no deja elegir.
    `contenido` es una vista extra que va debajo del título (el texto largo con scroll)."""
    try:
        from AppKit import NSFont, NSMakeRect, NSMakeSize, NSTextField, NSView

        def etiqueta(texto, fuente):
            campo = NSTextField.wrappingLabelWithString_(texto)
            campo.setFont_(fuente)
            campo.setAlignment_(1)          # NSTextAlignmentCenter
            campo.setSelectable_(False)
            campo.setPreferredMaxLayoutWidth_(ancho)
            alto = campo.sizeThatFits_(NSMakeSize(ancho, 10000)).height
            return campo, alto

        partes = []                         # de abajo hacia arriba
        if contenido is not None:
            partes.append((contenido, contenido.frame().size.height))
        elif mensaje:
            partes.append(etiqueta(mensaje, NSFont.systemFontOfSize_(13.0)))
        if titulo:
            partes.append(etiqueta(titulo, NSFont.boldSystemFontOfSize_(13.0)))

        caja = NSView.alloc().initWithFrame_(NSMakeRect(0, 0, ancho, 10))
        y = 0.0
        for vista, alto in partes:
            w = vista.frame().size.width if vista is contenido else ancho
            vista.setFrame_(NSMakeRect((ancho - w) / 2, y, w, alto))
            caja.addSubview_(vista)
            y += alto + 10
        caja.setFrameSize_(NSMakeSize(ancho, max(0.0, y - 10)))
        alert.setAccessoryView_(caja)
        alert.setMessageText_("")
        alert.setInformativeText_("")
    except Exception as exc:
        # Si algo falla, quedan los textos normales del sistema
        print(f"[textos_centrados] {exc}", file=sys.stderr)
        alert.setMessageText_(titulo or "")
        alert.setInformativeText_(mensaje or "")
        if contenido is not None:
            alert.setAccessoryView_(contenido)


def _centrar_alerta(alert) -> None:
    """Centra ícono, título y mensaje de un NSAlert (macOS reciente los alinea a la izquierda).
    AppKit no ofrece una opción para esto: si algo falla, la alerta queda como la dibuja el sistema."""
    try:
        from AppKit import NSImageView, NSStackView, NSTextField

        CENTRO = 9                          # NSLayoutAttributeCenterX
        LATERALES = (1, 2, 5, 6, CENTRO)    # izquierda, derecha, inicio, fin, centro
        contenido = alert.window().contentView()
        accesorio = alert.accessoryView()
        textos, iconos = [], []

        def recorrer(vista) -> None:
            for v in vista.subviews():
                if accesorio is not None and v.isEqual_(accesorio):
                    continue
                if v.isKindOfClass_(NSTextField):
                    if not str(v.stringValue()):
                        v.setHidden_(True)
                    else:
                        textos.append(v)
                elif v.isKindOfClass_(NSImageView):
                    if v.frame().size.width >= 32 and not v.isHidden():
                        iconos.append(v)
                else:
                    recorrer(v)

        def soltar_lados(v) -> None:
            padre = v.superview()
            while padre is not None:
                for c in list(padre.constraints()):
                    a, b = c.firstItem(), c.secondItem()
                    if (a is not None and a.isEqual_(v) and c.firstAttribute() in LATERALES) or (
                        b is not None and b.isEqual_(v) and c.secondAttribute() in LATERALES
                    ):
                        c.setActive_(False)
                if padre.isEqual_(contenido):
                    break
                padre = padre.superview()

        recorrer(contenido)
        ancho = contenido.frame().size.width
        for v in textos + iconos:
            es_texto = v in textos
            if es_texto:
                v.setAlignment_(1)          # NSTextAlignmentCenter
            padre = v.superview()
            marco = v.frame()
            if padre.isKindOfClass_(NSStackView):
                if padre.orientation() == 1:
                    padre.setAlignment_(CENTRO)
            elif v.translatesAutoresizingMaskIntoConstraints():
                if es_texto:
                    margen = max(16.0, marco.origin.x)
                    marco.size.width = max(marco.size.width, padre.frame().size.width - 2 * margen)
                marco.origin.x = (padre.frame().size.width - marco.size.width) / 2
                v.setFrame_(marco)
            else:
                izquierda = contenido.convertRect_fromView_(v.bounds(), v).origin.x
                soltar_lados(v)
                v.centerXAnchor().constraintEqualToAnchor_(contenido.centerXAnchor()).setActive_(True)
                if es_texto:
                    w = max(marco.size.width, ancho - 2 * max(16.0, izquierda))
                    v.widthAnchor().constraintEqualToConstant_(w).setActive_(True)
    except Exception as exc:
        print(f"[centrar_alerta] {exc}", file=sys.stderr)


def _alerta_nativa(
    titulo: str,
    mensaje: str,
    botones: list[str],
    icono: bool = True,
    default_idx: int = 0,
    cancel_idx: int | None = None,
    ancho: int = 420,
    scroll: bool = False,
    alto_scroll: int = 280,
) -> str:
    """
    Diálogo modal con NSAlert nativo. Layout:
      [icono app]         <- arriba, centrado (default de Sequoia)
      [titulo bold]       <- messageText_
      [mensaje]           <- informativeText_ (o scroll si es largo)
      [botones]

    Devuelve el título del botón elegido (str).
    Si NSAlert falla, cae a osascript.
    """
    try:
        from AppKit import (
            NSAlert, NSApp, NSImage, NSMakeSize,
            NSScrollView, NSTextView, NSMakeRect, NSFont,
        )
        from PyObjCTools import AppHelper

        done = threading.Event()
        chosen = {"btn": botones[default_idx] if 0 <= default_idx < len(botones) else botones[0]}

        def _show() -> None:
            try:
                alert = NSAlert.alloc().init()
                largo = None

                if scroll or len(mensaje or "") > 400:
                    # Texto largo: va con scroll, debajo del título
                    scroll_view = NSScrollView.alloc().initWithFrame_(
                        NSMakeRect(0, 0, ancho - 20, alto_scroll)
                    )
                    scroll_view.setHasVerticalScroller_(True)
                    scroll_view.setBorderType_(1)
                    text_view = NSTextView.alloc().initWithFrame_(
                        NSMakeRect(0, 0, ancho - 40, alto_scroll)
                    )
                    text_view.setEditable_(False)
                    text_view.setSelectable_(True)
                    text_view.setFont_(NSFont.systemFontOfSize_(12.0))
                    # [FIX A.2] NSTextView no hace word-wrap por default.
                    # Configurar el textContainer con widthTracksTextView para
                    # que el texto envuelva en varias lineas (no 1 sola larga).
                    text_view.setHorizontallyResizable_(False)
                    text_view.setVerticallyResizable_(True)
                    tc = text_view.textContainer()
                    tc.setContainerSize_(NSMakeSize(ancho - 40, 10000))
                    tc.setWidthTracksTextView_(True)
                    text_view.setString_(mensaje or "")
                    scroll_view.setDocumentView_(text_view)
                    largo = scroll_view
                    try:
                        from AppKit import NSPoint, NSRange
                        lm = text_view.layoutManager()
                        if lm is not None:
                            lm.ensureLayoutForTextContainer_(tc)
                            used = lm.usedRectForTextContainer_(tc)
                            text_view.setFrameSize_(NSMakeSize(ancho - 40, max(alto_scroll, used.size.height + 16)))
                        text_view.setSelectedRange_(NSRange(0, 0))
                        text_view.scrollRangeToVisible_(NSRange(0, 0))
                        clip = scroll_view.contentView()
                        doc_h = text_view.frame().size.height
                        clip_h = clip.bounds().size.height
                        y_top = max(0.0, doc_h - clip_h) if not text_view.isFlipped() else 0.0
                        clip.scrollToPoint_(NSPoint(0.0, y_top))
                        scroll_view.reflectScrolledClipView_(clip)
                    except Exception:
                        pass
                _textos_centrados(alert, titulo, mensaje, largo, ancho - 20 if largo is not None else 260)

                if not icono:
                    alert.setIcon_(NSImage.alloc().initWithSize_(NSMakeSize(1, 1)))
                # Si icono=True: dejar default (app icon, top-center en Sequoia)

                _es_legal = ("legal" in (titulo or "").lower() or "licenc" in (titulo or "").lower())
                _lang = str(_leer_config().get("lang") or detectar_idioma_sistema() or "es").lower()
                for b in botones:
                    _lbl = b
                    if _es_legal and str(b).strip().lower() == "cerrar":
                        _lbl = _tr("btn_agree", lang=_lang)
                    alert.addButtonWithTitle_(_lbl)

                buttons = alert.buttons()
                if 0 <= default_idx < buttons.count():
                    buttons.objectAtIndex_(default_idx).setKeyEquivalent_("\r")
                if cancel_idx is not None and cancel_idx != default_idx and 0 <= cancel_idx < buttons.count():
                    buttons.objectAtIndex_(cancel_idx).setKeyEquivalent_("\x1b")

                try:
                    alert.layout()
                    if scroll and "text_view" in locals() and "scroll_view" in locals():
                        from AppKit import NSPoint, NSRange
                        text_view.scrollRangeToVisible_(NSRange(0, 0))
                        clip = scroll_view.contentView()
                        doc_h = text_view.frame().size.height
                        clip_h = clip.bounds().size.height
                        y_top = max(0.0, doc_h - clip_h) if not text_view.isFlipped() else 0.0
                        clip.scrollToPoint_(NSPoint(0.0, y_top))
                        scroll_view.reflectScrolledClipView_(clip)
                except Exception:
                    pass
                _centrar_alerta(alert)
                NSApp().activateIgnoringOtherApps_(True)
                                # _YTD_LEGAL_TOP_AFTER_MODAL
                try:
                    if scroll and "text_view" in locals() and "scroll_view" in locals():
                        from Foundation import NSMakePoint, NSTimer
                        from PyObjCTools import AppHelper

                        def _go_top_now():
                            try:
                                text_view.scrollToBeginningOfDocument_(None)
                                clip = scroll_view.contentView()
                                doc = scroll_view.documentView()
                                if doc is not None and clip is not None:
                                    y = 0.0 if doc.isFlipped() else max(0.0, doc.frame().size.height - clip.bounds().size.height)
                                    clip.scrollToPoint_(NSMakePoint(0.0, y))
                                    scroll_view.reflectScrolledClipView_(clip)
                            except Exception:
                                pass

                        AppHelper.callAfter(_go_top_now)
                        # Un segundo empujón breve por si AppKit ajusta el accessoryView al abrir
                        try:
                            from AppKit import NSRunLoop, NSDefaultRunLoopMode, NSModalPanelRunLoopMode
                            def _timer_cb(_t):
                                _go_top_now()
                            t = NSTimer.scheduledTimerWithTimeInterval_repeats_block_(0.08, False, _timer_cb)
                            rl = NSRunLoop.currentRunLoop()
                            rl.addTimer_forMode_(t, NSModalPanelRunLoopMode)
                            rl.addTimer_forMode_(t, NSDefaultRunLoopMode)
                        except Exception:
                            pass
                except Exception:
                    pass
                resp = int(alert.runModal())
                idx = resp - 1000
                if 0 <= idx < len(botones):
                    chosen["btn"] = botones[idx]
            finally:
                done.set()

        AppHelper.callAfter(_show)
        done.wait()
        return chosen["btn"]
    except Exception as exc:
        print(f"[alerta_nativa] NSAlert falló: {exc}", file=sys.stderr)

    # ---- Fallback: osascript ----
    msg_esc = (mensaje or "").replace("\\", "\\\\").replace('"', '\\"')
    t_esc = (titulo or "Aviso").replace('"', '\\"')
    btns = ", ".join(f'"{b}"' for b in botones)
    default_btn = botones[default_idx] if 0 <= default_idx < len(botones) else botones[0]
    try:
        r = subprocess.run(
            ["osascript", "-e",
             f'display dialog "{msg_esc}" buttons {{{btns}}} '
             f'default button "{default_btn}" with title "{t_esc}"'],
            capture_output=True, text=True, timeout=60,
        )
        out = r.stdout or ""
        for b in botones:
            if b in out:
                return b
    except Exception:
        pass
    return botones[default_idx] if 0 <= default_idx < len(botones) else botones[0]



def _alerta_cola_simple(titulo: str, mensaje: str, botones: list[str]) -> str:
    """Wrapper por compatibilidad con deps_hook y app.py.
    Internamente delega en _alerta_nativa (estética B2 unificada)."""
    return _alerta_nativa(
        titulo=titulo or "¡ATENCIÓN!",
        mensaje=mensaje,
        botones=botones,
        icono=True,
        default_idx=0,
    )


def _confirmar_dependencia(titulo: str, mensaje: str, botones: list[str]) -> str:
    """Confirmación de descargas (ffmpeg, yt-dlp): el botón principal (Enter) es el último,
    por ejemplo 'Descargar' o 'Actualizar', no 'Cancelar'."""
    return _alerta_nativa(
        titulo=titulo or "¡ATENCIÓN!",
        mensaje=mensaje,
        botones=botones,
        icono=True,
        default_idx=max(0, len(botones) - 1),
        cancel_idx=0,      # Esc = Cancelar
    )


class BridgeAPI:
    def open_about(self) -> dict[str, Any]:
        texto = (
            f"YT-MEDIA-DOWNLOADER (v{APP_VERSION} — macOS)\n"
            "Hecho con 🤖🍺 para ayudar en tus tareas\n\n"
            f"Autor: {GITHUB_USER_URL}\n"
            "Complementos gestionados en ~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin/"
        )
        threading.Thread(target=_mostrar_dialogo_macos, args=("Acerca de YT-MEDIA-DOWNLOADER", texto, REPO_URL), daemon=True).start()
        return {"ok": True}

    def open_legal(self) -> dict[str, Any]:
        lang = _idioma_efectivo()
        threading.Thread(target=_mostrar_dialogo_macos, args=(_tr("legal_title", lang=lang), LEGAL_TEXT, None), daemon=True).start()
        return {"ok": True}

    def get_catalog(self) -> dict[str, Any]:
        """Textos del idioma activo para la interfaz (incluye idiomas de la comunidad)."""
        lang = _idioma_efectivo()
        return {"lang": lang, "strings": catalogo_idioma(lang)}

    def read_clipboard(self) -> str:
        return _leer_portapapeles_macos()

    def __init__(self) -> None:
        self._window: Optional[webview.Window] = None
        self._folder: Path = _cargar_carpeta_config()
        self._auto: bool = _cargar_auto_config()
        self._keep_queue: bool = _cargar_keep_queue_config()
        self._auto_clean: bool = _cargar_auto_clean_config()
        self._busy: bool = False
        self._items: list[dict[str, Any]] = _cargar_cola_config()
        self._priority_ids: list[str] = []
        self._forced_ids: set[str] = set()   # ids que el usuario mandó descargar con el botón Descargar
        self._processes: dict[str, Any] = {}
        self._clip_canceling: set[str] = set()
        self._clip_requeue: set[str] = set()
        self._paused_ids: set[str] = set()
        self._meta_cache: dict[str, dict[str, Any]] = {}
        self._consultas = threading.Semaphore(1)   # de a una, más seguro con YouTube
        self._lock = threading.RLock()
        self._queue_warned: bool = False
        self._dl_active: bool = False
        self._force_queue: bool = False   # [FIX A.7] force para "Descargar todo"

    def _eval(self, js: str) -> None:
        if self._window is not None:
            try:
                self._window.evaluate_js(js)
            except Exception as exc:
                print(f"[eval] {exc}", file=sys.stderr)

    def _set_note(self, texto: str) -> None:
        """Muestra un aviso corto en el pie (junto a 'N en cola'). Texto vacío = lo quita."""
        self._eval(f"window.__YT_APP__ && window.__YT_APP__.setNote({json.dumps(texto or '', ensure_ascii=False)});")

    def _notify_simple(self, titulo: str, msg: str) -> None:
        _alerta_cola_simple(titulo, msg, [_tr("btn_accept", lang=_idioma_efectivo())])

    def _persist_queue_if_enabled(self) -> None:
        if not self._keep_queue:
            return
        snapshot = []
        for it in self._items:
            cp = dict(it)
            if cp.get("status") in ("descargando", "consultando"):
                cp["status"] = "listo"
            cp["frac"] = 1.0 if cp.get("status") == "descargado" else 0.0
            cp["eta"] = None
            snapshot.append(cp)
        _guardar_config({"queue_items": snapshot})

    def _state_payload(self) -> dict[str, Any]:
        """Extraído para no duplicar con get_state()."""
        return {
            "items": self._items,
            "auto": self._auto,
            "keep_queue": self._keep_queue,
            "auto_clean": self._auto_clean,
            "busy": self._busy,
            "folder": str(self._folder),
            "lang": _idioma_efectivo(),
            "theme": _cargar_tema_config(),
        }

    def _sync_state(self, persist: bool = True) -> None:
        # evaluate_js FUERA del lock (libera para otros hilos mientras el JS corre).
        # Requiere RLock porque varios callers ya tienen el lock tomado.
        with self._lock:
            if persist:
                self._persist_queue_if_enabled()
            payload = self._state_payload()
        self._eval(
            f"window.__YT_APP__ && window.__YT_APP__.setState("
            f"{json.dumps(payload, ensure_ascii=False)});"
        )

    def check_deps_async(self, check_updates: bool = True) -> dict[str, Any]:
        from deps_hook import check_and_prompt_deps
        check_and_prompt_deps(self, _confirmar_dependencia, self._notify_simple,
                              check_updates=check_updates)
        return {"ok": True}

    def install_ffmpeg_async(self) -> dict[str, Any]:
        from deps_hook import install_ffmpeg_on_demand
        install_ffmpeg_on_demand(self, _confirmar_dependencia, self._notify_simple)
        return {"ok": True}

    def rollback_ytdlp_async(self) -> dict[str, Any]:
        from deps_hook import rollback_ytdlp
        rollback_ytdlp(self, self._notify_simple)
        return {"ok": True}

    def get_state(self) -> dict[str, Any]:
        with self._lock:
            return self._state_payload()

    def toggle_auto_clean(self) -> dict[str, Any]:
        with self._lock:
            self._auto_clean = not self._auto_clean
            _guardar_config({"auto_clean": self._auto_clean})
            self._sync_state()
        return {"auto_clean": self._auto_clean}

    def _limpiar_terminados(self) -> None:
        """Con Auto-limpiar, los ya descargados salen de la lista al agregar links nuevos."""
        if not self._auto_clean:
            return
        with self._lock:
            quedan = [x for x in self._items if x.get("status") not in ("descargado", "completo", "completado")]
            if len(quedan) != len(self._items):
                self._items = quedan
                self._queue_warned = len(quedan) >= QUEUE_WARN_AT
                self._sync_state()

    def _hacer_espacio(self, nuevos: int, lg: str) -> str:
        """Si no caben, limpia los descargados (preguntando, salvo que el botón esté activo).
        Devuelve "" (no hubo aviso), "aviso" o "cancelado"."""
        descargados = ("descargado", "completo", "completado")

        def falta() -> bool:
            with self._lock:
                return len(self._items) + nuevos > MAX_QUEUE_ITEMS

        def limpiar() -> None:
            with self._lock:
                self._items = [x for x in self._items if x.get("status") not in descargados]
                self._queue_warned = len(self._items) >= QUEUE_WARN_AT
                self._sync_state()

        if not falta():
            return ""
        with self._lock:
            hay = any(x.get("status") in descargados for x in self._items)
        if hay and not self._auto_clean:
            elegido = _alerta_nativa(
                titulo=_tr("queue_full_title", lang=lg),
                mensaje=_tr("queue_full_msg", lang=lg, max_items=MAX_QUEUE_ITEMS),
                botones=[_tr("btn_cancel", lang=lg), _tr("btn_clean_go", lang=lg)],
                icono=True,
                default_idx=1,
                cancel_idx=0,
            )
            if elegido != _tr("btn_clean_go", lang=lg):
                return "cancelado"
            limpiar()
            return "aviso"
        if hay:
            limpiar()
        if not falta():
            return ""
        _alerta_cola_simple(
            _tr("queue_full_title", lang=lg),
            _tr("queue_full_none_msg", lang=lg, max_items=MAX_QUEUE_ITEMS),
            [_tr("btn_accept", lang=lg)],
        )
        return "aviso"

    def toggle_keep_queue(self) -> dict[str, Any]:
        with self._lock:
            self._keep_queue = not self._keep_queue
            _guardar_config({"keep_queue": self._keep_queue})
            if not self._keep_queue:
                _guardar_config({"queue_items": []})
            self._sync_state()
        return {"keep_queue": self._keep_queue}

    def _find(self, item_id: str) -> Optional[dict[str, Any]]:
        return next((x for x in self._items if x["id"] == item_id), None)

    def add_url(self, raw_text: str) -> dict[str, Any]:
        texto = (raw_text or "").strip() or _leer_portapapeles_macos()
        varios = extraer_urls(texto)
        if len(varios) > 1:
            return self._add_varios(varios)
        url = extraer_url(texto)
        if not url:
            return {"ok": False, "message": _tr("invalid_url", lang=_idioma_efectivo())}
        if not _es_url_youtube(url) and not _confirmar_enlace_no_youtube(url):
            return {"ok": True, "cancelled": True, "message": ""}

        norm = normalizar_url(url)
        self._limpiar_terminados()

        # 1) Límite máximo (fuera del lock, porque puede abrir un aviso).
        if self._hacer_espacio(1, _idioma_efectivo()) == "cancelado":
            return {"ok": False, "silent": True}
        with self._lock:
            if len(self._items) >= MAX_QUEUE_ITEMS:
                return {"ok": False, "silent": True}

        # 2) Evaluar advertencia de cola fuera del lock y revalidar al reentrar.
        mostrar_aviso = False
        conteo_aviso = 0
        with self._lock:
            actual_len = len(self._items)
            if actual_len < QUEUE_WARN_AT:
                self._queue_warned = False
            elif (actual_len + 1) >= QUEUE_WARN_AT and not self._queue_warned:
                self._queue_warned = True
                mostrar_aviso = True
                conteo_aviso = actual_len + 1

        if mostrar_aviso:
            _lg = _idioma_efectivo()
            _alerta_cola_simple(
                _tr("queue_warn_title", lang=_lg),
                _tr("queue_warn_msg", lang=_lg, count=conteo_aviso),
                [_tr("btn_accept", lang=_lg)],
            )

        with self._lock:
            if len(self._items) >= MAX_QUEUE_ITEMS:
                return {"ok": False, "silent": True}
        return self._encolar(url, norm)

    def _add_varios(self, urls: list[str]) -> dict[str, Any]:
        """Varios links de una vez: hasta MAX_BATCH, con confirmación desde ese número."""
        lg = _idioma_efectivo()
        total = len(urls)
        confirmado = total >= MAX_BATCH
        if confirmado:
            clave = "batch_over_msg" if total > MAX_BATCH else "batch_msg"
            elegido = _alerta_nativa(
                titulo=_tr("batch_title", lang=lg, count=MAX_BATCH),
                mensaje=_tr(clave, lang=lg, count=MAX_BATCH, total=total),
                botones=[_tr("btn_cancel", lang=lg), _tr("btn_accept", lang=lg)],
                icono=True,
                default_idx=1,
                cancel_idx=0,
            )
            if elegido != _tr("btn_accept", lang=lg):
                return {"ok": True, "cancelled": True, "message": ""}
            urls = urls[:MAX_BATCH]
        urls = [u for u in urls if _es_url_youtube(u) or _confirmar_enlace_no_youtube(u)]
        if not urls:
            return {"ok": True, "cancelled": True, "message": ""}

        self._limpiar_terminados()
        espacio = self._hacer_espacio(len(urls), lg)
        if espacio == "cancelado":
            return {"ok": True, "cancelled": True, "message": ""}

        # Mismo aviso de cola larga, una sola vez (si no se confirmó ya la tanda)
        avisar = False
        with self._lock:
            antes = len(self._items)
            quedan = min(antes + len(urls), MAX_QUEUE_ITEMS)
            if antes < QUEUE_WARN_AT:
                self._queue_warned = False
            if quedan >= QUEUE_WARN_AT and not self._queue_warned:
                self._queue_warned = True
                avisar = not (confirmado or espacio == "aviso")
        if avisar:
            _alerta_cola_simple(
                _tr("queue_warn_title", lang=lg),
                _tr("queue_warn_msg", lang=lg, count=quedan),
                [_tr("btn_accept", lang=lg)],
            )

        for url in urls:
            with self._lock:
                if len(self._items) >= MAX_QUEUE_ITEMS:
                    break
            self._encolar(url, normalizar_url(url))
        return {"ok": True}

    def _encolar(self, url: str, norm: str) -> dict[str, Any]:
        with self._lock:
            # Regla 1: si el enlace ya está en la cola, queda como "duplicado" y el usuario decide.
            # Regla 2: si el archivo ya existe en la carpeta de destino, se descarga igual y el nuevo
            #          lleva fecha y hora (eso lo resuelve core.ruta_sin_colision al terminar).
            es_dup = any(
                (x.get("norm") or normalizar_url(x["url"])) == norm and x["status"] != "error"
                for x in self._items
            )
            cached = self._meta_cache.get(norm)
            meta = cached or {}
            item: dict[str, Any] = {
                "id": uuid.uuid4().hex[:8],
                "url": url,
                "norm": norm,
                "title": meta.get("titulo", url),
                "status": "duplicado" if es_dup else ("listo" if cached else "consultando"),
                "error": "",
                "options": meta.get("opciones", []),
                "active_option": meta.get("opcion_activa") or {
                    "label": "Por defecto", "short": "MP4", "fmt_spec": FORMATO_DEFECTO,
                    "merge_ext": "mp4", "solo_audio": False, "bytes": 0,
                },
                "size": meta.get("peso", "…"),
                "duration": meta.get("duracion", "…"),
                "bytes": meta.get("bytes", 0),
                "frac": 0.0,
                "eta": None,
                "route": None,
                "clip_start": None,
                "clip_end": None,
            }
            self._items.append(item)
            self._sync_state()

        if cached:
            if item["status"] == "listo" and self._auto:
                self.start_queue(force=False)   # [FIX A.7] auto → respeta _auto
        else:
            threading.Thread(target=self._query_worker, args=(item["id"], url, norm), daemon=True).start()
        return {"ok": True}

    def _query_worker(self, item_id: str, url: str, norm: str) -> None:
        with self._consultas:
            info, err = consultar_info_completa(url)   # reintenta solo si el error es pasajero
        arrancar = False
        with self._lock:
            it = self._find(item_id)
            if not it:
                return
            if info:
                self._meta_cache[norm] = info
                it.update(
                    title=info["titulo"], options=info["opciones"], active_option=info["opcion_activa"],
                    size=info["peso"], duration=info["duracion"], bytes=info["bytes"],
                )
                if it["status"] == "consultando":
                    self._clip_canceling.discard(item_id)
                    it["status"] = "listo"
                    it["error"] = ""
                    arrancar = self._auto or item_id in self._forced_ids
            else:
                etiqueta_err = (err or "Error")[:60]
                it.update(status="error", error=etiqueta_err, size="—", duration="—")
                try:
                    from deps_manager import SINTOMAS_CORE_YT_DLP, registrar_sintoma_fallo
                    if etiqueta_err in SINTOMAS_CORE_YT_DLP:
                        registrar_sintoma_fallo(etiqueta_err, url)
                except Exception:
                    pass
            self._sync_state()
        if arrancar:
            self.start_queue(force=False)   # [FIX A.7b] auto → no force

    def set_clip(self, item_id: str, clip_start: Optional[str], clip_end: Optional[str]) -> dict[str, Any]:
        from core import parsear_tiempo_seg, normalizar_tiempo_str
        ini_s = (clip_start or "").strip()
        fin_s = (clip_end or "").strip()
        if not ini_s and not fin_s:
            ini_norm = fin_norm = None
        else:
            if not ini_s or not fin_s:
                return {"ok": False, "message": _tr("clip_missing_bounds", lang=_idioma_efectivo())}
            s_ini = parsear_tiempo_seg(ini_s)
            s_fin = parsear_tiempo_seg(fin_s)
            if s_ini is None or s_fin is None:
                return {"ok": False, "message": _tr("clip_invalid_format", lang=_idioma_efectivo())}
            if s_ini >= s_fin:
                return {"ok": False, "message": _tr("clip_start_ge_end", lang=_idioma_efectivo())}
            ini_norm = normalizar_tiempo_str(ini_s)
            fin_norm = normalizar_tiempo_str(fin_s)
            if not ini_norm or not fin_norm:
                return {"ok": False, "message": _tr("clip_normalize_err", lang=_idioma_efectivo())}

        detener = None
        with self._lock:
            it = self._find(item_id)
            if not it:
                return {"ok": False, "message": _tr("item_not_found", lang=_idioma_efectivo())}
            it["clip_start"] = ini_norm
            it["clip_end"] = fin_norm
            it["route"] = None
            it["frac"] = 0.0
            it["eta"] = None
            it["error"] = ""
            it["status"] = "listo"
            detener = self._processes.pop(item_id, None)
            if detener is not None:
                self._clip_canceling.add(item_id)
                if self._auto:
                    self._clip_requeue.add(item_id)
            self._sync_state()

        if detener is not None:
            try:
                detener.terminate()
            except Exception:
                pass
        if self._auto and detener is None:
            self.start_queue(force=False)   # [FIX A.7b] auto → no force
        return {"ok": True}

    def set_quality(self, item_id: str, option_index: int) -> dict[str, Any]:
        with self._lock:
            it = self._find(item_id)
            if not it:
                return {"ok": False}
            opts = it.get("options") or []
            if not (0 <= option_index < len(opts)):
                return {"ok": False}
            op = opts[option_index]
            it["active_option"] = op
            it["bytes"] = op.get("bytes") or 0
            it["size"] = peso_legible(it["bytes"])
            if it["status"] in ("descargado", "duplicado", "cancelado", "error"):
                it["status"] = "listo"
            self._sync_state()
        if self._auto and not self._busy:
            self.start_queue(force=False)   # [FIX A.7b] auto → no force
        return {"ok": True}

    def toggle_auto(self) -> dict[str, Any]:
        should_start = False
        with self._lock:
            self._auto = not self._auto
            _guardar_config({"auto": self._auto})
            # [FIX A.7b] Al apagar Auto, resetear _force_queue para que el loop pare.
            if not self._auto:
                self._force_queue = False
            self._sync_state()
            if self._auto and not self._dl_active:
                self._busy = False
                should_start = True
        if should_start:
            self.start_queue(force=False)   # [FIX A.7b] auto → no force
        return {"auto": self._auto}

    def choose_folder(self) -> dict[str, Any]:
        if self._window is None:
            with self._lock:
                return {"folder": str(self._folder)}
        with self._lock:
            initial_dir = str(self._folder)
        result = self._window.create_file_dialog(
            (webview.FileDialog.FOLDER if hasattr(webview, "FileDialog") else webview.FOLDER_DIALOG),
            directory=initial_dir,
        )
        if result:
            nueva = Path(result[0])
            if nueva.exists() and nueva.is_dir():
                with self._lock:
                    self._folder = nueva
                    _guardar_carpeta_config(self._folder)
                    self._sync_state()
        with self._lock:
            return {"folder": str(self._folder)}

    def remove_items(self, item_ids: list[str]) -> dict[str, Any]:
        target = set(item_ids or [])
        with self._lock:
            for iid in target:
                proc = self._processes.pop(iid, None)
                if proc is not None:
                    try:
                        proc.terminate()
                    except Exception:
                        pass
            self._items = [x for x in self._items if x["id"] not in target]
            self._sync_state()
        return {"ok": True}

    def reorder_items(self, item_ids: list[str]) -> dict[str, Any]:
        """Nuevo orden de la cola (arrastrar filas). El orden de la lista manda,
        así que se olvidan las prioridades anteriores; lo forzado sigue forzado."""
        with self._lock:
            pos = {iid: n for n, iid in enumerate(item_ids or [])}
            self._items.sort(key=lambda x: pos.get(x["id"], len(pos)))
            self._priority_ids = []
            self._sync_state()
        return {"ok": True}

    def open_in_finder(self, item_ids) -> dict[str, Any]:
        """Abre en Finder. Acepta str (1 id) o list (varios ids).
        - 1 archivo: open -R en el archivo (seleccionado).
        - Varios: abre cada carpeta contenedora deduplicada."""
        if isinstance(item_ids, str):
            item_ids = [item_ids]
        if not item_ids:
            return {"ok": False}

        # Recolectar rutas existentes y carpetas unicas
        rutas = []
        carpetas = set()
        for iid in item_ids:
            it = self._find(iid)
            if not it:
                continue
            route = it.get("route")
            if route and Path(route).exists():
                rutas.append(route)
                carpetas.add(str(Path(route).parent))

        if len(rutas) == 1:
            # 1 archivo: seleccionar en Finder
            subprocess.run(["open", "-R", rutas[0]])
        elif len(carpetas) >= 1:
            # Varios archivos: abrir cada carpeta unica
            for c in sorted(carpetas):
                subprocess.run(["open", c])
        else:
            # Sin rutas: abrir carpeta de destino
            subprocess.run(["open", str(self._folder)])
        return {"ok": True}

    def download_selected(self, item_ids: list[str]) -> dict[str, Any]:
        self._prioritize_ids(list(item_ids or []))
        target = set(item_ids or [])
        with self._lock:
            for it in self._items:
                if it["id"] in target and it["status"] in ("duplicado", "cancelado", "error", "descargado", "pausado"):
                    # Si pausado: preservar frac (reanuda). Otros: resetear a 0.
                    nuevo_frac = it.get("frac", 0.0) if it["status"] == "pausado" else 0.0
                    it.update(status="listo", frac=nuevo_frac, eta=None, error="")
                    self._paused_ids.discard(it["id"])
                    self._clip_canceling.discard(it["id"])
            self._forced_ids.update(target)
            self._sync_state()
            if self._dl_active:
                return {"ok": True}
            if not tiene_ytdlp():
                return {"ok": False, "message": _tr("missing_ytdlp", lang=_idioma_efectivo())}
            self._force_queue = False
        threading.Thread(target=self._run_next, daemon=True).start()
        return {"ok": True}

    def pause_items(self, item_ids: list[str]) -> dict[str, Any]:
        """Pausa: termina el proceso activo, detiene el auto-encadenado y preserva .part."""
        target = set(item_ids or [])
        procs_a_terminar = []
        with self._lock:
            for iid in target:
                proc = self._processes.pop(iid, None)
                it = self._find(iid)
                estaba_activo = proc is not None or (it is not None and it.get("status") == "descargando")
                if proc is not None:
                    procs_a_terminar.append(proc)
                if estaba_activo:
                    self._paused_ids.add(iid)
                    self._clip_canceling.add(iid)
                    self._force_queue = False   # [FIX A.8] Pausar lo que descarga detiene "Descargar todo"
            self._forced_ids -= target   # uno en espera que se pausa, la cola se lo salta
            for it in self._items:
                if it["id"] in target and it["status"] in ("consultando", "listo", "descargando"):
                    it.update(status="pausado", eta=None)
            self._sync_state()
        for proc in procs_a_terminar:
            try:
                proc.terminate()
            except Exception:
                pass
        return {"ok": True}

    def cancel_items(self, item_ids: list[str]) -> dict[str, Any]:
        """Cancelar: termina el proceso activo y borra .part + temp dir (empieza de 0)."""
        target = set(item_ids or [])
        procs_a_terminar = []
        with self._lock:
            self._force_queue = False   # [FIX] Cancelar detiene la cola automática
            for iid in target:
                proc = self._processes.pop(iid, None)
                it = self._find(iid)
                estaba_activo = proc is not None or (it is not None and it.get("status") == "descargando")
                if proc is not None:
                    procs_a_terminar.append(proc)
                if estaba_activo:
                    self._clip_canceling.add(iid)
                self._paused_ids.discard(iid)
                temp_dir = (it or {}).get("_temp_dir")
                if temp_dir:
                    shutil.rmtree(temp_dir, ignore_errors=True)
            for it in self._items:
                if it["id"] in target and it["status"] in ("listo", "descargando", "pausado"):
                    it.update(status="cancelado", eta=None, error="")
            self._sync_state()
        for proc in procs_a_terminar:
            try:
                proc.terminate()
            except Exception:
                pass
        return {"ok": True}

    def retry_items(self, item_ids: list[str]) -> dict[str, Any]:
        target = set(item_ids or [])
        to_query: list[tuple[str, str, str]] = []
        with self._lock:
            for it in self._items:
                if it["id"] in target and it["status"] != "descargando":
                    self._forced_ids.add(it["id"])   # reintentar también descarga, aunque Auto esté apagado
                    it["status"] = "consultando"
                    it["error"] = ""
                    self._paused_ids.discard(it["id"])
                    self._clip_canceling.discard(it["id"])
                    to_query.append((it["id"], it["url"], it["norm"]))
            self._sync_state()
        for iid, url, norm in to_query:
            threading.Thread(target=self._query_worker, args=(iid, url, norm), daemon=True).start()
        return {"ok": True}

    def copy_urls(self, item_ids: list[str]) -> dict[str, Any]:
        target = set(item_ids or [])
        urls = [it["url"] for it in self._items if it["id"] in target]
        if not urls:
            return {"ok": False}
        payload = "\n".join(urls)
        try:
            subprocess.run(["pbcopy"], input=payload, text=True, timeout=2, check=False)
            return {"ok": True}
        except Exception:
            return {"ok": False}

    def _confirm_delete(self, count: int) -> bool:
        """Estética B2. Retorna True si el usuario elige Eliminar."""
        lang = _idioma_efectivo()
        elegido = _alerta_nativa(
            titulo=_tr("delete_title", lang=lang),
            mensaje=_tr("delete_msg", lang=lang, count=count),
            botones=[_tr("btn_cancel", lang=lang), _tr("btn_delete", lang=lang)],
            icono=True,
            default_idx=0,     # Cancelar (más seguro)
            cancel_idx=0,
        )
        return elegido == _tr("btn_delete", lang=lang)

    def delete_files(self, item_ids: list[str]) -> dict[str, Any]:
        target = set(item_ids or [])
        with self._lock:
            candidates = [
                (it["id"], Path(it["route"]))
                for it in self._items
                if it["id"] in target and it.get("route") and Path(it["route"]).exists()
            ]
        if not candidates:
            return {"ok": False, "message": _tr("no_files_on_disk", lang=_idioma_efectivo())}
        if not self._confirm_delete(len(candidates)):
            return {"ok": False}

        trashed_ids: list[str] = []
        errors: list[str] = []
        for item_id, path in candidates:
            try:
                _mover_a_papelera(path)
                trashed_ids.append(item_id)
            except Exception as exc:
                errors.append(f"{path.name}: {exc}")

        if trashed_ids:
            self.remove_items(trashed_ids)

        if errors:
            msg = "No se pudieron borrar algunos archivos: " + "; ".join(errors)
            return {"ok": bool(trashed_ids), "partial": bool(trashed_ids), "message": msg}
        return {"ok": True}

    def _prioritize_ids(self, item_ids: list[str] | None) -> None:
        if not item_ids:
            return
        seen = set(item_ids)
        self._priority_ids = [x for x in item_ids if x] + [
            x for x in self._priority_ids if x not in seen
        ]

    def start_items(self, item_ids: list[str]) -> dict[str, Any]:
        """Reencola y prioriza solo los item_ids seleccionados antes de lanzar la cola."""
        target_order = [x for x in (item_ids or []) if x]
        if not target_order:
            return self.start_queue(force=True)
        target = set(target_order)
        with self._lock:
            if not tiene_ytdlp():
                return {
                    "ok": False,
                    "message": _tr("missing_ytdlp", lang=_idioma_efectivo()),
                }
            requeued = False
            for it in self._items:
                if it["id"] in target and it.get("status") in ("pausado", "cancelado", "error"):
                    st = it.get("status")
                    nuevo_frac = it.get("frac", 0.0) if st == "pausado" else 0.0
                    it.update(status="listo", frac=nuevo_frac, eta=None, error="")
                    self._paused_ids.discard(it["id"])
                    self._clip_canceling.discard(it["id"])
                    requeued = True
            self._prioritize_ids(target_order)
            if requeued:
                self._sync_state()
            self._force_queue = True
            already_running = self._dl_active
        if not already_running:
            threading.Thread(target=self._run_next, daemon=True).start()
        return {"ok": True}

    def start_queue(self, force: bool = True) -> dict[str, Any]:
        """Lanza _run_next. force=True (default) = viene de "Descargar todo" o
        "Descargar" item → siempre descarga. force=False (add_url con Auto ON/OFF)
        → respeta el flag _auto."""
        with self._lock:
            if self._dl_active:
                return {"ok": True}
            if not tiene_ytdlp():
                return {"ok": False, "message": _tr("missing_ytdlp", lang=_idioma_efectivo())}
            if force:
                requeued = False
                for it in self._items:
                    st = it.get("status")
                    if st in ("pausado", "cancelado"):
                        nuevo_frac = it.get("frac", 0.0) if st == "pausado" else 0.0
                        it.update(status="listo", frac=nuevo_frac, eta=None, error="")
                        self._paused_ids.discard(it["id"])
                        self._clip_canceling.discard(it["id"])
                        requeued = True
                if requeued:
                    self._sync_state()
            self._force_queue = force
        threading.Thread(target=self._run_next, daemon=True).start()
        return {"ok": True}

    def _run_next(self) -> None:
        with self._lock:
            if self._dl_active:
                return
            self._dl_active = True
            self._busy = True
            self._sync_state()
        try:
            self._run_next_loop()
        finally:
            with self._lock:
                self._dl_active = False
                self._busy = False
                self._force_queue = False   # [FIX A.7] reset al terminar la cola
                self._forced_ids &= {x["id"] for x in self._items if x["status"] == "consultando"}
                self._sync_state()

    def _run_next_loop(self) -> None:
        while True:
            with self._lock:
                nxt = None
                if getattr(self, "_priority_ids", None):
                    by_id = {x["id"]: x for x in self._items}
                    remaining_prio = []
                    for pid in self._priority_ids:
                        cand = by_id.get(pid)
                        if cand and cand.get("status") == "listo" and nxt is None:
                            nxt = cand
                        elif cand and cand.get("status") in ("consultando", "listo", "pausado", "descargando", "procesando"):
                            remaining_prio.append(pid)
                    self._priority_ids = remaining_prio
                solo_forzados = (not self._auto) and (not self._force_queue)
                if nxt is not None and solo_forzados and nxt["id"] not in self._forced_ids:
                    nxt = None
                if nxt is None and not solo_forzados:
                    nxt = next((x for x in self._items if x["status"] == "listo"), None)
                if nxt is None and solo_forzados:
                    nxt = next((x for x in self._items if x["status"] == "listo" and x["id"] in self._forced_ids), None)
                if not nxt:
                    return   # flags los limpia el finally de _run_next
                item_id = nxt["id"]
                self._forced_ids.discard(item_id)
                nxt.update(status="descargando", frac=0.0, eta=None, error="")
                url = nxt["url"]
                op = dict(nxt.get("active_option") or {})
                total_bytes = nxt.get("bytes") or 0
                clip_start = nxt.get("clip_start")
                clip_end = nxt.get("clip_end")
                folder = self._folder
                # Guardar temp dir para que cancel_items pueda borrarlo
                _fmt_spec = op.get("fmt_spec", FORMATO_DEFECTO)
                nxt["_temp_dir"] = str(
                    ruta_temporal_descarga(folder, url, _fmt_spec, clip_start, clip_end)
                )
                self._sync_state()

            def on_progress(frac: float, eta: Optional[float], _id: str = item_id) -> None:
                with self._lock:
                    it = self._find(_id)
                    if it:
                        it["frac"] = frac
                        it["eta"] = eta
                        self._sync_state(persist=False)

            def on_proc(proc: Any, _id: str = item_id) -> None:
                with self._lock:
                    if self._find(_id):
                        self._processes[_id] = proc
                    else:
                        proc.terminate()

            try:
                ok, route, err, cancelled = ejecutar_descarga(
                    url=url, carpeta=folder, opcion=op, total_bytes=total_bytes,
                    al_progreso=on_progress, al_proceso=on_proc,
                    clip_start=clip_start, clip_end=clip_end,
                )
            except Exception:
                ok, route, err, cancelled = False, None, "Falló la descarga", False

            requeue_clip = False
            retry_auto = False
            retry_wait = 0.0
            errores_reintentables = {
                "Acceso bloqueado (403)",
                "Sin conexión",
                "Sin respuesta",
                "Enlace con problemas",
            }
            with self._lock:
                self._processes.pop(item_id, None)
                clip_cancel = item_id in self._clip_canceling
                self._clip_canceling.discard(item_id)
                requeue_clip = item_id in self._clip_requeue
                self._clip_requeue.discard(item_id)
                it = self._find(item_id)
                if it:
                    etiqueta_err = (err or "Falló la descarga")[:60]
                    intentos_prev = int(it.get("_auto_retries") or 0)
                    if requeue_clip and self._auto:
                        it["_auto_retries"] = 0
                        it.update(status="listo", frac=0.0, eta=None, error="", route=None)
                    elif ok:
                        it["_auto_retries"] = 0
                        it.update(status="descargado", route=route, frac=1.0, eta=None)
                        try:
                            from deps_manager import limpiar_sintomas_fallo
                            limpiar_sintomas_fallo()
                        except Exception:
                            pass
                    elif cancelled or clip_cancel:
                        it["_auto_retries"] = 0
                        if it.get("status") != "listo":
                            if item_id in self._paused_ids:
                                self._paused_ids.discard(item_id)
                                # Pausado: preservar frac (para mostrar % al reanudar)
                                it.update(status="pausado", eta=None)
                            else:
                                it.update(status="cancelado", frac=0.0, eta=None)
                    elif etiqueta_err in errores_reintentables and intentos_prev < 2:
                        it["_auto_retries"] = intentos_prev + 1
                        retry_auto = True
                        retry_wait = 2.0 * (intentos_prev + 1)
                        it.update(status="listo", frac=0.0, eta=None, error=f"Reintentando ({intentos_prev + 1}/2)…")
                    else:
                        it["_auto_retries"] = 0
                        it.update(status="error", error=etiqueta_err)
                        try:
                            from deps_manager import registrar_sintoma_fallo
                            registrar_sintoma_fallo(etiqueta_err, url)
                        except Exception:
                            pass
                self._sync_state()
            if retry_auto:
                import time
                time.sleep(retry_wait)
                continue
            if requeue_clip and self._auto:
                continue

def _conectar_menu_about_macos() -> None:
    try:
        from AppKit import NSApp
        import objc

        app = NSApp()
        if app is None:
            return
        main_menu = app.mainMenu()
        if not main_menu or main_menu.numberOfItems() == 0:
            return

        target = globals().get("_ABOUT_MENU_TARGET")
        if target is None:
            class _AboutMenuTarget(objc.lookUpClass("NSObject")):
                @objc.IBAction
                def showAbout_(self, sender) -> None:
                    _abrir_ventana_about_macos()

            target = _AboutMenuTarget.alloc().init()
            globals()["_ABOUT_MENU_TARGET"] = target

        def _buscar_y_conectar(menu) -> bool:
            if menu is None:
                return False
            for i in range(menu.numberOfItems()):
                item = menu.itemAtIndex_(i)
                action_name = str(item.action() or "").lower()
                title = (item.title() or "").strip().lower()
                if (
                    "orderfrontstandardaboutpanel" in action_name
                    or title in (
                        "about",
                        "about yt-downloader",
                        "about yt-media-downloader",
                        "acerca de",
                        "acerca de yt-downloader",
                        "acerca de yt-media-downloader",
                    )
                ):
                    item.setTitle_("About YT-MEDIA-DOWNLOADER")
                    item.setTarget_(target)
                    item.setAction_("showAbout:")
                    return True
                if item.hasSubmenu() and _buscar_y_conectar(item.submenu()):
                    return True
            return False

        if _buscar_y_conectar(main_menu):
            return

        app_menu = main_menu.itemAtIndex_(0).submenu()
        if app_menu and app_menu.numberOfItems() > 0:
            about_item = app_menu.itemAtIndex_(0)
            about_item.setTitle_("About YT-MEDIA-DOWNLOADER")
            about_item.setTarget_(target)
            about_item.setAction_("showAbout:")
    except Exception:
        pass


def _instalar_reopen_dock_macos(window) -> None:
    try:
        import objc
        from AppKit import NSApp
        from Foundation import NSNotificationCenter

        if globals().get("_YTD_DOCK_REOPEN_INSTALLED"):
            return

        def _mostrar_ventana_principal():
            try:
                ns_app = NSApp()
                if window is not None:
                    for fn_name in ("show", "restore"):
                        if hasattr(window, fn_name):
                            try:
                                getattr(window, fn_name)()
                            except Exception:
                                pass
                for w in (ns_app.windows() or []):
                    try:
                        if w.isMiniaturized():
                            w.deminiaturize_(None)
                        w.makeKeyAndOrderFront_(None)
                    except Exception:
                        pass
                ns_app.activateIgnoringOtherApps_(True)
            except Exception:
                pass

        ns_app = NSApp()
        orig_delegate = ns_app.delegate()

        if orig_delegate is None:
            class _YTDAppDelegate(objc.lookUpClass("NSObject")):
                def applicationShouldHandleReopen_hasVisibleWindows_(self, sender, flag):
                    _mostrar_ventana_principal()
                    return True
            delegate = _YTDAppDelegate.alloc().init()
            globals()["_YTD_APP_DELEGATE"] = delegate
            ns_app.setDelegate_(delegate)
        else:
            cls = type(orig_delegate)
            orig_imp = getattr(orig_delegate, "applicationShouldHandleReopen_hasVisibleWindows_", None)
            def applicationShouldHandleReopen_hasVisibleWindows_(self, sender, flag):
                _mostrar_ventana_principal()
                if callable(orig_imp):
                    try:
                        return orig_imp(sender, flag)
                    except Exception:
                        pass
                return True
            try:
                objc.classAddMethod(
                    cls,
                    b"applicationShouldHandleReopen:hasVisibleWindows:",
                    applicationShouldHandleReopen_hasVisibleWindows_,
                )
            except Exception:
                pass

        class _DockObserver(objc.lookUpClass("NSObject")):
            def onDidBecomeActive_(self, notif):
                try:
                    app = NSApp()
                    vis = [w for w in (app.windows() or []) if w.isVisible()]
                    if not vis:
                        _mostrar_ventana_principal()
                except Exception:
                    pass

        obs = _DockObserver.alloc().init()
        globals()["_YTD_DOCK_OBSERVER"] = obs
        NSNotificationCenter.defaultCenter().addObserver_selector_name_object_(
            obs,
            b"onDidBecomeActive:",
            "NSApplicationDidBecomeActiveNotification",
            None,
        )
        globals()["_YTD_DOCK_REOPEN_INSTALLED"] = True
    except Exception:
        pass

def _configurar_menu_bar_macos(api, window) -> None:
    try:
        import json
        import subprocess
        import threading
        from pathlib import Path
        import objc
        from AppKit import NSAlert, NSApp, NSMenu, NSMenuItem, NSWorkspace
        from Foundation import NSURL

        ns_app = NSApp()
        if ns_app is None:
            return
        main_menu = ns_app.mainMenu()
        if main_menu is None:
            return

        if globals().get("_YTD_MENU_BAR_INSTALLED"):
            return

        REPO_BASE = "https://github.com/dnzpm/yt-media-downloader-app"
        README_URL = f"{REPO_BASE}/blob/main/README.md" + ("#espa%C3%B1ol" if _idioma_efectivo() == "es" else "")
        ISSUES_URL = f"{REPO_BASE}/issues"

        def _lang_actual() -> str:
            return _idioma_efectivo()

        def _guardar_lang(lang: str) -> None:
            cfg_path = Path.home() / "Library" / "Application Support" / "YT-MEDIA-DOWNLOADER" / "config.json"
            cfg_path.parent.mkdir(parents=True, exist_ok=True)
            data: dict = {}
            try:
                if cfg_path.exists():
                    data = json.loads(cfg_path.read_text(encoding="utf-8"))
            except Exception:
                data = {}
            data["lang"] = lang
            cfg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

        def _abrir_url_externa(url: str) -> None:
            ns_url = NSURL.URLWithString_(url)
            if ns_url is not None:
                NSWorkspace.sharedWorkspace().openURL_(ns_url)
            else:
                subprocess.run(["open", url], check=False)

        def _reiniciar_app() -> None:
            import os, sys, subprocess
            try:
                if getattr(sys, "frozen", False):
                    exe = Path(sys.executable).resolve()
                    # Si está dentro de Contents/MacOS/..., relanzar el .app
                    parts = exe.parts
                    if "Contents" in parts:
                        idx = parts.index("Contents")
                        app_bundle = Path(*parts[:idx])
                        if app_bundle.suffix == ".app":
                            # Espera a que esta copia se cierre y recién ahí abre la app:
                            # si se abren a la vez, aparece un segundo ícono en el Dock.
                            subprocess.Popen(
                                ["/bin/sh", "-c",
                                 'while kill -0 "$1" 2>/dev/null; do sleep 0.1; done; sleep 0.3; open "$2"',
                                 "sh", str(os.getpid()), str(app_bundle)],
                                start_new_session=True,
                            )
                            os._exit(0)
                subprocess.Popen([sys.executable, *sys.argv])
                os._exit(0)
            except Exception:
                pass

        def _alerta_reinicio(lang: str) -> None:
            alert = NSAlert.alloc().init()
            _textos_centrados(alert, _tr("restart_title", lang=lang), _tr("restart_msg", lang=lang))
            alert.addButtonWithTitle_(_tr("btn_restart", lang=lang))
            alert.addButtonWithTitle_(_tr("btn_cancel", lang=lang))
            alert.layout()
            _centrar_alerta(alert)
            resp = alert.runModal()
            if resp == 1000:  # NSAlertFirstButtonReturn
                _reiniciar_app()

        lang = _lang_actual()
        def _lbl(clave: str) -> str:
            return _tr(clave, lang=lang)

        class _MenuController(objc.lookUpClass("NSObject")):
            @objc.IBAction
            def focusInput_(self, sender) -> None:
                js = "setTimeout(() => { const el = document.getElementById('urlInput'); if (el) { el.focus(); if (el.select) el.select(); } }, 10);"
                def _run_js():
                    try:
                        if window is not None and hasattr(window, "evaluate_js"):
                            window.evaluate_js(js)
                    except Exception:
                        pass
                threading.Thread(target=_run_js, daemon=True).start()

            @objc.IBAction
            def pasteAndAdd_(self, sender) -> None:
                def _run_paste():
                    text = ""
                    try:
                        from AppKit import NSPasteboard, NSPasteboardTypeString
                        pb = NSPasteboard.generalPasteboard()
                        val = pb.stringForType_(NSPasteboardTypeString)
                        if val:
                            text = str(val).strip()
                    except Exception:
                        text = ""
                    if window is not None and hasattr(window, "evaluate_js"):
                        import json
                        safe_text = json.dumps(text)
                        js = (
                            "setTimeout(async () => {"
                            "  const el = document.getElementById('urlInput');"
                            "  const prev = el ? el.value : '';"
                            f"  const val = {safe_text};"
                            "  if (!val) { if (typeof handleAdd === 'function') handleAdd(); return; }"
                            "  if (typeof callApi === 'function') {"
                            "    const res = await callApi('add_url', val);"
                            "    if (res && res.ok && !res.cancelled) {"
                            "      if (el) { el.value = ''; el.dispatchEvent(new Event('input', {bubbles:true})); }"
                            "    } else {"
                            "      if (el) { el.value = prev; el.dispatchEvent(new Event('input', {bubbles:true})); }"
                            "      if (res && res.message) alert(res.message);"
                            "    }"
                            "    return;"
                            "  }"
                            "  if (el) { el.value = val; el.dispatchEvent(new Event('input', {bubbles:true})); }"
                            "  if (typeof handleAdd === 'function') handleAdd();"
                            "}, 10);"
                        )
                        try:
                            window.evaluate_js(js)
                            return
                        except Exception:
                            pass
                    if hasattr(api, "add_url"):
                        api.add_url(text)
                threading.Thread(target=_run_paste, daemon=True).start()

            @objc.IBAction
            def chooseFolder_(self, sender) -> None:
                if hasattr(api, "choose_folder"):
                    threading.Thread(target=api.choose_folder, daemon=True).start()

            @objc.IBAction
            def downloadAll_(self, sender) -> None:
                if hasattr(api, "start_queue"):
                    threading.Thread(target=api.start_queue, daemon=True).start()

            @objc.IBAction
            def closeWindow_(self, sender) -> None:
                try:
                    from AppKit import NSApp
                    ns_app = NSApp()
                    if window is not None and hasattr(window, "hide"):
                        window.hide()
                    for w in (ns_app.windows() or []):
                        try:
                            if w.isVisible():
                                w.orderOut_(None)
                        except Exception:
                            pass
                except Exception:
                    pass

            @objc.IBAction
            def setLang_(self, sender) -> None:
                codigo = str(sender.representedObject())
                _guardar_lang(codigo)
                _alerta_reinicio(codigo)

            @objc.IBAction
            def setTema_(self, sender) -> None:
                tema = TEMAS[sender.tag()]
                _guardar_config({"theme": tema})
                _aplicar_apariencia_macos(tema)
                for it in globals().get("_YTD_TEMA_ITEMS", []):
                    it.setState_(1 if it.tag() == sender.tag() else 0)
                threading.Thread(
                    target=api._eval,
                    args=(f"window.__aplicarTema && window.__aplicarTema({json.dumps(tema)});",),
                    daemon=True,
                ).start()

            @objc.IBAction
            def openReadme_(self, sender) -> None:
                _abrir_url_externa(README_URL)

            @objc.IBAction
            def openIssues_(self, sender) -> None:
                _abrir_url_externa(ISSUES_URL)

            @objc.IBAction
            def openRepo_(self, sender) -> None:
                _abrir_url_externa(REPO_BASE)

            @objc.IBAction
            def openLegal_(self, sender) -> None:
                if hasattr(api, "open_legal"):
                    threading.Thread(target=api.open_legal, daemon=True).start()

            @objc.IBAction
            def openAbout_(self, sender) -> None:
                _abrir_ventana_about_macos()

        ctrl = _MenuController.alloc().init()
        globals()["_YTD_MENU_CONTROLLER"] = ctrl

        def _add_item(menu, title: str, action: str | None, key: str = "", mask: int | None = None, target=ctrl):
            item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title, action, key)
            if mask is not None:
                item.setKeyEquivalentModifierMask_(mask)
            if action is not None and target is not None:
                item.setTarget_(target)
            menu.addItem_(item)
            return item

        while main_menu.numberOfItems() > 1:
            main_menu.removeItemAtIndex_(main_menu.numberOfItems() - 1)

        archivo_root = NSMenuItem.alloc().init()
        archivo_menu = NSMenu.alloc().initWithTitle_(_lbl("menu_file"))
        archivo_root.setSubmenu_(archivo_menu)
        main_menu.addItem_(archivo_root)

        _add_item(archivo_menu, _lbl("menu_paste_link"), "pasteAndAdd:", "V")
        _add_item(archivo_menu, _lbl("menu_choose_folder"), "chooseFolder:", "D")
        archivo_menu.addItem_(NSMenuItem.separatorItem())
        _add_item(archivo_menu, _lbl("menu_download_all"), "downloadAll:", "d")
        archivo_menu.addItem_(NSMenuItem.separatorItem())
        _add_item(archivo_menu, _lbl("menu_close_window"), "closeWindow:", "w")

        edicion_root = NSMenuItem.alloc().init()
        edicion_menu = NSMenu.alloc().initWithTitle_(_lbl("menu_edit"))
        edicion_root.setSubmenu_(edicion_menu)
        main_menu.addItem_(edicion_root)

        _add_item(edicion_menu, _lbl("menu_undo"), "undo:", "z", target=None)
        _add_item(edicion_menu, _lbl("menu_redo"), "redo:", "Z", target=None)
        edicion_menu.addItem_(NSMenuItem.separatorItem())
        _add_item(edicion_menu, _lbl("menu_cut"), "cut:", "x", target=None)
        _add_item(edicion_menu, _lbl("menu_copy"), "copy:", "c", target=None)
        _add_item(edicion_menu, _lbl("menu_paste"), "paste:", "v", target=None)
        edicion_menu.addItem_(NSMenuItem.separatorItem())
        _add_item(edicion_menu, _lbl("menu_select_all"), "selectAll:", "a", target=None)
        edicion_menu.addItem_(NSMenuItem.separatorItem())

        lang_root = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            _lbl("menu_language"), None, ""
        )
        lang_menu = NSMenu.alloc().initWithTitle_(_lbl("menu_language"))
        lang_root.setSubmenu_(lang_menu)
        for codigo, nombre in idiomas_disponibles().items():
            item = _add_item(lang_menu, nombre, "setLang:", "")
            item.setRepresentedObject_(codigo)
            item.setState_(1 if codigo == lang else 0)
        edicion_menu.addItem_(lang_root)

        ver_root = NSMenuItem.alloc().init()
        ver_menu = NSMenu.alloc().initWithTitle_(_lbl("menu_view"))
        ver_root.setSubmenu_(ver_menu)
        main_menu.addItem_(ver_root)

        tema_root = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            _lbl("menu_appearance"), None, ""
        )
        tema_menu = NSMenu.alloc().initWithTitle_(_lbl("menu_appearance"))
        tema_root.setSubmenu_(tema_menu)
        tema_items = []
        for i, titulo in enumerate((_lbl("menu_theme_auto"), _lbl("menu_theme_light"), _lbl("menu_theme_dark"))):
            it = _add_item(tema_menu, titulo, "setTema:", "")
            it.setTag_(i)
            it.setState_(1 if TEMAS[i] == _cargar_tema_config() else 0)
            tema_items.append(it)
        globals()["_YTD_TEMA_ITEMS"] = tema_items
        ver_menu.addItem_(tema_root)

        ayuda_root = NSMenuItem.alloc().init()
        ayuda_menu = NSMenu.alloc().initWithTitle_(_lbl("menu_help"))
        ayuda_root.setSubmenu_(ayuda_menu)
        main_menu.addItem_(ayuda_root)

        _add_item(ayuda_menu, _lbl("menu_readme"), "openReadme:", "")
        _add_item(ayuda_menu, _lbl("menu_report"), "openIssues:", "")
        _add_item(ayuda_menu, _lbl("menu_repo"), "openRepo:", "")
        ayuda_menu.addItem_(NSMenuItem.separatorItem())
        _add_item(ayuda_menu, _lbl("menu_legal"), "openLegal:", "")
        _add_item(
            ayuda_menu,
            _lbl("menu_about"),
            "openAbout:",
            "",
        )

        globals()["_YTD_MENU_BAR_INSTALLED"] = True
    except Exception:
        pass


def _abrir_ventana_about_macos() -> None:
    try:
        from AppKit import (
            NSApp,
            NSBackingStoreBuffered,
            NSBezelStyleRounded,
            NSButton,
            NSColor,
            NSFont,
            NSMakeRect,
            NSPanel,
            NSScrollView,
            NSTextAlignmentLeft,
            NSTextField,
            NSTextView,
            NSViewMinYMargin,
            NSWindowStyleMaskClosable,
            NSWindowStyleMaskTitled,
            NSWorkspace,
        )
        from Foundation import NSURL
        import objc

        LINKS_CREDITOS = [
            ("yt-dlp", "https://github.com/yt-dlp/yt-dlp"),
            ("FFmpeg", "https://ffmpeg.org/"),
            ("pywebview", "https://github.com/r0x0r/pywebview"),
            ("Python", "https://www.python.org/"),
            ("PyInstaller", "https://github.com/pyinstaller/pyinstaller"),
        ]

        def _abrir_url(url: str) -> None:
            ns_url = NSURL.URLWithString_(url)
            if ns_url is not None:
                NSWorkspace.sharedWorkspace().openURL_(ns_url)
            else:
                subprocess.run(["open", url], check=False)

        def _make_label(text: str, rect, size: float, bold: bool = False, color=None):
            lbl = NSTextField.alloc().initWithFrame_(rect)
            lbl.setStringValue_(text)
            lbl.setBezeled_(False)
            lbl.setDrawsBackground_(False)
            lbl.setEditable_(False)
            lbl.setSelectable_(False)
            lbl.setAlignment_(1)  # NSTextAlignmentCenter
            lbl.setFont_(NSFont.boldSystemFontOfSize_(size) if bold else NSFont.systemFontOfSize_(size))
            if color is not None:
                lbl.setTextColor_(color)
            return lbl

        def _presentar_panel() -> None:
            existing = globals().get("_ABOUT_PANEL_REF")
            if existing is not None:
                existing.makeKeyAndOrderFront_(None)
                NSApp().activateIgnoringOtherApps_(True)
                return

            w = 430
            h_compact = 208
            h_expanded = 450

            panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
                NSMakeRect(0, 0, w, h_compact),
                NSWindowStyleMaskTitled | NSWindowStyleMaskClosable,
                NSBackingStoreBuffered,
                False,
            )
            _lang_about = _idioma_efectivo()
            panel.setTitle_(_tr("about_panel_title", lang=_lang_about))
            panel.setReleasedWhenClosed_(False)
            panel.center()

            content = panel.contentView()

            title_lbl = _make_label(
                f"YT-MEDIA-DOWNLOADER  v{APP_VERSION}",
                NSMakeRect(24, h_compact - 78, w - 48, 28),
                16,
                bold=True,
            )
            made_lbl = _make_label(
                _tr("about_made_with", lang=_lang_about),
                NSMakeRect(24, h_compact - 106, w - 48, 22),
                12,
                color=NSColor.secondaryLabelColor(),
            )

            more_w = 88
            more_x = (w - more_w) / 2
            btn_y = h_compact - 142

            more_btn = NSButton.alloc().initWithFrame_(NSMakeRect(more_x, btn_y, more_w, 24))
            more_btn.setTitle_(_tr("btn_more", lang=_lang_about))
            more_btn.setBezelStyle_(NSBezelStyleRounded)
            more_btn.setFont_(NSFont.systemFontOfSize_(11))
            if hasattr(more_btn, "cell") and more_btn.cell():
                more_btn.cell().setControlSize_(1)
            more_btn.setWantsLayer_(True)
            if more_btn.layer():
                more_btn.layer().setCornerRadius_(12.0)
                more_btn.layer().setMasksToBounds_(True)

            # Arriba pegados al borde superior: al crecer la ventana no se desplazan
            for _v in (title_lbl, made_lbl, more_btn):
                _v.setAutoresizingMask_(NSViewMinYMargin)

            close_btn = NSButton.alloc().initWithFrame_(NSMakeRect((w - 88) / 2, 16, 88, 24))
            close_btn.setTitle_(_tr("btn_accept", lang=_lang_about))
            if hasattr(close_btn, "cell") and close_btn.cell():
                close_btn.cell().setControlSize_(1)
            close_btn.setWantsLayer_(True)
            if close_btn.layer():
                close_btn.layer().setCornerRadius_(12.0)
                close_btn.layer().setMasksToBounds_(True)
            close_btn.setBezelStyle_(NSBezelStyleRounded)
            close_btn.setKeyEquivalent_("\r")

            scroll = NSScrollView.alloc().initWithFrame_(NSMakeRect(24, 96, w - 48, 178))
            scroll.setHasVerticalScroller_(True)
            scroll.setBorderType_(1)
            scroll.setHidden_(True)

            text_view = NSTextView.alloc().initWithFrame_(NSMakeRect(0, 0, w - 68, 178))
            text_view.setEditable_(False)
            text_view.setSelectable_(True)
            text_view.setFont_(NSFont.systemFontOfSize_(11))
            text_view.setAlignment_(NSTextAlignmentLeft)
            text_view.setString_(LEGAL_TEXT)
            scroll.setDocumentView_(text_view)

            link_buttons = []
            lx = 24
            ly = 66
            for label, url in LINKS_CREDITOS:
                bw = max(58, len(label) * 7 + 16)
                btn = NSButton.alloc().initWithFrame_(NSMakeRect(lx, ly, bw, 20))
                btn.setTitle_(label)
                btn.setBezelStyle_(NSBezelStyleRounded)
                btn.setFont_(NSFont.systemFontOfSize_(10))
                btn.setToolTip_(url)
                btn.setHidden_(True)
                link_buttons.append((btn, url))
                content.addSubview_(btn)
                lx += bw + 6

            author_lbl = NSButton.alloc().initWithFrame_(NSMakeRect(24, 46, w - 48, 18))
            author_lbl.setTitle_("DNZ — https://github.com/dnzpm")
            author_lbl.setBordered_(False)
            author_lbl.setFont_(NSFont.systemFontOfSize_(10))
            author_lbl.setContentTintColor_(NSColor.secondaryLabelColor())
            author_lbl.setHidden_(True)

            class _AboutController(objc.lookUpClass("NSObject")):
                @objc.IBAction
                def openAuthor_(self, sender) -> None:
                    _abrir_url("https://github.com/dnzpm")

                @objc.IBAction
                def toggleMore_(self, sender) -> None:
                    next_expanded = scroll.isHidden()
                    target_h = h_expanded if next_expanded else h_compact

                    # target_h es el alto del CONTENIDO; la ventana suma además la barra de título.
                    # El borde superior no se mueve: solo crece o se encoge hacia abajo.
                    frame = panel.frame()
                    alto_ventana = panel.frameRectForContentRect_(NSMakeRect(0, 0, w, target_h)).size.height
                    frame.origin.y += frame.size.height - alto_ventana
                    frame.size.height = alto_ventana

                    def _mostrar_detalle(visible: bool) -> None:
                        scroll.setHidden_(not visible)
                        for b, _ in link_buttons:
                            b.setHidden_(not visible)
                        author_lbl.setHidden_(not visible)

                    more_btn.setTitle_(_tr("btn_less", lang=_lang_about) if next_expanded else _tr("btn_more", lang=_lang_about))

                    # Al abrir: primero crece la ventana y después aparece el detalle.
                    # Al cerrar: primero se esconde el detalle y después se encoge.
                    if not next_expanded:
                        _mostrar_detalle(False)
                    panel.setFrame_display_animate_(frame, True, True)
                    if next_expanded:
                        _mostrar_detalle(True)

                @objc.IBAction
                def closePanel_(self, sender) -> None:
                    panel.orderOut_(sender)

                @objc.IBAction
                def openLink_(self, sender) -> None:
                    tag = sender.tag()
                    if 0 <= tag < len(LINKS_CREDITOS):
                        _abrir_url(LINKS_CREDITOS[tag][1])

            ctrl = _AboutController.alloc().init()
            globals()["_ABOUT_PANEL_CTRL"] = ctrl
            globals()["_ABOUT_PANEL_REF"] = panel

            more_btn.setTarget_(ctrl)
            more_btn.setAction_("toggleMore:")

            close_btn.setTarget_(ctrl)
            close_btn.setAction_("closePanel:")

            author_lbl.setTarget_(ctrl)
            author_lbl.setAction_("openAuthor:")

            for idx, (btn, _) in enumerate(link_buttons):
                btn.setTag_(idx)
                btn.setTarget_(ctrl)
                btn.setAction_("openLink:")

            content.addSubview_(title_lbl)
            content.addSubview_(made_lbl)
            content.addSubview_(more_btn)
            content.addSubview_(scroll)
            content.addSubview_(author_lbl)
            content.addSubview_(close_btn)

            panel.makeKeyAndOrderFront_(None)
            NSApp().activateIgnoringOtherApps_(True)

        _presentar_panel()
    except Exception:
        pass


def main() -> None:
    api = BridgeAPI()
    tema = _cargar_tema_config()
    window = webview.create_window(
        title="YT-MEDIA-DOWNLOADER",
        url=UI_FILE.as_uri(),
        js_api=api,
        width=1060, height=540,
        min_size=(760, 420),
        resizable=True,
        background_color="#15181E" if (tema == "dark" or (tema == "auto" and _mac_en_oscuro())) else "#EEF1F8",
    )
    api._window = window

    def _inyectar_idioma_ui() -> None:
        try:
            lang = _idioma_efectivo()
            js = (
                f'window.__YTD_LANG__ = "{lang}"; '
                f'window.dispatchEvent(new CustomEvent("ytd:lang", {{ detail: {{ lang: "{lang}" }} }}));'
            )
            if window is not None and hasattr(window, "evaluate_js"):
                window.evaluate_js(js)
        except Exception:
            pass

    def _on_start() -> None:
        try:
            ev = getattr(window, "events", None)
            loaded = getattr(ev, "loaded", None)
            if loaded is not None and hasattr(loaded, "__iadd__"):
                loaded += _inyectar_idioma_ui
        except Exception:
            pass
        try:
            from PyObjCTools import AppHelper
            AppHelper.callAfter(lambda: _aplicar_apariencia_macos(_cargar_tema_config()))
            AppHelper.callAfter(_conectar_menu_about_macos)   # el menú se toca desde el hilo principal
            AppHelper.callAfter(lambda: _instalar_reopen_dock_macos(window))
            AppHelper.callAfter(lambda: _configurar_menu_bar_macos(api, window))
        except Exception:
            _conectar_menu_about_macos()
            _configurar_menu_bar_macos(api, window)

        def _kick_deps_and_queue() -> None:
            import time
            time.sleep(0.4)   # deja que el frontend cargue
            _inyectar_idioma_ui()
            with api._lock:
                has_ready = any(x.get("status") == "listo" for x in api._items)
                auto_on = bool(api._auto)
            if auto_on and has_ready:
                api.start_queue()
            # check_deps_async en thread (no bloquea main thread durante
            # los diálogos modales de NSAlert ni durante la descarga de deps).
            try:
                api.check_deps_async(check_updates=True)
            except Exception as exc:
                print(f"[deps] {exc}", file=sys.stderr)

        threading.Thread(target=_kick_deps_and_queue, daemon=True).start()

    webview.start(_on_start, debug=False)


if __name__ == "__main__":
    main()
