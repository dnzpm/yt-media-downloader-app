#!/usr/bin/env python3
"""
Ventana nativa macOS (pywebview) conectada al motor core.py.
Título provisorio: YT-DOWNLOADER
"""

from __future__ import annotations

import json
import subprocess
import threading
import uuid
from pathlib import Path
from typing import Any, Optional

import webview

from core import (
    FORMATO_DEFECTO,
    consultar_info_completa,
    ejecutar_descarga,
    extraer_url,
    normalizar_url,
    peso_legible,
    tiene_ytdlp,
)

BASE_DIR = Path(__file__).resolve().parent
UI_FILE = BASE_DIR / "ui" / "index.html"

CONFIG_DIR = Path.home() / "Library" / "Application Support" / "YT-DOWNLOADER"
CONFIG_FILE = CONFIG_DIR / "config.json"

GITHUB_USER_URL = "https://github.com/donzepam"
GITHUB_USER_URL = "https://github.com/donzepam"
REPO_URL = "https://github.com/garsiasai/yt-downloader-app"
APP_VERSION = "1.0.0-beta"

ABOUT_TEXT = (
    f"YT-DOWNLOADER (v{APP_VERSION} — macOS)\n"
    "Hecho con 🤖🖤 para ayudar en tus tareas"
    "Interfaz gráfica gratuita y de código abierto creada sobre herramientas "
    "mantenidas por la comunidad de GitHub:\n"
    "• yt-dlp: https://github.com/yt-dlp/yt-dlp\n"
    "• FFmpeg: https://ffmpeg.org/\n"
    "• pywebview: https://github.com/r0x0r/pywebview\n"
    "• Python: https://www.python.org/\n"
    "• PyInstaller: https://github.com/pyinstaller/pyinstaller\n\n"
    f"Autor: {GITHUB_USER_URL}\n"
)

LEGAL_TEXT = (
    "AVISO LEGAL Y LICENCIAS DE TERCEROS\n\n"
    "1. Exención de responsabilidad y uso\n"
    "YT-DOWNLOADER es una interfaz gráfica independiente que actúa únicamente como "
    "puente hacia herramientas de línea de comandos instaladas localmente o incluidas "
    "en el paquete. El autor de esta interfaz no aloja, distribuye ni controla ningún "
    "contenido multimedia, ni mantiene afiliación alguna con YouTube u otras "
    "plataformas compatibles.\n\n"
    "El software se entrega \"tal cual\" (AS IS), sin garantías de ningún tipo, "
    "expresas o implícitas. El usuario final es el único responsable del uso que "
    "haga de esta aplicación y debe asegurarse de respetar los derechos de autor y "
    "los términos de servicio de cada plataforma.\n\n"
    "2. Atribuciones y licencias de software de terceros\n"
    "• yt-dlp (https://github.com/yt-dlp/yt-dlp): código fuente bajo Unlicense "
    "(dominio público). Los ejecutables compilados (yt-dlp_macos) incluyen "
    "bibliotecas de terceros (GPLv3+, MIT, BSD-3-Clause, MPLv2) detalladas en "
    "THIRD_PARTY_LICENSES.txt del repositorio oficial.\n"
    "• FFmpeg (https://ffmpeg.org/ | https://www.ffmpeg.org/legal.html): marca "
    "registrada de Fabrice Bellard; licencias LGPLv2.1+ y/o GPLv3+ según la "
    "compilación (ver también yt-dlp/FFmpeg-Builds en https://github.com).\n"
    "• pywebview (https://github.com/r0x0r/pywebview): Copyright © 2014–present "
    "Roman Sirokov. Licencia BSD de 3 cláusulas.\n"
    "• Python (https://www.python.org/): licencia PSF.\n"
    "• PyInstaller (https://github.com/pyinstaller/pyinstaller): licencia GPLv2+ "
    "con excepción de bootloader para distribución de aplicaciones."
)

def _cargar_carpeta_config() -> Path:
    default_folder = Path.home() / "Downloads"
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            raw = data.get("folder")
            if isinstance(raw, str) and raw.strip():
                candidata = Path(raw).expanduser()
                if candidata.exists() and candidata.is_dir():
                    return candidata
    except Exception:
        pass
    return default_folder


