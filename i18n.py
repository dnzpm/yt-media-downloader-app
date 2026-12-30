from __future__ import annotations

import locale
import subprocess
from typing import Any

STRINGS: dict[str, dict[str, str]] = {
    "es": {
        "about_title": "Acerca de YT-MEDIA-DOWNLOADER",
        "about_panel_title": "About YT-MEDIA-DOWNLOADER",
        "about_body": (
            "YT-MEDIA-DOWNLOADER (v{version} — macOS)\n"
            "Hecho con 🤖🍺 para ayudar en tus tareas\n\n"
            "Autor: {author}\n"
            "Complementos gestionados en ~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin/"
        ),
        "about_made_with": "Hecho con 🤖🍺 para ayudar en tus tareas",
        "legal_title": "Aviso legal y licencias",
        "btn_close": "Cerrar",
        "btn_open_link": "Abrir enlace",
        "btn_cancel": "Cancelar",
        "btn_accept": "Aceptar",
        "btn_more": "Más…",
        "btn_less": "Menos",
        "btn_delete": "Eliminar",
        "btn_clear_queue": "Limpiar fila",
        "btn_download": "Descargar",
        "btn_now_no": "Ahora no",
        "btn_update": "Actualizar",
        "non_yt_title": "Enlace no reconocido",
        "non_yt_msg": "El enlace no parece de YouTube:\n{url}\n\n¿Quieres agregarlo de todos modos?",
        "queue_full_title": "¡ATENCIÓN!",
        "queue_full_msg": "🔴 Tienes {max_items} elementos en cola 👀\nBorra algunos para continuar ✂️",
        "queue_warn_title": "¡ATENCIÓN!",
        "queue_warn_msg": "🤔 Llevas {count} elementos en la cola 👀\n¿Continuamos?",
        "delete_title": "¿Mover a la Papelera?",
        "delete_msg": "👀 Se quitarán {count} archivo(s) de la cola\ny se moverán a la Papelera 🗑️",
        "invalid_url": "Eso no parece un enlace válido.",
        "missing_ytdlp": "No se encontró yt-dlp. Usa la comprobación de dependencias para instalarlo en tu carpeta de soporte.",
        "clip_missing_bounds": "Completa Inicio (In) y Fin (Out) o déjalos ambos vacíos.",
        "clip_invalid_format": "Formato inválido. Usa MM:SS o HH:MM:SS (ej. 01:15 o 1:05:30).",
        "clip_start_ge_end": "El inicio debe ser menor que el fin.",
        "clip_normalize_err": "No se pudo normalizar el rango In/Out.",
        "item_not_found": "Elemento no encontrado.",
        "no_files_on_disk": "Ninguno de los elementos seleccionados tiene un archivo en disco.",
        "delete_err": "No se pudo borrar {name}: {err}",
        "download_failed": "Falló la descarga",
        "retrying": "Reintentando ({n}/2)…",

        "no_title": "(sin título)",
        "opt_default_h": "Por defecto ({h}p)",
        "opt_default_mp4": "Por defecto (MP4)",
        "opt_quality_mp4": "{name} · MP4",
        "opt_audio_m4a": "Solo audio · M4A",
        "opt_audio_mp3": "Solo audio · MP3",
        "err_private": "Video privado",
        "err_members": "Solo para miembros",
        "err_age": "Restringido por edad",
        "err_bot": "YouTube pide verificación",
        "err_geo": "Bloqueado en tu país",
        "err_upcoming": "Aún no se emite",
        "err_unavailable": "Video no disponible",
        "err_no_ffmpeg": "Falta ffmpeg",
        "err_unsupported": "Enlace no compatible",
        "err_invalid_url": "Enlace roto",
        "err_403": "Acceso bloqueado (403)",
        "err_404": "El enlace no existe",
        "err_no_format": "Formato no disponible",
        "err_no_net": "Sin conexión",
        "err_timeout": "Sin respuesta",
        "err_ytdlp_missing": "yt-dlp no encontrado",
        "err_unexpected": "Error inesperado",
        "err_bad_link": "Enlace con problemas",
        "err_bad_json": "Respuesta ilegible",
        "err_dir_unavailable": "Carpeta de destino no disponible",
        "err_canceled": "Cancelado",
        "err_no_file": "No se encontró el archivo descargado",
        "err_save_file": "No se pudo guardar el archivo: {err}",

        "deps_title": "Dependencias",
        "deps_missing_title": "Dependencias faltantes",
        "deps_progress": "Descargando {name}… {pct}%",
        "deps_missing_body": (
            "Para funcionar, YT-MEDIA-DOWNLOADER necesita descargar:\n\n  • {items}\n\n"
            "¿Autorizas la descarga ahora? Se instalarán en "
            "~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin/"
        ),
        "deps_check_err": "No se pudo verificar dependencias: {err}",
        "upd_title": "Actualización de yt-dlp disponible",
        "upd_body": "Hay una nueva versión de yt-dlp ({latest}). ¿Deseas actualizar el motor ahora?",
        "upd_ok_title": "Actualización",
        "upd_err_title": "Actualización (error)",
        "ffmpeg_need_title": "Complemento FFmpeg necesario",
        "ffmpeg_need_body": "Unir pistas, recortar clips o convertir a MP3 requiere FFmpeg (~100 MB). ¿Quieres descargarlo en tu carpeta de soporte?",
        "ffmpeg_err_title": "FFmpeg (error)",
        "ffmpeg_err_body": "No se pudo instalar FFmpeg: {err}",
        "rollback_title": "Respaldo yt-dlp",
        "rollback_err": "No se pudo restaurar el respaldo: {err}",
    },
    "en": {
        "about_title": "About YT-MEDIA-DOWNLOADER",
        "about_panel_title": "About YT-MEDIA-DOWNLOADER",
        "about_body": (
            "YT-MEDIA-DOWNLOADER (v{version} — macOS)\n"
            "Made with 🤖🍺 to help with your tasks\n\n"
            "Author: {author}\n"
            "Components managed in ~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin/"
        ),
        "about_made_with": "Made with 🤖🍺 to help with your tasks",
        "legal_title": "Legal Notice & Licenses",
        "btn_close": "Close",
        "btn_open_link": "Open link",
        "btn_cancel": "Cancel",
        "btn_accept": "OK",
        "btn_more": "More…",
        "btn_less": "Less",
        "btn_delete": "Delete",
        "btn_clear_queue": "Clear finished",
        "btn_download": "Download",
        "btn_now_no": "Not now",
        "btn_update": "Update",
        "non_yt_title": "Unrecognized link",
        "non_yt_msg": "This link doesn't look like YouTube:\n{url}\n\nAdd it anyway?",
        "queue_full_title": "Heads up!",
        "queue_full_msg": "🔴 You have {max_items} items in queue 👀\nRemove some to continue ✂️",
        "queue_warn_title": "Heads up!",
        "queue_warn_msg": "🤔 You have {count} items in the queue 👀\nContinue?",
        "delete_title": "Move to Trash?",
        "delete_msg": "👀 {count} file(s) will be removed from the queue\nand moved to the Trash 🗑️",
        "invalid_url": "That doesn't look like a valid link.",
        "missing_ytdlp": "yt-dlp was not found. Use the dependency check to install it in your Support folder.",
        "clip_missing_bounds": "Fill in both Start (In) and End (Out), or leave both empty.",
        "clip_invalid_format": "Invalid format. Use MM:SS or HH:MM:SS (e.g. 01:15 or 1:05:30).",
        "clip_start_ge_end": "Start time must be earlier than end time.",
        "clip_normalize_err": "Could not normalize the In/Out range.",
        "item_not_found": "Item not found.",
        "no_files_on_disk": "None of the selected items has a file on disk.",
        "delete_err": "Could not delete {name}: {err}",
        "download_failed": "Download failed",
        "retrying": "Retrying ({n}/2)…",

        "no_title": "(untitled)",
        "opt_default_h": "Default ({h}p)",
        "opt_default_mp4": "Default (MP4)",
        "opt_quality_mp4": "{name} · MP4",
        "opt_audio_m4a": "Audio only · M4A",
        "opt_audio_mp3": "Audio only · MP3",
        "err_private": "Private video",
        "err_members": "Members only",
        "err_age": "Age-restricted",
        "err_bot": "YouTube verification required",
        "err_geo": "Blocked in your country",
        "err_upcoming": "Not live yet",
        "err_unavailable": "Video unavailable",
        "err_no_ffmpeg": "Missing ffmpeg",
        "err_unsupported": "Unsupported link",
        "err_invalid_url": "Broken link",
        "err_403": "Access blocked (403)",
        "err_404": "Link not found",
        "err_no_format": "Format unavailable",
        "err_no_net": "No connection",
        "err_timeout": "Timed out",
        "err_ytdlp_missing": "yt-dlp not found",
        "err_unexpected": "Unexpected error",
        "err_bad_link": "Invalid link",
        "err_bad_json": "Invalid response",
        "err_dir_unavailable": "Destination folder unavailable",
        "err_canceled": "Cancelled",
        "err_no_file": "Downloaded file not found",
        "err_save_file": "Could not save file: {err}",

        "deps_title": "Dependencies",
        "deps_missing_title": "Missing dependencies",
        "deps_progress": "Downloading {name}… {pct}%",
        "deps_missing_body": (
            "To run, YT-MEDIA-DOWNLOADER needs to download:\n\n  • {items}\n\n"
            "Authorize download now? They will be installed in "
            "~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin/"
        ),
        "deps_check_err": "Could not check dependencies: {err}",
        "upd_title": "yt-dlp update available",
        "upd_body": "A new version of yt-dlp ({latest}) is available. Update the engine now?",
        "upd_ok_title": "Updated",
        "upd_err_title": "Update (error)",
        "ffmpeg_need_title": "FFmpeg add-on required",
        "ffmpeg_need_body": "Merging tracks, clipping, or converting to MP3 requires FFmpeg (~100 MB). Download it to your Support folder?",
        "ffmpeg_err_title": "FFmpeg (error)",
        "ffmpeg_err_body": "Could not install FFmpeg: {err}",
        "rollback_title": "yt-dlp backup",
        "rollback_err": "Could not restore backup: {err}",
    },
}


