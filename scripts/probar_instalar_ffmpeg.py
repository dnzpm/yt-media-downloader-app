#!/usr/bin/env python3
"""Prueba segura: instala ffmpeg en una carpeta TEMPORAL (no toca tu instalación real).

Uso (desde la carpeta del repo, con el .venv activo):
    python scripts/probar_instalar_ffmpeg.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import deps_manager as dm

with tempfile.TemporaryDirectory(prefix="ytd_prueba_") as td:
    base = Path(td)
    # Redirige TODO lo que escribe el instalador a la carpeta temporal
    dm.APP_SUPPORT_DIR = base
    dm.BIN_DIR = base / "bin"
    dm.DEPS_STATE_FILE = base / "deps_state.json"

    print("Arquitectura detectada:", "Apple Silicon (arm64)" if dm._arch_is_arm64() else "Intel (x86_64)")
    ok, msg = dm.instalar_ffmpeg(on_progress=lambda m, f: print(f"  {int(f*100):3d}%  {m}"))
    print("\nResultado:", "OK" if ok else "FALLÓ", "-", msg)
    if ok:
        ff = dm.BIN_DIR / "ffmpeg"
        r = subprocess.run([str(ff), "-version"], capture_output=True, text=True, timeout=30)
        print("ffmpeg dice:", (r.stdout.splitlines() or ["(sin salida)"])[0])
        print("¿Es ejecutable?", ff.is_file())
    # Prueba de seguridad: con un hash falso debe RECHAZAR
    dm.FFMPEG_SHA256_BY_ARCH["arm64" if dm._arch_is_arm64() else "x86_64"] = "0" * 64
    ok2, msg2 = dm.instalar_ffmpeg()
    print("\nPrueba con hash falso (debe fallar):", "FALLÓ como se esperaba ✔" if not ok2 else "¡INSTALÓ! ✘ revisar", "-", msg2)
