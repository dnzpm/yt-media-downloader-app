#!/usr/bin/env bash
# Arma la app con PyInstaller y la empaqueta en un DMG con el diseño que tú acomodaste en Finder.
#
#   ./scripts/build_dmg.sh --diseno    1) arma un DMG de prueba, lo abre y deja el fondo puesto: tú acomodas los íconos
#   ./scripts/build_dmg.sh --guardar   2) guarda ese diseño en assets/dmg/template/.DS_Store
#   ./scripts/build_dmg.sh             3) DMG final (con el diseño guardado). Es el que se usa cada vez.
#
# Se usa con el .venv activo. La versión sale de version.py.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_DIR}"

MODE="${1:-final}"
VERSION="$(python3 -c "import version; print(version.APP_VERSION)")"
VOL_NAME="YT-MEDIA-DOWNLOADER"          # nombre fijo: así el diseño guardado sirve para todas las versiones
MOUNT="/Volumes/${VOL_NAME}"
STAGE="${REPO_DIR}/dist/dmg-stage"
RW="${REPO_DIR}/dist/YT-MEDIA-DOWNLOADER-${VERSION}-rw.dmg"
OUT="${REPO_DIR}/dist/YT-MEDIA-DOWNLOADER-${VERSION}.dmg"
BG_SRC="${REPO_DIR}/assets/dmg/background.png"
TEMPLATE_DS="${REPO_DIR}/assets/dmg/template/.DS_Store"

construir_app() {
  echo "==> Construyendo la app (PyInstaller) · versión ${VERSION}"
  rm -rf build dist/YT-MEDIA-DOWNLOADER dist/YT-MEDIA-DOWNLOADER.app
  python3 -m PyInstaller --noconfirm YT-MEDIA-DOWNLOADER.spec
  [ -d "dist/YT-MEDIA-DOWNLOADER.app" ] || { echo "ERROR: no se generó dist/YT-MEDIA-DOWNLOADER.app" >&2; exit 1; }
}

desmontar() {
  hdiutil detach "${MOUNT}" >/dev/null 2>&1 || { sleep 2; hdiutil detach "${MOUNT}" -force >/dev/null 2>&1 || true; }
}

preparar_y_montar() {
  desmontar
  rm -rf "${STAGE}" "${RW}"
  mkdir -p "${STAGE}"
  cp -R "${REPO_DIR}/dist/YT-MEDIA-DOWNLOADER.app" "${STAGE}/"
  ln -s /Applications "${STAGE}/Applications"
  cp -f "${REPO_DIR}/LICENSE" "${STAGE}/LICENSE.txt"
  cp -f "${REPO_DIR}/README.md" "${STAGE}/README.txt"
  mkdir -p "${STAGE}/.background"
  cp -f "${BG_SRC}" "${STAGE}/.background/background.png"
  chflags hidden "${STAGE}/.background"
  local size_mb=$(( $(du -sm "${STAGE}" | awk '{print $1}') + 50 ))
  hdiutil create -volname "${VOL_NAME}" -srcfolder "${STAGE}" -fs HFS+ -size "${size_mb}m" -ov -format UDRW "${RW}" >/dev/null
  hdiutil attach "${RW}" -readwrite -noverify -noautoopen -mountpoint "${MOUNT}" >/dev/null
}

case "${MODE}" in
  --diseno)
    [ -d "dist/YT-MEDIA-DOWNLOADER.app" ] || construir_app
    preparar_y_montar
    # Intento de dejar fondo y posiciones aproximadas; los ajustes finos los haces tú
    osascript <<APPLESCRIPT || echo "(no se pudo aplicar el fondo automáticamente; hazlo a mano, ver instrucciones)"
tell application "Finder"
  tell disk "${VOL_NAME}"
    open
    set current view of container window to icon view
    set toolbar visible of container window to false
    set statusbar visible of container window to false
    set bounds of container window to {200, 120, 800, 608}
    set opts to the icon view options of container window
    set arrangement of opts to not arranged
    set icon size of opts to 128
    set background picture of opts to file ".background:background.png"
    set position of item "YT-MEDIA-DOWNLOADER.app" of container window to {150, 135}
    set position of item "Applications" of container window to {420, 135}
    set position of item "LICENSE.txt" of container window to {222, 355}
    set position of item "README.txt" of container window to {357, 355}
    update without registering applications
  end tell
end tell
APPLESCRIPT
    cat <<TXT

============================================================
 Se abrió la ventana del DMG de prueba. Ahora acomódala TÚ:
   1) Menú Visualización > Ocultar barra de ruta (si se ve la barra gris de abajo)
   2) Arrastra los íconos a su lugar (Tip: Visualización > Mostrar opciones de visualización)
   3) Estira la ventana desde la esquina hasta que el fondo calce justo
   4) Cierra la ventana del DMG (botón rojo)
 Cuando esté lista, corre:   ./scripts/build_dmg.sh --guardar
============================================================
TXT
    ;;

  --guardar)
    [ -d "${MOUNT}" ] || { echo "ERROR: no hay un DMG de prueba abierto. Corre primero: ./scripts/build_dmg.sh --diseno" >&2; exit 1; }
    osascript -e 'tell application "Finder" to close every window' 2>/dev/null || true
    sync; sleep 2; sync
    [ -f "${MOUNT}/.DS_Store" ] || { echo "ERROR: Finder aún no guardó el diseño. Cierra la ventana del DMG y vuelve a correr --guardar." >&2; exit 1; }
    mkdir -p "$(dirname "${TEMPLATE_DS}")"
    cp -f "${MOUNT}/.DS_Store" "${TEMPLATE_DS}"
    desmontar
    rm -rf "${STAGE}" "${RW}"
    echo "Diseño guardado en: ${TEMPLATE_DS}"
    echo "Ahora corre el DMG final:   ./scripts/build_dmg.sh"
    ;;

  final)
    [ -f "${TEMPLATE_DS}" ] || { echo "Falta el diseño del DMG. Primero corre: ./scripts/build_dmg.sh --diseno" >&2; exit 1; }
    construir_app
    echo "==> Armando el DMG con el diseño guardado"
    preparar_y_montar
    cp -f "${TEMPLATE_DS}" "${MOUNT}/.DS_Store"
    sync; sleep 1
    desmontar
    rm -f "${OUT}"
    hdiutil convert "${RW}" -format UDZO -imagekey zlib-level=9 -o "${OUT}"
    hdiutil verify "${OUT}"
    ( cd dist && shasum -a 256 "$(basename "${OUT}")" > SHA256SUMS.txt )
    rm -rf "${STAGE}" "${RW}"
    echo
    echo "Listo: ${OUT}"
    cat dist/SHA256SUMS.txt
    echo
    echo "Ábrelo con:  open \"${OUT}\""
    ;;

  *)
    echo "Uso: $0 [--diseno | --guardar]" >&2
    exit 1
    ;;
esac