def _cargar_config() -> tuple[Path, bool]:
    default_folder = Path.home() / "Downloads"
    default_auto = True
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            folder = default_folder
            raw = data.get("folder")
            if isinstance(raw, str) and raw.strip():
                candidata = Path(raw).expanduser()
                if candidata.exists() and candidata.is_dir():
                    folder = candidata
            auto = bool(data["auto"]) if isinstance(data.get("auto"), bool) else default_auto
            return folder, auto
    except Exception:
        pass
    return default_folder, default_auto


def _guardar_config(folder: Path, auto: bool) -> None:
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        tmp_file = CONFIG_FILE.with_suffix(".json.tmp")
        tmp_file.write_text(
            json.dumps({"folder": str(folder), "auto": bool(auto)}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp_file.replace(CONFIG_FILE)
    except Exception:
        pass


def _guardar_carpeta_config(folder: Path) -> None:
    _, auto = _cargar_config()
    _guardar_config(folder, auto)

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
    limpio = texto.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    if url_opcional:
        script = (
            f'display dialog "{limpio}" buttons {{"Abrir enlace", "Cerrar"}} '
            f'default button "Cerrar" with title "{titulo}"'
        )
        r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and "Abrir enlace" in (r.stdout or ""):
            subprocess.run(["open", url_opcional], check=False)
    else:
        script = (
            f'display dialog "{limpio}" buttons {{"Cerrar"}} '
            f'default button "Cerrar" with title "{titulo}"'
        )
        subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=60)



class BridgeAPI:
    def open_about(self) -> dict[str, Any]:
        threading.Thread(
            target=_mostrar_dialogo_macos,
            args=("Acerca de YT-DOWNLOADER", ABOUT_TEXT, REPO_URL),
            daemon=True,
        ).start()
        return {"ok": True}

    def open_legal(self) -> dict[str, Any]:
        threading.Thread(
            target=_mostrar_dialogo_macos,
            args=("Aviso legal y licencias", LEGAL_TEXT, None),
            daemon=True,
        ).start()
        return {"ok": True}

    def __init__(self) -> None:
        self._window: Optional[webview.Window] = None
        self._folder, self._auto = _cargar_config()
        self._busy: bool = False
        self._items: list[dict[str, Any]] = []
        self._processes: dict[str, Any] = {}
        self._meta_cache: dict[str, dict[str, Any]] = {}
        self._lock = threading.Lock()

    def _eval(self, js: str) -> None:
        if self._window is not None:
            try:
                self._window.evaluate_js(js)
            except Exception:
                pass

    def _sync_state(self) -> None:
        payload = {
            "items": self._items,
            "auto": self._auto,
            "busy": self._busy,
            "folder": str(self._folder),
        }
        self._eval(f"window.__YT_APP__ && window.__YT_APP__.setState({json.dumps(payload, ensure_ascii=False)});")

    def get_state(self) -> dict[str, Any]:
        return {"items": self._items, "auto": self._auto, "busy": self._busy, "folder": str(self._folder)}

    def read_clipboard(self) -> str:
        return _leer_portapapeles_macos()

    def _find(self, item_id: str) -> Optional[dict[str, Any]]:
        return next((x for x in self._items if x["id"] == item_id), None)

    def add_url(self, raw_text: str) -> dict[str, Any]:
        texto = (raw_text or "").strip()
        if not texto:
            texto = _leer_portapapeles_macos()
        url = extraer_url(texto)
        if not url:
            return {"ok": False, "message": "Eso no parece un enlace válido."}

        norm = normalizar_url(url)
        with self._lock:
            is_dup = any(
                normalizar_url(x["url"]) == norm and x["status"] not in ("error", "cancelado")
                for x in self._items
            )
            item_id = uuid.uuid4().hex[:8]
            cached = self._meta_cache.get(norm)
            item: dict[str, Any] = {
                "id": item_id,
                "url": url,
                "norm": norm,
                "title": (cached["titulo"] if cached else url),
                "status": "duplicado" if is_dup else "consultando",
                "error": "",
                "options": (cached["opciones"] if cached else []),
                "active_option": (
                    cached["opcion_activa"]
                    if cached
                    else {"label": "Por defecto", "short": "MP4", "fmt_spec": FORMATO_DEFECTO, "merge_ext": "mp4", "solo_audio": False, "bytes": 0}
                ),
                "size": (cached["peso"] if cached else "…"),
                "duration": (cached["duracion"] if cached else "…"),
                "bytes": (cached["bytes"] if cached else 0),
                "frac": 0.0,
                "eta": None,
                "route": None,
                "force_suffix": is_dup,
            }
            self._items.append(item)
            self._sync_state()

        if is_dup:
            item["status"] = "duplicado"
            item["force_suffix"] = True
            self._sync_state()
            return {"ok": True}

        if cached:
            # Si no está en la cola, no es duplicado; si ya existe archivo en disco, pedir sufijo al descargar
            title_guess = (cached.get("titulo") or "").strip()
            exists_on_disk = False
            if title_guess:
                safe_prefix = title_guess[:40]
                try:
                    exists_on_disk = any(
                        p.is_file() and not p.name.startswith(".") and p.stem.startswith(safe_prefix[:20])
                        for p in self._folder.iterdir()
                    )
                except Exception:
                    exists_on_disk = False
            item["force_suffix"] = bool(exists_on_disk)
            item["status"] = "listo"
            self._sync_state()
            if self._auto:
                self.start_queue()
            return {"ok": True}

        threading.Thread(target=self._query_worker, args=(item_id, url, norm), daemon=True).start()
        return {"ok": True}

    def _query_worker(self, item_id: str, url: str, norm: str) -> None:
        info, err = consultar_info_completa(url)
        with self._lock:
            it = self._find(item_id)
            if not it:
                return
            if info:
                self._meta_cache[norm] = info
                title_guess = (info.get("titulo") or "").strip()
                exists_on_disk = False
                if title_guess:
                    try:
                        exists_on_disk = any(
                            p.is_file() and not p.name.startswith(".") and p.stem.startswith(title_guess[:20])
                            for p in self._folder.iterdir()
                        )
                    except Exception:
                        exists_on_disk = False
                it.update(
                    status="listo",
                    title=info["titulo"],
                    options=info["opciones"],
                    active_option=info["opcion_activa"],
                    size=info["peso"],
                    duration=info["duracion"],
                    bytes=info["bytes"],
                    force_suffix=bool(it.get("force_suffix") or exists_on_disk),
                )
            else:
                it.update(status="error", error=err or "Error", size="—", duration="—")
            self._sync_state()
        if info and self._auto:
            self.start_queue()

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
            self.start_queue()
        return {"ok": True}

    def toggle_auto(self) -> dict[str, Any]:
        self._auto = not self._auto
        _guardar_config(self._folder, self._auto)
        self._sync_state()
        if self._auto:
            self.start_queue()
        return {"auto": self._auto}

    def choose_folder(self) -> dict[str, Any]:
        if self._window is None:
            return {"folder": str(self._folder)}
        result = self._window.create_file_dialog((webview.FileDialog.FOLDER if hasattr(webview, "FileDialog") else webview.FOLDER_DIALOG), directory=str(self._folder))
        if result:
            nueva = Path(result[0])
            if nueva.exists() and nueva.is_dir():
                self._folder = nueva
                _guardar_carpeta_config(self._folder)
                self._sync_state()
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

    def open_in_finder(self, item_id: str) -> dict[str, Any]:
        it = self._find(item_id)
        if not it:
            return {"ok": False}
        route = it.get("route")
        if route and Path(route).exists():
            subprocess.run(["open", "-R", route])
        else:
            subprocess.run(["open", str(self._folder)])
        return {"ok": True}

    def download_selected(self, item_ids: list[str]) -> dict[str, Any]:
        target = set(item_ids or [])
        with self._lock:
            for it in self._items:
                if it["id"] in target and it["status"] in ("duplicado", "cancelado", "error", "descargado"):
                    it["force_suffix"] = it["status"] in ("duplicado", "descargado")
                    it["status"] = "listo"
                    it["frac"] = 0.0
                    it["eta"] = None
            self._sync_state()
        return self.start_queue()

    def cancel_items(self, item_ids: list[str]) -> dict[str, Any]:
        with self._lock:
            for iid in item_ids or []:
                proc = self._processes.pop(iid, None)
                if proc is not None:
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
                if it["id"] in target:
                    it["status"] = "consultando"
                    it["error"] = ""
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
        script = (
            f'display dialog "¿Quitar de la cola y mover {count} archivo(s) a la Papelera?" '
            'buttons {"Cancelar", "Eliminar"} default button "Cancelar" with icon caution'
        )
        try:
            r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=30)
            return r.returncode == 0 and "Eliminar" in (r.stdout or "")
        except Exception:
            return False

    def delete_files(self, item_ids: list[str]) -> dict[str, Any]:
        target = set(item_ids or [])
        existing = [
            Path(it["route"])
            for it in self._items
            if it["id"] in target and it.get("route") and Path(it["route"]).exists()
        ]
        if not existing:
            return {"ok": False, "message": "Ninguno de los elementos seleccionados tiene un archivo en disco."}
        if not self._confirm_delete(len(existing)):
            return {"ok": False}
        for p in existing:
            try:
                _mover_a_papelera(p)
            except Exception as exc:
                return {"ok": False, "message": f"No se pudo borrar {p.name}: {exc}"}
        return self.remove_items(list(target))

    def start_queue(self) -> dict[str, Any]:
        with self._lock:
            if self._busy:
                return {"ok": True}
            if not tiene_ytdlp():
                return {"ok": False, "message": "No se encontró yt-dlp."}
            self._busy = True
            self._sync_state()
        threading.Thread(target=self._run_next, daemon=True).start()
        return {"ok": True}

    def _run_next(self) -> None:
        with self._lock:
            nxt = next((x for x in self._items if x["status"] == "listo"), None)
            if not nxt:
                self._busy = False
                self._sync_state()
                return
            item_id = nxt["id"]
            nxt.update(status="descargando", frac=0.0, eta=None, error="")
            url = nxt["url"]
            op = nxt["active_option"]
            total_bytes = nxt.get("bytes") or 0
            force_suffix = bool(nxt.get("force_suffix"))
            folder = self._folder
            self._sync_state()

        def on_progress(frac: float, eta: Optional[float]) -> None:
            with self._lock:
                it = self._find(item_id)
                if it:
                    it["frac"] = frac
                    it["eta"] = eta
                    self._sync_state()

        def on_proc(proc: Any) -> None:
            with self._lock:
                if self._find(item_id):
                    self._processes[item_id] = proc
                else:
                    proc.terminate()

        ok, route, err, cancelled = ejecutar_descarga(
            url=url,
            carpeta=folder,
            opcion=op,
            total_bytes=total_bytes,
            forzar_sufijo=force_suffix,
            al_progreso=on_progress,
            al_proceso=on_proc,
        )

        with self._lock:
            self._processes.pop(item_id, None)
            it = self._find(item_id)
            if it:
                if ok:
                    it.update(status="descargado", route=route, frac=1.0, eta=None)
                elif cancelled:
                    it.update(status="cancelado", frac=0.0, eta=None)
                else:
                    it.update(status="error", error=err or "Falló la descarga")
            self._sync_state()

        self._run_next()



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
            NSTextAlignmentCenter,
            NSTextAlignmentLeft,
            NSTextField,
            NSTextView,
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

        def _make_label(text: str, rect, size: float, bold: bool = False, align=NSTextAlignmentCenter, color=None):
            lbl = NSTextField.alloc().initWithFrame_(rect)
            lbl.setStringValue_(text)
            lbl.setBezeled_(False)
            lbl.setDrawsBackground_(False)
            lbl.setEditable_(False)
            lbl.setSelectable_(False)
            lbl.setAlignment_(align)
            lbl.setFont_(NSFont.boldSystemFontOfSize_(size) if bold else NSFont.systemFontOfSize_(size))
            if color is not None:
                lbl.setTextColor_(color)
            return lbl

        def _presentar_panel() -> None:
            w = 430
            h_compact = 188
            h_expanded = 430

            panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
                NSMakeRect(0, 0, w, h_compact),
                NSWindowStyleMaskTitled | NSWindowStyleMaskClosable,
                NSBackingStoreBuffered,
                False,
            )
            panel.setTitle_("About YT-DOWNLOADER")
            panel.setReleasedWhenClosed_(False)
            panel.center()

            content = panel.contentView()

            title_lbl = _make_label(
                f"YT-DOWNLOADER  v{APP_VERSION}",
                NSMakeRect(24, h_compact - 58, w - 48, 28),
                16,
                bold=True,
            )
            made_lbl = _make_label(
                "Hecho con 🤖🖤 para ayudar en tus tareas",
                NSMakeRect(24, h_compact - 86, w - 48, 22),
                12,
                color=NSColor.secondaryLabelColor(),
            )

            row_w = 82 + 8 + 116
            row_x = (w - row_w) / 2
            btn_y = h_compact - 122

            more_btn = NSButton.alloc().initWithFrame_(NSMakeRect(row_x, btn_y, 82, 24))
            more_btn.setTitle_("Más…")
            more_btn.setBezelStyle_(NSBezelStyleRounded)
            more_btn.setFont_(NSFont.systemFontOfSize_(11))
            if hasattr(more_btn, "cell") and more_btn.cell():
                more_btn.cell().setControlSize_(1)
            more_btn.setWantsLayer_(True)
            if more_btn.layer():
                more_btn.layer().setCornerRadius_(12.0)
                more_btn.layer().setMasksToBounds_(True)

            ytdlp_btn = NSButton.alloc().initWithFrame_(NSMakeRect(row_x + 90, btn_y, 116, 24))
            ytdlp_btn.setTitle_("Basado en yt-dlp")
            ytdlp_btn.setBezelStyle_(NSBezelStyleRounded)
            ytdlp_btn.setFont_(NSFont.systemFontOfSize_(11))
            if hasattr(ytdlp_btn, "cell") and ytdlp_btn.cell():
                ytdlp_btn.cell().setControlSize_(1)
            ytdlp_btn.setWantsLayer_(True)
            if ytdlp_btn.layer():
                ytdlp_btn.layer().setCornerRadius_(12.0)
                ytdlp_btn.layer().setMasksToBounds_(True)

            close_btn = NSButton.alloc().initWithFrame_(NSMakeRect((w - 88) / 2, 16, 88, 24))
            close_btn.setTitle_("Cerrar")
            if hasattr(close_btn, "cell") and close_btn.cell():
                close_btn.cell().setControlSize_(1)
            close_btn.setWantsLayer_(True)
            if close_btn.layer():
                close_btn.layer().setCornerRadius_(12.0)
                close_btn.layer().setMasksToBounds_(True)
            close_btn.setBezelStyle_(NSBezelStyleRounded)
            close_btn.setKeyEquivalent_("\r")

            # Zona expandible (oculta al inicio)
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

            # Botones pequeños de enlaces (solo al expandir)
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

            # Autor al final, texto sobrio y no destacado
            author_lbl = NSButton.alloc().initWithFrame_(NSMakeRect(24, 46, w - 48, 18))
            author_lbl.setTitle_("Autor: DNZ — https://github.com/donzepam")
            author_lbl.setBordered_(False)
            author_lbl.setFont_(NSFont.systemFontOfSize_(10))
            author_lbl.setContentTintColor_(NSColor.secondaryLabelColor())
            author_lbl.setHidden_(True)

            class _AboutController(objc.lookUpClass("NSObject")):
                def openAuthor_(self, sender) -> None:
                    _abrir_url("https://github.com/donzepam")

                def openYtdlp_(self, sender) -> None:
                    _abrir_url("https://github.com/yt-dlp/yt-dlp")

                def toggleMore_(self, sender) -> None:
                    expanded = not scroll.isHidden()
                    next_expanded = not expanded
                    target_h = h_expanded if next_expanded else h_compact

                    frame = panel.frame()
                    delta = target_h - frame.size.height
                    frame.origin.y -= delta
                    frame.size.height = target_h
                    panel.setFrame_display_animate_(frame, True, True)

                    title_lbl.setFrame_(NSMakeRect(24, target_h - 58, w - 48, 28))
                    made_lbl.setFrame_(NSMakeRect(24, target_h - 86, w - 48, 22))
                    row_w = 82 + 8 + 116
                    row_x = (w - row_w) / 2
                    btn_y = target_h - 122
                    more_btn.setFrame_(NSMakeRect(row_x, btn_y, 82, 24))
                    if "ytdlp_btn" in locals() or "ytdlp_btn" in globals():
                        ytdlp_btn.setFrame_(NSMakeRect(row_x + 90, btn_y, 116, 24))

                    scroll.setHidden_(not next_expanded)
                    for b, _ in link_buttons:
                        b.setHidden_(not next_expanded)
                    author_lbl.setHidden_(not next_expanded)

                    more_btn.setTitle_("Menos" if next_expanded else "Más…")

                def closePanel_(self, sender) -> None:
                    panel.orderOut_(sender)
                def openLink_(self, sender) -> None:
                    tag = sender.tag()
                    if 0 <= tag < len(LINKS_CREDITOS):
                        _abrir_url(LINKS_CREDITOS[tag][1])

            ctrl = _AboutController.alloc().init()
            globals()["_ABOUT_PANEL_CTRL"] = ctrl
            globals()["_ABOUT_PANEL_REF"] = panel

            more_btn.setTarget_(ctrl)
            more_btn.setAction_("toggleMore:")

            ytdlp_btn.setTarget_(ctrl)
            ytdlp_btn.setAction_("openYtdlp:")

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
            content.addSubview_(ytdlp_btn)
            content.addSubview_(scroll)
            content.addSubview_(author_lbl)
            content.addSubview_(close_btn)

            panel.makeKeyAndOrderFront_(None)
            NSApp().activateIgnoringOtherApps_(True)

        class _AboutTarget(objc.lookUpClass("NSObject")):
            def showAbout_(self, sender) -> None:
                _presentar_panel()

        target = _AboutTarget.alloc().init()
        globals()["_ABOUT_MENU_TARGET"] = target

        main_menu = NSApp().mainMenu()
        if main_menu and main_menu.numberOfItems() > 0:
            app_menu = main_menu.itemAtIndex_(0).submenu()
            if app_menu and app_menu.numberOfItems() > 0:
                about_item = app_menu.itemAtIndex_(0)
                about_item.setTitle_("About YT-DOWNLOADER")
                about_item.setTarget_(target)
                about_item.setAction_("showAbout:")
                return
    except Exception:
        pass

    threading.Thread(
        target=_mostrar_dialogo_macos,
        args=("About YT-DOWNLOADER", f"{ABOUT_TEXT}\n\n{LEGAL_TEXT}", GITHUB_USER_URL),
        daemon=True,
    ).start()

