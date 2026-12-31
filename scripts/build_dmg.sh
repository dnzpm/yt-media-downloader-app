#!/usr/bin/env bash
# Arma la app con PyInstaller y la empaqueta en un DMG con fondo.
# Uso (desde cualquier carpeta, con el .venv activo):
#     ./scripts/build_dmg.sh            # usa la versión de version.py
#     ./scripts/build_dmg.sh 1.0.2      # fuerza otra versión (solo para el nombre del DMG)
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_DIR}"

VERSION="${1:-$(python3 -c "import version; print(version.APP_VERSION)")}"
VOL_NAME="YT-MEDIA-DOWNLOADER ${VERSION}"
STAGE="${REPO_DIR}/dist/dmg-stage"
RW="${REPO_DIR}/dist/YT-MEDIA-DOWNLOADER-${VERSION}-rw.dmg"
OUT="${REPO_DIR}/dist/YT-MEDIA-DOWNLOADER-${VERSION}.dmg"
BG_SRC="${REPO_DIR}/assets/dmg/background.png"

echo "==> 1/4  Construyendo la app (PyInstaller) · versión ${VERSION}"
rm -rf build dist/YT-MEDIA-DOWNLOADER dist/YT-MEDIA-DOWNLOADER.app
python3 -m PyInstaller --noconfirm YT-MEDIA-DOWNLOADER.spec
if [ ! -d "dist/YT-MEDIA-DOWNLOADER.app" ]; then
  echo "ERROR: no se generó dist/YT-MEDIA-DOWNLOADER.app" >&2
  exit 1
fi

echo "==> 2/4  Preparando carpeta del DMG"
diskutil eject "/Volumes/${VOL_NAME}" 2>/dev/null || true
rm -rf "${STAGE}" "${RW}"
mkdir -p "${STAGE}/.background"

cp -R "${REPO_DIR}/dist/YT-MEDIA-DOWNLOADER.app" "${STAGE}/"
ln -s /Applications "${STAGE}/Applications"
cp -f "${REPO_DIR}/LICENSE" "${STAGE}/LICENSE"
cp -f "${REPO_DIR}/README.md" "${STAGE}/README.txt"

if [ -f "${BG_SRC}" ]; then
  cp -f "${BG_SRC}" "${STAGE}/.background/background.png"
  chflags hidden "${STAGE}/.background"
fi

echo "==> 3/4  Creando el DMG editable y poniendo el fondo"
SIZE_MB=$(( $(du -sm "${STAGE}" | awk '{print $1}') + 50 ))
hdiutil create -volname "${VOL_NAME}" -srcfolder "${STAGE}" -fs HFS+ -size "${SIZE_MB}m" -ov -format UDRW "${RW}"
diskutil image attach "${RW}"

if [ -f "${BG_SRC}" ]; then
  osascript <<APPLESCRIPT
tell application "Finder"
  tell disk "${VOL_NAME}"
    open
    set current view of container window to icon view
    set toolbar visible of container window to false
    set statusbar visible of container window to false
    set bounds of container window to {200, 120, 800, 586}
    set opts to the icon view options of container window
    set arrangement of opts to not arranged
    set icon size of opts to 128
    set background picture of opts to file ".background:background.png"
    set position of item "YT-MEDIA-DOWNLOADER.app" of container window to {140, 200}
    set position of item "Applications" of container window to {460, 200}
    set position of item "LICENSE" of container window to {225, 370}
    set position of item "README.txt" of container window to {375, 370}
    update without registering applications
    delay 2
    close
  end tell
end tell
APPLESCRIPT
fi

# CLAVE: guardar el .DS_Store para que el fondo persista
sync
osascript -e 'tell application "Finder" to quit'
sleep 1
diskutil eject "/Volumes/${VOL_NAME}"
open -a Finder

echo "==> 4/4  Comprimiendo, verificando y calculando el SHA-256"
rm -f "${OUT}"
hdiutil convert "${RW}" -format UDZO -imagekey zlib-level=9 -o "${OUT}"
hdiutil verify "${OUT}"
( cd "${REPO_DIR}/dist" && shasum -a 256 "$(basename "${OUT}")" > SHA256SUMS.txt )

rm -rf "${STAGE}" "${RW}"
echo
echo "Listo: ${OUT}"
cat "${REPO_DIR}/dist/SHA256SUMS.txt"
