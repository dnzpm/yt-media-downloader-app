# Cómo armar el DMG (macOS)

Todo lo hace `scripts/build_dmg.sh`, con el entorno `.venv` activo e instaladas las herramientas de armado:

```
pip install -r requirements-build.txt
```

La versión sale de `version.py` (única fuente). Para publicar una nueva, cambia solo esa línea.

## Armar el DMG final (lo de siempre)

```
./scripts/build_dmg.sh
```

Construye la app con PyInstaller, arma el DMG con el diseño guardado en `assets/dmg/template/.DS_Store`, lo verifica y escribe `dist/SHA256SUMS.txt`. Resultado: `dist/YT-MEDIA-DOWNLOADER-<versión>.dmg`.

## Cambiar el diseño del DMG (solo si cambia el fondo, los íconos o sus posiciones)

1. `./scripts/build_dmg.sh --diseno` arma un DMG de prueba, lo abre y deja el fondo puesto.
2. Acomoda a mano en Finder: Visualización → Ocultar barra de ruta, arrastra los íconos, estira la ventana hasta que el fondo calce y ciérrala.
3. `./scripts/build_dmg.sh --guardar` guarda ese diseño en `assets/dmg/template/.DS_Store`.
4. Sube ese archivo al repo (`git add -f assets/dmg/template/.DS_Store` si hace falta).

El fondo es `assets/dmg/background.png` (600 x 466 px). El nombre del disco es fijo (`YT-MEDIA-DOWNLOADER`), así el diseño guardado sirve para todas las versiones.

## Firma y notarización (opcional)

El `.spec` lee `YTD_CODESIGN_IDENTITY` y `YTD_ENTITLEMENTS_FILE` del entorno. Sin ellos, la app queda sin firmar con certificado de pago y macOS pedirá abrirla con clic derecho → Abrir (ver README).
