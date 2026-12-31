#!/usr/bin/env python3
"""
Gestor de dependencias y actualizaciones para YT-MEDIA-DOWNLOADER (macOS).
- Instala/verifica yt-dlp y ffmpeg bajo demanda en ~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin
- Revisa releases de yt-dlp en GitHub con caché / ETag / cooldown
- Mantiene respaldo (.bak) sin destruirlo en rollback y limpia cuarentena en macOS
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import ssl
import subprocess
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

APP_SUPPORT_DIR = Path.home() / "Library" / "Application Support" / "YT-MEDIA-DOWNLOADER"
BIN_DIR = APP_SUPPORT_DIR / "bin"
DEPS_STATE_FILE = APP_SUPPORT_DIR / "deps_state.json"

from version import APP_VERSION

UA = f"YT-MEDIA-DOWNLOADER/{APP_VERSION}"

# [FIX certifi] Contexto HTTPS con CA bundle embebido (certifi).
# Sin esto, urllib en una Mac sin Python instalado falla con
# CERTIFICATE_VERIFY_FAILED y nunca puede descargar yt-dlp ni ffmpeg.
def _crear_contexto_ssl():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


SSL_CTX = _crear_contexto_ssl()

YTDLP_RELEASE_API = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
YTDLP_REPO_HEAD_API = "https://api.github.com/repos/yt-dlp/yt-dlp/commits?per_page=1"

# ffmpeg 9.1 (release estática) de Martin Riedl: https://ffmpeg.martin-riedl.de
# Cada URL está atada a un hash: si cambias la versión, cambia también el hash.
FFMPEG_ARM64_URL = "https://ffmpeg.martin-riedl.de/download/macos/arm64/1795207104_9.1/ffmpeg.zip"
FFMPEG_X64_URL = "https://ffmpeg.martin-riedl.de/download/macos/amd64/1795212433_9.1/ffmpeg.zip"
FFMPEG_SHA256_BY_ARCH: dict[str, str] = {
    "arm64": "1f66e9a690a7f1c9e60b012379f8869c11818d1797f45b21dbb2f2564ba61ae1",
    "x86_64": "35b3d82cccc2c1d644d49d15f5e57eb913a08ef68f798042c90eecec62c51f1e",
}

ProgressCB = Optional[Callable[[str, float], None]]


@dataclass
class DepStatus:
    ytdlp_path: Optional[str]
    ffmpeg_path: Optional[str]
    ytdlp_version: Optional[str]
    latest_ytdlp_version: Optional[str]
    needs_ytdlp: bool
    needs_ffmpeg: bool
    update_available: bool
    last_checked: float


def _arch_is_arm64() -> bool:
    return platform.machine().lower() in ("arm64", "aarch64")


def leer_estado_deps() -> dict:
    try:
        if DEPS_STATE_FILE.exists():
            data = json.loads(DEPS_STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def guardar_estado_deps(updates: dict) -> None:
    try:
        APP_SUPPORT_DIR.mkdir(parents=True, exist_ok=True)
        data = leer_estado_deps()
        data.update(updates)
        tmp = DEPS_STATE_FILE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(DEPS_STATE_FILE)
    except Exception:
        pass


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 256), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def _marcar_ejecutable(path: Path) -> None:
    mode = path.stat().st_mode | 0o755
    os.chmod(path, mode)


def _limpiar_cuarentena_macos(path: Path) -> None:
    if platform.system() != "Darwin":
        return
    try:
        subprocess.run(
            ["xattr", "-dr", "com.apple.quarantine", str(path)],
            capture_output=True,
            timeout=15,
            check=False,
        )
    except Exception:
        pass


def _respaldar_binario(destino: Path) -> None:
    if destino.is_file():
        bak = destino.with_suffix(destino.suffix + ".bak")
        try:
            shutil.copy2(destino, bak)
        except Exception:
            pass


def _http_get_json(url: str, etag: Optional[str] = None, timeout: int = 20) -> tuple[int, Optional[dict], Optional[str]]:
    headers = {
        "User-Agent": UA,
        "Accept": "application/vnd.github+json",
    }
    if etag:
        headers["If-None-Match"] = etag
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
            new_etag = resp.headers.get("ETag")
            payload = json.loads(resp.read().decode("utf-8"))
            return resp.status, payload, new_etag
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            return 304, None, etag
        raise


def _descargar_archivo(url: str, destino: Path, on_progress: ProgressCB = None, timeout: int = 180) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    tmp = destino.with_suffix(destino.suffix + ".part")

    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp, tmp.open("wb") as out:
        total = int(resp.headers.get("Content-Length") or 0)
        leido = 0
        while True:
            chunk = resp.read(1024 * 128)
            if not chunk:
                break
            out.write(chunk)
            leido += len(chunk)
            if on_progress and total > 0:
                on_progress(f"Descargando {destino.name}…", min(0.95, leido / total))

    tmp.replace(destino)


def obtener_release_ytdlp(use_cache: bool = True) -> dict:
    estado = leer_estado_deps()
    cached_release = estado.get("ytdlp_release") if use_cache else None
    etag = estado.get("ytdlp_etag") if use_cache else None

    status, data, new_etag = _http_get_json(YTDLP_RELEASE_API, etag=etag, timeout=20)
    if status == 304 and isinstance(cached_release, dict):
        return cached_release

    if not isinstance(data, dict):
        raise RuntimeError("Respuesta inválida de GitHub Releases")

    tag = data.get("tag_name")
    assets = data.get("assets") or []

    asset_url = None
    sums_url = None
    for a in assets:
        name = a.get("name", "")
        if name == "yt-dlp_macos":
            asset_url = a.get("browser_download_url")
        elif name == "SHA2-256SUMS":
            sums_url = a.get("browser_download_url")

    expected_sha = None
    if asset_url and sums_url:
        try:
            sreq = urllib.request.Request(sums_url, headers={"User-Agent": UA})
            sums_txt = urllib.request.urlopen(sreq, timeout=20, context=SSL_CTX).read().decode("utf-8", errors="replace")
            for line in sums_txt.splitlines():
                parts = line.strip().split()
                if len(parts) >= 2 and parts[-1].endswith("yt-dlp_macos"):
                    expected_sha = parts[0].lower()
                    break
        except Exception:
            expected_sha = None

    release_info = {
        "tag": tag,
        "asset_url": asset_url,
        "expected_sha": expected_sha,
        "published_at": data.get("published_at"),
    }
    guardar_estado_deps({
        "ytdlp_etag": new_etag or etag,
        "ytdlp_release": release_info,
        "latest_ytdlp_version": tag,
    })
    return release_info


def revisar_actividad_repo() -> Optional[str]:
    try:
        _, data, _ = _http_get_json(YTDLP_REPO_HEAD_API, timeout=12)
        if isinstance(data, list) and data:
            sha = str(data[0].get("sha") or "")[:7]
            guardar_estado_deps({"last_repo_commit": sha})
            return sha or None
    except Exception:
        return None
    return None


def comprobar_actualizacion_ytdlp(
    intervalo_seg: int = 48 * 3600,
    forzar: bool = False,
    incluir_diagnostico_repo: bool = False,
    ytdlp_path: Optional[str] = None,
) -> dict:
    estado = leer_estado_deps()
    ahora = time.time()
    last_checked = float(estado.get("last_checked") or 0.0)
    current_ver = leer_version_ytdlp_local(ytdlp_path) or estado.get("ytdlp_version")

    if not forzar and last_checked > 0 and (ahora - last_checked) < intervalo_seg:
        latest_ver = estado.get("latest_ytdlp_version") or current_ver
        return {
            "ok": True,
            "cached": True,
            "current_version": current_ver,
            "latest_version": latest_ver,
            "update_available": _es_version_mas_nueva(latest_ver, current_ver),
            "last_checked": last_checked,
        }

    try:
        rel = obtener_release_ytdlp(use_cache=not forzar)
        latest_ver = rel.get("tag")
        repo_sha = revisar_actividad_repo() if incluir_diagnostico_repo else estado.get("last_repo_commit")
        guardar_estado_deps({"last_checked": ahora})
        return {
            "ok": True,
            "cached": False,
            "current_version": current_ver,
            "latest_version": latest_ver,
            "update_available": _es_version_mas_nueva(latest_ver, current_ver),
            "repo_commit": repo_sha,
            "last_checked": ahora,
        }
    except Exception as exc:
        repo_sha = revisar_actividad_repo() if incluir_diagnostico_repo else estado.get("last_repo_commit")
        return {
            "ok": False,
            "error": str(exc),
            "current_version": current_ver,
            "latest_version": estado.get("latest_ytdlp_version"),
            "update_available": False,
            "repo_commit": repo_sha,
            "last_checked": last_checked,
        }


def instalar_o_actualizar_ytdlp(on_progress: ProgressCB = None, force: bool = False) -> tuple[bool, str]:
    try:
        rel = obtener_release_ytdlp(use_cache=False)
        tag = rel.get("tag")
        asset_url = rel.get("asset_url")
        expected_sha = rel.get("expected_sha")
        if not asset_url:
            return False, "No se encontró el binario yt-dlp_macos en el release."

        if not expected_sha:
            return False, (
                "No se pudo obtener el SHA-256 oficial (SHA2-256SUMS). "
                "Se cancela la instalación por seguridad. "
                "Reintentá en unos minutos."
            )

        estado = leer_estado_deps()
        destino = BIN_DIR / "yt-dlp"
        if not force and destino.is_file() and estado.get("ytdlp_version") == tag:
            return True, f"yt-dlp ya está actualizado ({tag})."

        if on_progress:
            on_progress(f"Descargando yt-dlp {tag or ''}…", 0.1)

        with tempfile.TemporaryDirectory(prefix="ytd_bin_") as td:
            descarga = Path(td) / "yt-dlp_macos"
            _descargar_archivo(asset_url, descarga, on_progress=on_progress)

            if expected_sha and _sha256_file(descarga) != expected_sha:
                return False, "La verificación SHA-256 de yt-dlp falló."

            BIN_DIR.mkdir(parents=True, exist_ok=True)
            _respaldar_binario(destino)
            tmp_final = BIN_DIR / ".yt-dlp.new"
            shutil.copy2(descarga, tmp_final)
            _marcar_ejecutable(tmp_final)
            tmp_final.replace(destino)
            _limpiar_cuarentena_macos(destino)

            # [FIX A.4] Verificar que el nuevo yt-dlp arranca.
            # Si no funciona, restaurar el respaldo .bak automáticamente.
            if not _ytdlp_funciona(str(destino), timeout=60):
                bak = destino.with_suffix(destino.suffix + ".bak")
                if bak.is_file():
                    shutil.copy2(bak, destino)
                    _marcar_ejecutable(destino)
                    return False, "La versión nueva de yt-dlp no arrancó. Se restauró la anterior."
                destino.unlink(missing_ok=True)
                return False, "La versión descargada de yt-dlp no arrancó y no había respaldo."

        guardar_estado_deps({
            "ytdlp_version": tag,
            "latest_ytdlp_version": tag,
            "last_checked": time.time(),
        })
        if on_progress:
            on_progress("yt-dlp listo.", 1.0)
        return True, f"yt-dlp instalado/actualizado ({tag})."
    except Exception as exc:
        return False, f"No se pudo actualizar yt-dlp: {exc}"


def restaurar_respaldo_ytdlp() -> tuple[bool, str]:
    destino = BIN_DIR / "yt-dlp"
    bak = BIN_DIR / "yt-dlp.bak"
    if not bak.is_file():
        return False, "No hay respaldo previo de yt-dlp."
    try:
        prev_bak = BIN_DIR / "yt-dlp.bak.prev"
        if destino.is_file():
            shutil.copy2(destino, prev_bak)
        tmp_dst = BIN_DIR / ".yt-dlp.restore"
        shutil.copy2(bak, tmp_dst)
        _marcar_ejecutable(tmp_dst)
        tmp_dst.replace(destino)
        _limpiar_cuarentena_macos(destino)
        ver_restaurada = leer_version_ytdlp_local(str(destino))
        if ver_restaurada:
            guardar_estado_deps({"ytdlp_version": ver_restaurada})
        return True, "Se restauró el respaldo anterior de yt-dlp (respaldo conservado)."
    except Exception as exc:
        return False, f"No se pudo restaurar el respaldo: {exc}"


def _ruta_dentro_de_base(base_dir: Path, target_path: Path) -> bool:
    base = base_dir.resolve()
    resolved = target_path.resolve()
    return resolved == base or base in resolved.parents


def _extraer_zip_seguro(zf: zipfile.ZipFile, dest_dir: Path) -> None:
    for info in zf.infolist():
        raw_name = info.filename.replace("\\", "/")
        if raw_name.startswith("/") or (len(raw_name) >= 2 and raw_name[1] == ":"):
            raise ValueError(f"Ruta ZIP absoluta bloqueada: {info.filename}")
        target = dest_dir / raw_name
        if not _ruta_dentro_de_base(dest_dir, target):
            raise ValueError(f"Entrada ZIP insegura bloqueada: {info.filename}")
        # Rechaza symlinks en entradas ZIP (Unix mode 0o120000)
        if ((info.external_attr >> 16) & 0o170000) == 0o120000:
            raise ValueError(f"Enlace simbólico en ZIP bloqueado: {info.filename}")
        zf.extract(info, path=dest_dir)


def _extraer_tar_seguro(tf: tarfile.TarFile, dest_dir: Path) -> None:
    for member in tf.getmembers():
        if member.issym() or member.islnk():
            raise ValueError(f"Enlace en TAR bloqueado: {member.name}")
        target = dest_dir / member.name
        if not _ruta_dentro_de_base(dest_dir, target):
            raise ValueError(f"Entrada TAR insegura bloqueada: {member.name}")
    tf.extractall(dest_dir, filter="data")


def instalar_ffmpeg(on_progress: ProgressCB = None) -> tuple[bool, str]:
    try:
        url = FFMPEG_ARM64_URL if _arch_is_arm64() else FFMPEG_X64_URL
        arch_key = "arm64" if _arch_is_arm64() else "x86_64"
        expected_ff_sha = (FFMPEG_SHA256_BY_ARCH.get(arch_key) or "").strip().lower()
        if not expected_ff_sha:
            return False, (
                "ffmpeg: falta el hash SHA-256 fijado en la app. "
                "Instalación cancelada por seguridad."
            )
        with tempfile.TemporaryDirectory(prefix="ytd_ffmpeg_") as td:
            td_path = Path(td)
            archivo = td_path / ("ffmpeg.zip" if url.endswith(".zip") else "ffmpeg.tar.xz")
            _descargar_archivo(url, archivo, on_progress=on_progress, timeout=240)
            if _sha256_file(archivo) != expected_ff_sha:
                return False, "La verificación SHA-256 de ffmpeg falló."

            extract_dir = td_path / "extracted"
            extract_dir.mkdir(parents=True, exist_ok=True)
            if archivo.suffix == ".zip":
                with zipfile.ZipFile(archivo, "r") as zf:
                    _extraer_zip_seguro(zf, extract_dir)
            else:
                with tarfile.open(archivo, "r:*") as tf:
                    _extraer_tar_seguro(tf, extract_dir)

            encontrado = None
            for p in extract_dir.rglob("*"):
                if p.is_file() and p.name in ("ffmpeg", "ffprobe"):
                    BIN_DIR.mkdir(parents=True, exist_ok=True)
                    destino = BIN_DIR / p.name
                    _respaldar_binario(destino)
                    tmp_dst = BIN_DIR / f".{p.name}.new"
                    shutil.copy2(p, tmp_dst)
                    _marcar_ejecutable(tmp_dst)
                    tmp_dst.replace(destino)
                    _limpiar_cuarentena_macos(destino)
                    if p.name == "ffmpeg":
                        encontrado = destino

            if not encontrado:
                return False, "No se encontró el binario ffmpeg dentro del paquete."

        guardar_estado_deps({"ffmpeg_installed_at": time.time()})
        if on_progress:
            on_progress("ffmpeg listo.", 1.0)
        return True, "ffmpeg instalado correctamente."
    except Exception as exc:
        return False, f"No se pudo instalar ffmpeg: {exc}"


def leer_version_ytdlp_local(ytdlp_path: Optional[str]) -> Optional[str]:
    if not ytdlp_path:
        return None
    try:
        r = subprocess.run(
            [ytdlp_path, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,   # [FIX A.3] 8 -> 30: yt-dlp_macos tarda >8s la primera vez
        )
        if r.returncode == 0:
            ver = (r.stdout or "").strip().splitlines()
            if ver:
                return ver[0].strip()
    except Exception:
        pass
    return None



def _ytdlp_funciona(ytdlp_path: Optional[str], timeout: int = 30) -> bool:
    if not ytdlp_path:
        return False
    try:
        r = subprocess.run([ytdlp_path, "--version"], capture_output=True, timeout=timeout)
        return r.returncode == 0 and bool((r.stdout or b"").strip())
    except Exception:
        return False


def _parsear_version_tag(ver: Optional[str]) -> tuple[int, ...]:
    if not ver:
        return ()
    partes = [int(x) for x in str(ver).strip().split(".") if x.isdigit()]
    return tuple(partes)


def _es_version_mas_nueva(latest_ver: Optional[str], current_ver: Optional[str]) -> bool:
    if not latest_ver or not current_ver:
        return False
    t_latest = _parsear_version_tag(latest_ver)
    t_current = _parsear_version_tag(current_ver)
    if t_latest and t_current:
        return t_latest > t_current
    return latest_ver.strip() != current_ver.strip()


SINTOMAS_CORE_YT_DLP = {
    "Acceso bloqueado (403)",
    "YouTube pide verificación",
    "Formato no disponible",
    "Enlace con problemas",
}


def registrar_sintoma_fallo(error: Optional[str], url: Optional[str] = None) -> dict:
    err = (error or "").strip()
    if not err:
        return leer_estado_deps()
    estado = leer_estado_deps()
    # Solo cuentan los errores que apuntan al motor (yt-dlp). Un corte de internet
    # o una carpeta sin permisos no significan que yt-dlp esté desactualizado.
    if err not in SINTOMAS_CORE_YT_DLP:
        return estado
    # El mismo link fallando otra vez es un solo problema, no un patrón.
    url_corta = (url or "")[:200]
    if url_corta and url_corta == (estado.get("last_error_url") or "") and err == (estado.get("last_error") or ""):
        return estado
    cuenta = int(estado.get("failure_streak") or 0) + 1
    es_sintoma_core = True
    actualizacion = {
        "last_error": err[:120],
        "last_error_url": (url or "")[:200],
        "last_error_at": time.time(),
        "failure_streak": cuenta,
        "core_suspect": bool(es_sintoma_core and cuenta >= 2),
    }
    guardar_estado_deps(actualizacion)
    estado.update(actualizacion)
    return estado


def limpiar_sintomas_fallo() -> None:
    guardar_estado_deps({
        "failure_streak": 0,
        "core_suspect": False,
        "last_error": None,
        "last_error_at": None,
    })


def debe_forzar_revision_por_fallos(min_cooldown_seg: int = 3600) -> bool:
    estado = leer_estado_deps()
    if not estado.get("core_suspect"):
        return False
    ahora = time.time()
    last_checked = float(estado.get("last_checked") or 0.0)
    return (ahora - last_checked) >= min_cooldown_seg


def obtener_estado_dependencias(ytdlp_path: Optional[str], ffmpeg_path: Optional[str]) -> DepStatus:
    estado = leer_estado_deps()
    ver_local = leer_version_ytdlp_local(ytdlp_path)
    current_ver = ver_local or estado.get("ytdlp_version")
    latest_ver = estado.get("latest_ytdlp_version")
    ytdlp_ok = bool(ver_local) if ytdlp_path else False
    return DepStatus(
        ytdlp_path=ytdlp_path,
        ffmpeg_path=ffmpeg_path,
        ytdlp_version=current_ver,
        latest_ytdlp_version=latest_ver,
        needs_ytdlp=not ytdlp_ok,
        needs_ffmpeg=not bool(ffmpeg_path),
        update_available=_es_version_mas_nueva(latest_ver, current_ver),
        last_checked=float(estado.get("last_checked") or 0.0),
    )
