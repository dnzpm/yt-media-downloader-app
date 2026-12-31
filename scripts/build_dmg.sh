#!/usr/bin/env bash
# Arma la app con PyInstaller y la empaqueta en un DMG con fondo (con dmgbuild, sin abrir Finder).
# Uso (con el .venv activo):
#     ./scripts/build_dmg.sh            # usa la versión de version.py
#     ./scripts/build_dmg.sh 1.0.2      # fuerza otra versión (solo para el nombre del DMG)
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_DIR}"

VERSION="${1:-$(python3 -c "import version; print(version.APP_VERSION)")}"
VOL_NAME="YT-MEDIA-DOWNLOADER ${VERSION}"
OUT="${REPO_DIR}/dist/YT-MEDIA-DOWNLOADER-${VERSION}.dmg"

echo "==> 1/3  Construyendo la app (PyInstaller) · versión ${VERSION}"
rm -rf build dist/YT-MEDIA-DOWNLOADER dist/YT-MEDIA-DOWNLOADER.app
python3 -m PyInstaller --noconfirm YT-MEDIA-DOWNLOADER.spec
if [ ! -d "dist/YT-MEDIA-DOWNLOADER.app" ]; then
  echo "ERROR: no se generó dist/YT-MEDIA-DOWNLOADER.app" >&2
  exit 1
fi

echo "==> 2/3  Armando el DMG (dmgbuild)"
diskutil eject "/Volumes/${VOL_NAME}" 2>/dev/null || true
rm -rf dist/dmg-extra "${OUT}"
mkdir -p dist/dmg-extra
cp -f LICENSE dist/dmg-extra/LICENSE
cp -f README.md dist/dmg-extra/README.txt
python3 -m dmgbuild -s scripts/dmg_settings.py -D repo="${REPO_DIR}" "${VOL_NAME}" "${OUT}"

echo "==> 3/3  Verificando y calculando el SHA-256"
hdiutil verify "${OUT}"
( cd dist && shasum -a 256 "$(basename "${OUT}")" > SHA256SUMS.txt )
rm -rf dist/dmg-extra

echo
echo "Listo: ${OUT}"
cat dist/SHA256SUMS.txt
echo
echo "Ábrelo con:  open \"${OUT}\""