def main() -> None:
    api = BridgeAPI()
    window = webview.create_window(
        title="YT-DOWNLOADER",
        url=UI_FILE.as_uri(),
        js_api=api,
        width=980,
        height=560,
        min_size=(760, 420),
        resizable=True,
    )
    api._window = window
    webview.start(debug=False)


if __name__ == "__main__":
    main()


def _open_ytdlp_repo(_sender=None):
    from AppKit import NSWorkspace
    from Foundation import NSURL
    NSWorkspace.sharedWorkspace().openURL_(NSURL.URLWithString_("https://github.com/yt-dlp/yt-dlp"))

def _style_pill_button(btn, title, width=96):
    btn.setTitle_(title)
    btn.setBezelStyle_(1)  # NSRoundedBezelStyle
    btn.setFrameSize_((width, 24))
    if hasattr(btn, "cell") and btn.cell():
        btn.cell().setControlSize_(1)  # NSSmallControlSize


def _configure_about_buttons(more_btn, close_btn, ytdlp_btn=None):
    from AppKit import NSBezierPath, NSColor
    for btn, title, w in (
        (more_btn, "Más...", 86),
        (close_btn, "Cerrar", 92),
    ):
        if btn is None:
            continue
        btn.setTitle_(title)
        btn.setFrameSize_((w, 26))
        btn.setWantsLayer_(True)
        if btn.layer():
            btn.layer().setCornerRadius_(13.0)
            btn.layer().setMasksToBounds_(True)
        if hasattr(btn, "cell") and btn.cell():
            btn.cell().setControlSize_(1)  # NSSmallControlSize
    if ytdlp_btn is not None:
        ytdlp_btn.setTitle_("Basado en yt-dlp")
        ytdlp_btn.setFrameSize_((126, 26))
        ytdlp_btn.setWantsLayer_(True)
        if ytdlp_btn.layer():
            ytdlp_btn.layer().setCornerRadius_(13.0)
            ytdlp_btn.layer().setMasksToBounds_(True)
