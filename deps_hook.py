"""
Hook de UI para dependencias (separado de BridgeAPI).
Ejecuta chequeos/descargas en hilo de fondo y despacha avisos fuera de self._lock.
"""
from __future__ import annotations

import threading
from typing import Any, Callable

import core
from i18n import t as _tr
from deps_manager import (
    comprobar_actualizacion_ytdlp,
    debe_forzar_revision_por_fallos,
    instalar_ffmpeg,
    instalar_o_actualizar_ytdlp,
    obtener_estado_dependencias,
    restaurar_respaldo_ytdlp,
)

def _idioma_actual() -> str:
    """Idioma activo: config.lang si esta, sino deteccion del sistema."""
    try:
        from app import _idioma_efectivo
        return _idioma_efectivo()
    except Exception:
        return "es"


def _avance(api: Any, nombre: str, lang: str) -> Callable[[str, float], None]:
    """Devuelve una función que muestra 'Descargando <nombre>… 45%' en la ventana."""
    ultimo = [-1]

    def _cb(_msg: str, frac: float) -> None:
        pct = max(0, min(100, int(frac * 100)))
        if pct == ultimo[0]:
            return
        ultimo[0] = pct
        api._set_note(_tr("deps_progress", lang=lang, name=nombre, pct=pct))

    return _cb


ConfirmFn = Callable[[str, str, list[str]], str]
NotifyFn = Callable[[str, str], None]


def check_and_prompt_deps(
    api: Any,
    confirm_fn: ConfirmFn,
    notify_fn: NotifyFn,
    check_updates: bool = True,
) -> None:
    def _worker() -> None:
        try:
            lang = _idioma_actual()
            ffmpeg_bin = core.resolver_binario("ffmpeg")
            # [2.1] Ya no se pasa fallback_actual (esa constante se eliminó de core.py).
            ytdlp_bin = core.resolver_binario("yt-dlp")
            status = obtener_estado_dependencias(ytdlp_bin, ffmpeg_bin)

            # [2.1] Diálogo único si falta cualquiera de las dos.
            faltantes: list[str] = []
            if status.needs_ytdlp:
                faltantes.append("yt-dlp (~30 MB)")
            if status.needs_ffmpeg:
                faltantes.append("FFmpeg (~100 MB)")

            if faltantes:
                elegido = confirm_fn(
                    _tr("deps_missing_title", lang=lang),
                    _tr("deps_missing_body", lang=lang, items="\n  • ".join(faltantes)),
                    [_tr("btn_cancel", lang=lang), _tr("btn_download", lang=lang)],
                )
                if elegido != _tr("btn_download", lang=lang):
                    return

                if status.needs_ytdlp:
                    try:
                        ok, msg = instalar_o_actualizar_ytdlp(on_progress=_avance(api, "yt-dlp", lang))
                    finally:
                        api._set_note("")
                    ytdlp_bin, _ = core.refrescar_binarios()
                    with api._lock:
                        api._sync_state()
                    notify_fn("yt-dlp", msg)
                    if not ok:
                        return

                if status.needs_ffmpeg:
                    try:
                        ok, msg = instalar_ffmpeg(on_progress=_avance(api, "FFmpeg", lang))
                    finally:
                        api._set_note("")
                    core.refrescar_binarios()
                    with api._lock:
                        api._sync_state()
                    notify_fn("FFmpeg", msg)
                    if not ok:
                        return

            if check_updates:
                forzar_por_fallo = debe_forzar_revision_por_fallos()
                upd = comprobar_actualizacion_ytdlp(
                    intervalo_seg=48 * 3600,
                    forzar=forzar_por_fallo,
                    incluir_diagnostico_repo=True,
                    ytdlp_path=ytdlp_bin,
                )
                if upd.get("ok") and upd.get("update_available"):
                    latest = upd.get("latest_version")
                    elegido = confirm_fn(
                        "Actualización de yt-dlp disponible",
                        f"Hay una nueva versión de yt-dlp ({latest}). "
                        "¿Deseas actualizar el motor ahora?",
                        ["Ahora no", "Actualizar"],
                    )
                    if elegido == "Actualizar":
                        ok, msg = instalar_o_actualizar_ytdlp(force=True)
                        core.refrescar_binarios()
                        with api._lock:
                            api._sync_state()
                        titulo = "Actualización" if ok else "Actualización (error)"
                        notify_fn(titulo, msg)
        except Exception as exc:
            notify_fn("Dependencias", f"No se pudo verificar dependencias: {exc}")

    threading.Thread(target=_worker, daemon=True).start()


def install_ffmpeg_on_demand(api: Any, confirm_fn: ConfirmFn, notify_fn: NotifyFn) -> None:
    def _worker() -> None:
        try:
            lang = _idioma_actual()
            if core.resolver_binario("ffmpeg"):
                return
            elegido = confirm_fn(
                _tr("ffmpeg_need_title", lang=lang),
                _tr("ffmpeg_need_body", lang=lang),
                [_tr("btn_cancel", lang=lang), _tr("btn_download", lang=lang)],
            )
            if elegido == _tr("btn_download", lang=lang):
                try:
                    ok, msg = instalar_ffmpeg(on_progress=_avance(api, "FFmpeg", lang))
                finally:
                    api._set_note("")
                core.refrescar_binarios()
                with api._lock:
                    api._sync_state()
                titulo = "FFmpeg" if ok else "FFmpeg (error)"
                notify_fn(titulo, msg)
        except Exception as exc:
            notify_fn("FFmpeg", f"No se pudo instalar FFmpeg: {exc}")

    threading.Thread(target=_worker, daemon=True).start()


def rollback_ytdlp(api: Any, notify_fn: NotifyFn) -> None:
    def _worker() -> None:
        try:
            _, msg = restaurar_respaldo_ytdlp()
            core.refrescar_binarios()
            with api._lock:
                api._sync_state()
            notify_fn("Respaldo yt-dlp", msg)
        except Exception as exc:
            notify_fn("Respaldo yt-dlp", f"No se pudo restaurar el respaldo: {exc}")

    threading.Thread(target=_worker, daemon=True).start()
