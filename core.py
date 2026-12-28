#!/usr/bin/env python3
"""
Motor de cola y descargas para yt-dlp (sin dependencias de UI).
"""

import hashlib
import json
from collections import deque
from datetime import datetime
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

def resolver_binario(nombre: str, fallback_actual: str | None = None) -> str | None:
    candidatas: list[Path] = []

    soporte_bin = Path.home() / "Library" / "Application Support" / "YT-DOWNLOADER" / "bin" / nombre
    candidatas.append(soporte_bin)

    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        base_bundle = Path(meipass)
        candidatas.extend([
            base_bundle / "bin" / nombre,
            base_bundle.parent / "Resources" / "bin" / nombre,
        ])

    en_path = shutil.which(nombre)
    if en_path:
        candidatas.append(Path(en_path))

    candidatas.extend([
        Path("/opt/homebrew/bin") / nombre,
        Path("/usr/local/bin") / nombre,
    ])

    if fallback_actual:
        candidatas.append(Path(fallback_actual))

    for ruta in candidatas:
        try:
            if ruta.is_file() and os.access(ruta, os.X_OK):
                return str(ruta)
        except OSError:
            continue
    return None

FORMATO_DEFECTO = "bv*[vcodec^=avc1]+ba[ext=m4a]/b[ext=mp4]"
ENTORNO = {
    **os.environ,
    "PATH": "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", ""),
}


YTDLP_BIN = resolver_binario("yt-dlp")
FFMPEG_BIN = resolver_binario("ffmpeg")


def refrescar_binarios():
    global YTDLP_BIN, FFMPEG_BIN
    YTDLP_BIN = resolver_binario("yt-dlp")
    FFMPEG_BIN = resolver_binario("ffmpeg")
    return YTDLP_BIN, FFMPEG_BIN


def _entorno_para_programa(prog: str) -> dict[str, str]:
    env = dict(ENTORNO)
    p = Path(prog)
    if p.is_file():
        prog_dir = str(p.parent)
        partes = env.get("PATH", "").split(":")
        if prog_dir not in partes:
            env["PATH"] = f"{prog_dir}:{env.get('PATH', '')}"
    return env


def _limpiar_temporal_si_vacio(temporal: Path) -> None:
    try:
        entradas = list(temporal.iterdir())
    except OSError:
        return
    tiene_reanudable = any(
        p.name.endswith((".part", ".ytdl", ".temp")) or p.is_dir()
        for p in entradas
    )
    if not tiene_reanudable:
        shutil.rmtree(temporal, ignore_errors=True)

def programa_ytdlp(custom_path: Optional[str] = None) -> str:
    if custom_path and Path(custom_path).exists():
        return custom_path
    actual = resolver_binario("yt-dlp")
    if actual:
        return actual
    return shutil.which("yt-dlp") or "yt-dlp"


def tiene_ytdlp(custom_path: Optional[str] = None) -> bool:
    prog = programa_ytdlp(custom_path)
    return Path(prog).exists() or shutil.which(prog) is not None


def normalizar_url(url: str) -> str:
    try:
        p = urlparse(url.strip())
        host = p.netloc.lower().removeprefix("www.")
        qs = parse_qs(p.query, keep_blank_values=False)
        es_yt = (
            host == "youtu.be"
            or host.endswith(".youtu.be")
            or host == "youtube.com"
            or host.endswith(".youtube.com")
        )
        if es_yt:
            if host == "youtu.be" or host.endswith(".youtu.be"):
                vid = p.path.strip("/")
                return f"https://youtu.be/{vid}" if vid else url.strip()
            query = urlencode({k: v for k, v in qs.items() if k == "v"}, doseq=True)
            return urlunparse(("https", "www.youtube.com", p.path, "", query, ""))
        return urlunparse((p.scheme.lower() or "https", host, p.path.rstrip("/"), "", p.query, ""))
    except Exception:
        return url.strip()


def extraer_url(texto: str) -> Optional[str]:
    limpio = texto.strip()
    if not limpio:
        return None
    m = re.search(r"https?://\S+", limpio)
    if m:
        return m.group(0).strip("'\")>]")
    primero = limpio.split()[0]
    if "." not in primero:
        return None
    return "https://" + primero


