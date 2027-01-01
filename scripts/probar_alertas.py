#!/usr/bin/env python3
"""Muestra cuatro alertas de la app, una tras otra, y anota cómo quedaron armadas.

Sirve para revisar que el ícono y los textos salgan centrados sin abrir la app:
    python scripts/probar_alertas.py
"""
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app  # noqa: E402
from AppKit import NSApplication  # noqa: E402
from PyObjCTools import AppHelper  # noqa: E402


def describir(vista, nivel=0):
    f = vista.frame()
    print(f"{'  ' * nivel}{vista.className()} x={f.origin.x:.0f} y={f.origin.y:.0f} "
          f"ancho={f.size.width:.0f} alto={f.size.height:.0f}")
    if nivel < 6:
        for h in vista.subviews():
            describir(h, nivel + 1)


_centrar = app._centrar_alerta


def centrar_y_describir(alert):
    _centrar(alert)
    alert.window().contentView().layoutSubtreeIfNeeded()
    describir(alert.window().contentView())
    print("-" * 40)


app._centrar_alerta = centrar_y_describir


def main():
    lg = app._idioma_efectivo()
    app._confirmar_enlace_no_youtube("https://github.com/dnzpm/yt-media-downloader-app")
    app._alerta_nativa(app._tr("batch_title", lang=lg, count=11), app._tr("batch_msg", lang=lg),
                       [app._tr("btn_cancel", lang=lg), app._tr("btn_accept", lang=lg)], default_idx=1)
    app._alerta_nativa(app._tr("delete_title", lang=lg), app._tr("delete_msg", lang=lg, count=1),
                       [app._tr("btn_cancel", lang=lg), app._tr("btn_delete", lang=lg)])
    app._mostrar_dialogo_macos(app._tr("legal_title", lang=app._idioma_efectivo()), app.LEGAL_TEXT)
    AppHelper.callAfter(AppHelper.stopEventLoop)


NSApplication.sharedApplication().setActivationPolicy_(0)
threading.Thread(target=main, daemon=True).start()
AppHelper.runEventLoop()
