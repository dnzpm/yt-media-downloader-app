# Empaquetado de DMG (macOS)

1. Compilar el `.app` con PyInstaller usando `YT-MEDIA-DOWNLOADER.spec`.
2. Preparar staging con:
   - `dist/YT-MEDIA-DOWNLOADER.app`
   - Symlink `Applications -> /Applications`
   - `.background/background.png` (desde `assets/dmg/template/background.png`)
   - `LICENSE` y `README.txt` vigentes del repo (no copiar los de respaldos antiguos)
3. Crear imagen editable `UDRW` en `HFS+` y montarla con `diskutil image attach`.
4. Si cambió el layout o el nombre del `.app`, ajustar en Finder; de lo contrario, copiar `assets/dmg/template/.DS_Store` antes de cerrar.
5. Para persistir el `.DS_Store`: `sync`, `osascript -e 'tell application "Finder" to quit'`, `sleep 1`, `diskutil eject`, `open -a Finder`.
6. Convertir a `UDZO` (`zlib-level=9`), verificar con `hdiutil verify` y generar `SHA256SUMS.txt`.