def detectar_idioma_sistema() -> str:
    try:
        out = subprocess.run(
            ["defaults", "read", "-g", "AppleLanguages"],
            capture_output=True, text=True, timeout=2, check=False,
        )
        raw = (out.stdout or "").lower()
        if '"en' in raw or "en-" in raw:
            return "en"
        if '"es' in raw or "es-" in raw:
            return "es"
    except Exception:
        pass
    loc = (locale.getlocale()[0] or "").lower()
    return "en" if loc.startswith("en") else "es"



import json
import sys
from pathlib import Path


def _locales_dirs() -> list[Path]:
    dirs: list[Path] = []
    # 1. Carpeta de usuario (para probar traducciones sin recompilar)
    support = Path.home() / "Library" / "Application Support" / "YT-MEDIA-DOWNLOADER" / "locales"
    dirs.append(support)
    # 2. Bundle de PyInstaller
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        dirs.append(Path(meipass) / "locales")
    # 3. Raíz del repo / junto a i18n.py
    dirs.append(Path(__file__).resolve().parent / "locales")
    return dirs


def _cargar_locale_json(lang: str) -> dict[str, str]:
    code = (lang or "").strip().lower()
    if not code:
        return {}
    merged: dict[str, str] = {}
    # Cargar de menor a mayor prioridad (repo -> _MEIPASS -> Application Support)
    for base in reversed(_locales_dirs()):
        fp = base / f"{code}.json"
        if not fp.is_file():
            continue
        try:
            raw = json.loads(fp.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for k, v in raw.items():
                    if isinstance(k, str) and isinstance(v, str):
                        merged[k] = v
        except Exception:
            continue
    return merged


def catalogo_idioma(lang: str) -> dict[str, str]:
    code = "en" if str(lang or "").lower().startswith("en") else (str(lang or "").strip().lower() or "es")
    base = dict(STRINGS.get("es") or {})
    if code in STRINGS:
        base.update(STRINGS[code])
    base.update(_cargar_locale_json("en" if code == "en" else "es"))
    if code not in ("es", "en"):
        base.update(_cargar_locale_json(code))
    else:
        base.update(_cargar_locale_json(code))
    return base


def t(key: str, lang: str = "es", **kwargs: Any) -> str:
    catalog = catalogo_idioma(lang)
    template = catalog.get(key) or STRINGS["es"].get(key) or key
    if kwargs:
        try:
            return template.format(**kwargs)
        except Exception:
            return template
    return template


ERROR_CODE_TO_I18N: dict[str, str] = {
    "ERR_403": "err_403",
    "ERR_NO_NET": "err_no_net",
    "ERR_TIMEOUT": "err_timeout",
    "ERR_AGE": "err_age",
    "ERR_BOT": "err_bot",
    "ERR_NO_FFMPEG": "err_no_ffmpeg",
    "ERR_BAD_LINK": "err_bad_link",
}