def peso_legible(n: Optional[float]) -> str:
    if not n:
        return "—"
    valor = float(n)
    for unidad in ("B", "KB", "MB", "GB"):
        if valor < 1024 or unidad == "GB":
            return f"{valor:.0f} {unidad}" if unidad in ("B", "KB") else f"{valor:.1f} {unidad}"
        valor /= 1024


def tiempo_legible(segundos: Optional[float]) -> str:
    if segundos is None:
        return "—"
    s = int(segundos)
    h, resto = divmod(s, 3600)
    m, s = divmod(resto, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"



def parsear_tiempo_seg(texto: str) -> Optional[int]:
    """Convierte MM:SS o HH:MM:SS a segundos; devuelve None si es inválido."""
    if not texto:
        return None
    partes = texto.strip().split(":")
    if len(partes) not in (2, 3) or not all(p.isdigit() for p in partes):
        return None
    nums = [int(p) for p in partes]
    if len(nums) == 2:
        m, s = nums
        if s >= 60:
            return None
        return m * 60 + s
    h, m, s = nums
    if m >= 60 or s >= 60:
        return None
    return h * 3600 + m * 60 + s


def _tiempo_a_seg(texto: str) -> int:
    """Convierte 'HH:MM:SS' o 'MM:SS' (o 'SS') a segundos. Para uso interno del recorte."""
    partes = (texto or "").strip().split(":")
    if len(partes) == 3:
        return int(partes[0]) * 3600 + int(partes[1]) * 60 + int(partes[2])
    if len(partes) == 2:
        return int(partes[0]) * 60 + int(partes[1])
    if len(partes) == 1 and partes[0]:
        return int(partes[0])
    return 0


def normalizar_tiempo_str(texto: str) -> Optional[str]:
    seg = parsear_tiempo_seg(texto)
    if seg is None:
        return None
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

def clasificar_error(texto: str, por_defecto: str) -> str:
    t = texto.lower()
    reglas = [
        (("private video",), "Video privado"),
        (("members-only", "members only", "join this channel"), "Solo para miembros"),
        (("confirm your age", "age-restricted", "age restricted"), "Restringido por edad"),
        (("not a bot", "sign in to confirm"), "YouTube pide verificación"),
        (("not available in your country", "blocked it in your country", "geo restricted", "geo-restricted"), "Bloqueado en tu país"),
        (("will begin in", "premieres in", "live event will begin"), "Aún no se emite"),
        (("video unavailable", "has been removed", "no longer available", "this video is not available"), "Video no disponible"),
        (("ffmpeg is not installed", "ffmpeg not found", "ffprobe and ffmpeg not found"), "Falta ffmpeg"),
        (("unsupported url",), "Enlace no compatible"),
        (("is not a valid url", "invalid url", "unable to extract video id"), "Enlace roto"),
        (("403", "forbidden", "http error 403"), "Acceso bloqueado (403)"),
        (("404", "not found", "does not exist"), "El enlace no existe"),
        (("requested format is not available", "no video formats found"), "Formato no disponible"),
        (("getaddrinfo", "name resolution", "network is unreachable", "timed out", "urlopen error"), "Sin conexión"),
    ]
    for palabras, etiqueta in reglas:
        if any(p in t for p in palabras):
            return etiqueta
    return por_defecto


def _mejor_audio_tamano(formats: list[dict]) -> int:
    candidatos = [
        f.get("filesize") or f.get("filesize_approx") or 0
        for f in formats
        if f.get("vcodec") == "none" and f.get("acodec") != "none"
    ]
    return max(candidatos, default=0)


def construir_opciones_calidad(info: dict) -> list[dict]:
    formats = info.get("formats") or []
    audio_bytes = _mejor_audio_tamano(formats)

    alturas = sorted(
        {int(f["height"]) for f in formats if f.get("vcodec") != "none" and f.get("height")},
        reverse=True,
    )

    partes_def = info.get("requested_formats") or [info]
    bytes_def = sum((p.get("filesize") or p.get("filesize_approx") or 0) for p in partes_def)
    alto_def = info.get("height")

    opciones = [{
        "label": f"Por defecto ({alto_def}p)" if alto_def else "Por defecto (MP4)",
        "fmt_spec": FORMATO_DEFECTO,
        "merge_ext": "mp4",
        "solo_audio": False,
        "bytes": bytes_def,
        "short": f"{alto_def}p" if alto_def else "MP4",
    }]

    for h in alturas:
        if h < 360:
            continue
        nombre_h = "4K" if h >= 2160 else ("2K" if h >= 1440 else f"{h}p")
        vid_candidatos = [f for f in formats if f.get("vcodec") != "none" and int(f.get("height") or 0) == h]
        bytes_vid = max(((f.get("filesize") or f.get("filesize_approx") or 0) for f in vid_candidatos), default=0)
        tiene_audio = any(f.get("acodec") not in (None, "none") for f in vid_candidatos)
        total_est = bytes_vid if tiene_audio else (bytes_vid + audio_bytes if bytes_vid else 0)
        opciones.append({
            "label": f"{nombre_h} · MP4",
            "fmt_spec": f"bv*[height<={h}]+ba/b[height<={h}]",
            "merge_ext": "mp4",
            "solo_audio": False,
            "bytes": total_est,
            "short": nombre_h,
        })

    if any(f.get("acodec") != "none" for f in formats):
        opciones.extend([
            {
                "label": "Solo audio · M4A",
                "fmt_spec": "ba[ext=m4a]/ba",
                "merge_ext": None,
                "solo_audio": True,
                "bytes": audio_bytes,
                "short": "M4A",
            },
            {
                "label": "Solo audio · MP3",
                "fmt_spec": "ba/b",
                "merge_ext": "mp3",
                "solo_audio": True,
                "bytes": audio_bytes,
                "short": "MP3",
            },
        ])

    vistas = set()
    return [op for op in opciones if not (op["label"] in vistas or vistas.add(op["label"]))]


def _consultar_una_vez(url: str, ytdlp_path: Optional[str] = None) -> tuple[Optional[dict], Optional[str]]:
    try:
        # Se consulta con el mismo formato que se va a descargar, para que peso y calidad coincidan.
        # Si ese formato no existe para el video, se reintenta sin forzarlo.
        for extra in (["-f", FORMATO_DEFECTO], []):
            prog = programa_ytdlp(ytdlp_path)
            r = subprocess.run(
                [prog, "-J", "--no-playlist", *extra, url],
                capture_output=True, text=True, timeout=90, env=_entorno_para_programa(prog),
            )
            if r.returncode == 0 or "format" not in r.stderr.lower():
                break
    except subprocess.TimeoutExpired:
        return None, "Sin respuesta"
    except FileNotFoundError:
        return None, "yt-dlp no encontrado"
    except Exception:
        return None, "Error inesperado"

    if r.returncode != 0:
        return None, clasificar_error(r.stderr, "Enlace con problemas")
    try:
        info = json.loads(r.stdout)
        opciones = construir_opciones_calidad(info)
        base = opciones[0]
        return {
            "titulo": info.get("title") or "(sin título)",
            "duracion": tiempo_legible(info.get("duration")),
            "opciones": opciones,
            "opcion_activa": base,
            "bytes": base["bytes"],
            "peso": peso_legible(base["bytes"]),
        }, None
    except Exception:
        return None, "Respuesta ilegible"


# Errores que pueden ser pasajeros (red caída, servidor lento). Los demás (privado, borrado, etc.) no se reintentan.
ERRORES_TRANSITORIOS = {"Sin conexión", "Sin respuesta", "Enlace con problemas", "Error inesperado", "Respuesta ilegible"}


def consultar_info_completa(url: str, ytdlp_path: Optional[str] = None, intentos: int = 3) -> tuple[Optional[dict], Optional[str]]:
    """Consulta el video; si falla por algo pasajero reintenta (pausa de 1,5 s y luego 3 s)."""
    error = None
    for n in range(intentos):
        info, error = _consultar_una_vez(url, ytdlp_path)
        if info:
            return info, None
        if error not in ERRORES_TRANSITORIOS:
            break
        if n < intentos - 1:
            time.sleep(1.5 * (n + 1))
    return None, error


def _a_numero(texto: str) -> Optional[float]:
    try:
        return float(texto)
    except (TypeError, ValueError):
        return None


def leer_progreso(linea: str) -> Optional[tuple[float, Optional[float], Optional[float]]]:
    if not linea.startswith("[PROG]"):
        return None
    p = linea.split()[1:]
    p += ["NA"] * (4 - len(p))
    bajado = _a_numero(p[0])
    if bajado is None:
        return None
    return bajado, _a_numero(p[1]) or _a_numero(p[2]), _a_numero(p[3])


def ruta_sin_colision(destino: Path) -> Path:
    """Si ya existe un archivo con ese nombre, agrega fecha y hora antes de la extensión."""
    if not destino.exists():
        return destino
    sello = datetime.now().strftime("%Y%m%d_%H%M%S")
    candidata = destino.with_name(f"{destino.stem}_{sello}{destino.suffix}")
    n = 1
    while candidata.exists():
        candidata = destino.with_name(f"{destino.stem}_{sello}_{n}{destino.suffix}")
        n += 1
    return candidata


def _archivo_final(temporal: Path, pista: Optional[str]) -> Optional[Path]:
    """Encuentra el archivo terminado dentro de la carpeta temporal."""
    if pista and Path(pista).is_file() and Path(pista).parent == temporal:
        return Path(pista)
    candidatos = [
        p for p in temporal.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.suffix not in (".part", ".ytdl", ".temp")
    ]
    return max(candidatos, key=lambda p: p.stat().st_size, default=None)


def ejecutar_descarga(
    url: str,
    carpeta: Path,
    opcion: dict,
    total_bytes: int,
    al_progreso: Callable[[float, Optional[float]], None],
    al_proceso: Optional[Callable[[subprocess.Popen], None]] = None,
    ytdlp_path: Optional[str] = None,
    clip_start: Optional[str] = None,
    clip_end: Optional[str] = None,
) -> tuple[bool, Optional[str], Optional[str], bool]:
    """Descarga a una carpeta temporal oculta y al final mueve el archivo a su destino.
    Devuelve (ok, ruta_final, error, cancelado)."""
    fmt_spec = opcion.get("fmt_spec", FORMATO_DEFECTO)
    merge_ext = opcion.get("merge_ext", "mp4")
    solo_audio = opcion.get("solo_audio", False)
    carpeta = Path(carpeta)

    # Una carpeta temporal por video y formato: si se pausa, yt-dlp reanuda donde quedó.
    rango_tag = f"{clip_start or ''}-{clip_end or ''}" if (clip_start or clip_end) else ""
    clave = hashlib.sha256(f"{url}|{fmt_spec}|{rango_tag}".encode("utf-8")).hexdigest()[:12]
    temporal = carpeta / f".ytd_{clave}"
    try:
        temporal.mkdir(parents=True, exist_ok=True)
    except OSError:
        return False, None, "Carpeta de destino no disponible", False

    prog = programa_ytdlp(ytdlp_path)
    ffmpeg_actual = resolver_binario("ffmpeg") or FFMPEG_BIN
    comando = [
        prog,
        "-f", fmt_spec,
        "-P", str(temporal),
        "--no-playlist",
        "--newline",
        "--progress-template",
        "download:[PROG] %(progress.downloaded_bytes)s %(progress.total_bytes)s "
        "%(progress.total_bytes_estimate)s %(progress.eta)s",
    ]
    if solo_audio:
        comando.append("-x")
        if merge_ext:
            comando.extend(["--audio-format", merge_ext])
    elif merge_ext:
        comando.extend(["--merge-output-format", merge_ext])
    if ffmpeg_actual and Path(ffmpeg_actual).exists():
        comando.extend(["--ffmpeg-location", str(Path(ffmpeg_actual).parent)])
    # [FIX clip] Ya no usamos el flag de recorte de yt-dlp: causaba
    # SSL cert verify failed con ffmpeg compilado con OpenSSL (sin CA bundle,
    # osxexperts.net). El recorte se hace local despues de descargar.
    comando.append(url)

    try:
        proc = subprocess.Popen(
            comando, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=_entorno_para_programa(prog),
        )
    except Exception:
        return False, None, "yt-dlp no encontrado", False
    if al_proceso:
        al_proceso(proc)

    ruta = destino = None
    base = ultimo = t_ultimo = 0.0
    lineas: deque[str] = deque(maxlen=50)

    for linea in proc.stdout:
        linea = linea.strip()
        datos_prog = leer_progreso(linea)
        if datos_prog:
            bajado, total, eta = datos_prog
            if bajado < ultimo:          # empezó otra descarga (el audio, después del video)
                base += ultimo
            ultimo = bajado
            if total_bytes:
                fraccion = (base + bajado) / total_bytes
            elif total:
                fraccion = bajado / total
            else:
                continue
            ahora = time.time()
            if ahora - t_ultimo >= 0.25:  # no saturar la ventana con avisos
                t_ultimo = ahora
                al_progreso(max(0.0, min(fraccion, 0.99)), eta)
            continue

        lineas.append(linea)
        m = re.search(r'Merging formats into "(.+)"', linea)
        if m:
            ruta = m.group(1)
            continue
        m = (
            re.match(r"\[download\] Destination: (.+)", linea)
            or re.match(r"\[download\] (.+) has already been downloaded", linea)
            or re.match(r"\[ExtractAudio\] Destination: (.+)", linea)
        )
        if m:
            destino = m.group(1)

    proc.wait()
    if proc.returncode in (-15, -9):
        return False, None, "Cancelado", True   # la carpeta temporal queda para poder reanudar
    if proc.returncode != 0:
        _limpiar_temporal_si_vacio(temporal)
        extracto = "\n".join(lineas)
        etiqueta = clasificar_error(extracto, "Falló la descarga")[:60]
        return False, None, etiqueta, False

    origen = _archivo_final(temporal, ruta or destino)
    if origen is None:
        return False, None, "No se encontró el archivo descargado", False
    final = ruta_sin_colision(carpeta / origen.name)
    try:
        shutil.move(str(origen), str(final))
        shutil.rmtree(temporal, ignore_errors=True)
    except OSError as exc:
        return False, None, f"No se pudo guardar el archivo: {exc}", False

    # [FIX clip] Si hay In/Out, recortar local con ffmpeg (sin HTTPS, sin SSL).
    # Antes usabamos el flag de yt-dlp que causaba SSL cert verify failed
    # con ffmpeg compilado con OpenSSL (osxexperts.net). Recorte local con
    # -c copy es rapido y no requiere TLS.
    if clip_start or clip_end:
        ffmpeg_bin = resolver_binario("ffmpeg") or FFMPEG_BIN
        if not (ffmpeg_bin and Path(ffmpeg_bin).exists()):
            final.unlink(missing_ok=True)
            return False, None, "Falta ffmpeg para recortar", False
        recortado = final.with_suffix(final.suffix + ".clip.mp4")
        # [FIX clip] -ss ANTES de -i (fast seek al keyframe anterior) + -c copy:
        #   - Evita el bug de "video vacio al inicio" (frames P/B dependientes
        #     del keyframe anterior que no se pueden copiar directo).
        #   - El corte cae en el keyframe mas cercano (~1-2s de aproximacion).
        #   - -t (duracion de salida) en vez de -to (absoluto): predecible con -ss before -i.
        cmd_clip = [ffmpeg_bin, "-y"]
        if clip_start:
            cmd_clip.extend(["-ss", clip_start])
        cmd_clip.extend(["-i", str(final)])
        if clip_end:
            ini_seg = _tiempo_a_seg(clip_start) if clip_start else 0
            fin_seg = _tiempo_a_seg(clip_end)
            dur_seg = max(0, fin_seg - ini_seg)
            if dur_seg > 0:
                cmd_clip.extend(["-t", str(dur_seg)])
        cmd_clip.extend(["-c", "copy", str(recortado)])
        try:
            rc = subprocess.run(cmd_clip, capture_output=True, timeout=300)
            if rc.returncode != 0:
                recortado.unlink(missing_ok=True)
                final.unlink(missing_ok=True)
                return False, None, "No se pudo recortar (ffmpeg fallo)", False
            final.unlink(missing_ok=True)
            recortado.rename(final)
        except Exception:
            recortado.unlink(missing_ok=True)
            final.unlink(missing_ok=True)
            return False, None, "No se pudo recortar", False

    return True, str(final), None, False
