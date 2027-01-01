# YT-MEDIA-DOWNLOADER v1.1.0 — dark mode and a better queue 🌙

A simple Mac app to download YouTube videos and audio. Paste a link, pick the quality, done. ✂️ Only need a piece? Download just that.

## What's new 🎉

- 🌙 **Dark mode:** follows your Mac, or pick it in *View → Appearance*.
- 📋 **Paste several links at once:** up to 11 in one go.
- ↕️ **Drag to reorder** the queue. The list order is the download order.
- 🧹 **Auto-clear:** when the queue is full (20), it can remove the finished ones for you. Your files stay.
- 🌍 **Add your language:** one file is enough. See [how](https://github.com/dnzpm/yt-media-downloader-app/blob/main/locales/README.md).
- 🔧 **Fixes:** alerts are now centered, no more double icon in the Dock after changing language, and the trim panel and messages are fully in English.

## Heads up 👀

- This build is for **Apple Silicon** Macs (M1 or newer). It won't open on Intel Macs.
- The app isn't signed with Apple's paid certificate, so on first launch macOS may say it's from an unidentified developer.

## How to install 🤓

1. Download `YT-MEDIA-DOWNLOADER-1.1.0.dmg` and drag the app to *Applications*.
2. First time only, macOS will block it. Open the Terminal app, paste this and press Enter: `xattr -cr /Applications/YT-MEDIA-DOWNLOADER.app`. Then open the app as usual. (Alternative: close the warning with **Done**, don't choose "Move to Trash", and look for **Open Anyway** in *System Settings → Privacy & Security*. It doesn't always appear.)
3. If yt-dlp or FFmpeg are missing, the app asks to download them (it verifies them before installing).

**Check your download** (put `SHA256SUMS.txt` next to the DMG):

```
shasum -a 256 -c SHA256SUMS.txt
```

## Thanks

This isn't just a pretty face 💅🏼. It runs on [yt-dlp](https://github.com/yt-dlp/yt-dlp), [FFmpeg](https://ffmpeg.org) and the Mac builds by [Martin Riedl](https://ffmpeg.martin-riedl.de), plus pywebview, PyObjC, certifi, Python and PyInstaller. Full details in the [README](https://github.com/dnzpm/yt-media-downloader-app/blob/main/README.md).

Found a bug or have an idea? Open an [issue](https://github.com/dnzpm/yt-media-downloader-app/issues). Use at your own risk and according to your local laws and each platform's Terms of Service. See [LICENSE](https://github.com/dnzpm/yt-media-downloader-app/blob/main/LICENSE).

---

# YT-MEDIA-DOWNLOADER v1.1.0 — modo oscuro y una cola mejor 🌙

Una app simple para bajar videos y audio de YouTube. Pegas el link, eliges la calidad y listo. ✂️ ¿Solo necesitas un pedazo? Descarga únicamente eso.

## Qué hay de nuevo 🎉

- 🌙 **Modo oscuro:** sigue a tu Mac, o lo eliges en *Visualización → Apariencia*.
- 📋 **Pega varios links de una:** hasta 11 por vez.
- ↕️ **Arrastra para ordenar** la cola. El orden de la lista es el orden de descarga.
- 🧹 **Auto-limpiar:** si la cola se llena (20), puede sacar sola los ya descargados. Tus archivos se quedan.
- 🌍 **Suma tu idioma:** basta un archivo. Mira [cómo](https://github.com/dnzpm/yt-media-downloader-app/blob/main/locales/README.md).
- 🔧 **Arreglos:** las alertas salen centradas, ya no aparece un segundo ícono en el Dock al cambiar de idioma, y el recorte y los avisos están completos en inglés.

## Ojo con esto 👀

- Esta versión es para Macs con **Apple Silicon** (M1 o más nuevos). No abre en Macs con Intel.
- La app no está firmada con el certificado de pago de Apple, así que la primera vez macOS puede avisar que viene de un desarrollador no identificado.

## Cómo instalarla 🤓

1. Baja `YT-MEDIA-DOWNLOADER-1.1.0.dmg` y arrastra la app a *Aplicaciones*.
2. Solo la primera vez, macOS la va a bloquear. Abre la app Terminal, pega esto y presiona Enter: `xattr -cr /Applications/YT-MEDIA-DOWNLOADER.app`. Después abre la app normalmente. (Alternativa: cierra el aviso con **Listo**, no elijas "Mover al basurero", y busca **Abrir igualmente** en *Ajustes del Sistema → Privacidad y seguridad*. No siempre aparece.)
3. Si faltan yt-dlp o FFmpeg, la app te pregunta si quieres bajarlos (los verifica antes de instalar).

**Comprueba tu descarga** (deja `SHA256SUMS.txt` junto al DMG):

```
shasum -a 256 -c SHA256SUMS.txt
```

## Gracias

**Esto no es solo una cara bonita 💅🏼.** Funciona gracias a [yt-dlp](https://github.com/yt-dlp/yt-dlp), [FFmpeg](https://ffmpeg.org) y las compilaciones para Mac de [Martin Riedl](https://ffmpeg.martin-riedl.de), más pywebview, PyObjC, certifi, Python y PyInstaller. Detalle completo en el [README](https://github.com/dnzpm/yt-media-downloader-app/blob/main/README.md).

¿Encontraste un error o tienes una idea? Abre un [issue](https://github.com/dnzpm/yt-media-downloader-app/issues). Úsala bajo tu propio riesgo y según las leyes de tu país y los Términos de Servicio de cada plataforma. Ver [LICENSE](https://github.com/dnzpm/yt-media-downloader-app/blob/main/LICENSE).
