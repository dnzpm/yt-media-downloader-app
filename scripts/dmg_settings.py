# Configuración del DMG para dmgbuild (se usa desde scripts/build_dmg.sh).
# Las posiciones son el CENTRO de cada ícono, medidas sobre assets/dmg/background.png (600 x 466).
import os

repo = defines["repo"]  # noqa: F821  (lo pasa build_dmg.sh con -D repo=...)

format = "UDZO"
filesystem = "HFS+"

files = [
    os.path.join(repo, "dist", "YT-MEDIA-DOWNLOADER.app"),
    os.path.join(repo, "dist", "dmg-extra", "LICENSE"),
    os.path.join(repo, "dist", "dmg-extra", "README.txt"),
]
symlinks = {"Applications": "/Applications"}

background = os.path.join(repo, "assets", "dmg", "background.png")

# Ventana: esquina (x, y) y tamaño del área de contenido = tamaño del fondo
window_rect = ((200, 120), (600, 466))
default_view = "icon-view"
show_status_bar = False
show_tab_view = False
show_toolbar = False
show_pathbar = False
show_sidebar = False

arrange_by = None
icon_size = 128
text_size = 13

icon_locations = {
    "YT-MEDIA-DOWNLOADER.app": (150, 135),
    "Applications": (420, 135),
    "LICENSE": (222, 355),
    "README.txt": (357, 355),
}
