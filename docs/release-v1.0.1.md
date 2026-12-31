# YT-MEDIA-DOWNLOADER v1.0.1 — first public release 🎉

A simple Mac app to download YouTube videos and audio. Paste a link, pick the quality, done. ✂️ Only need a piece? Set the start and end and download just that, without the whole video. No Terminal. And it has a queue.

I don't code. I make videos. I built this with Claude, Gemini, DeepSeek and a few more AIs because I wanted it for my own work, and now I'd love for it to be useful to you too. It's free, non-commercial, and open to feedback and translations.

## What it does 🧐

- **Paste and go:** paste a link, or leave the box empty and it takes the one you have copied.
- **Download just the part you need:** pick a start and an end and get only that clip, without downloading the whole video. Handy for very long videos (hours long).
- **Your quality:** MP4, specific resolutions (up to 4K) or audio only (M4A / MP3).
- **Smart queue:** add several links, keep the queue for next time, and if a file already exists the new one gets a date and time so nothing is overwritten.
- **Made for Mac:** open in Finder or send to Trash right from the window.
- **English and Spanish.** More languages can be added by the community.

## Heads up 👀

- This build is for **Apple Silicon** Macs (M1 or newer). It won't open on Intel Macs.
- The app isn't signed with Apple's paid certificate, so on first launch macOS may say it's from an unidentified developer.

## How to install 🤓

1. Download `YT-MEDIA-DOWNLOADER-1.0.1.dmg` and drag the app to *Applications*.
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

# YT-MEDIA-DOWNLOADER v1.0.1 — primera versión pública 🎉

Una app simple para bajar videos y audio de YouTube. Pegas el link, eliges la calidad y listo. ✂️ ¿Solo necesitas un pedazo? Marca inicio y fin. Descarga únicamente eso, sin bajar el video completo. Sin Terminal. Y con cola de espera.

Yo no programo, hago videos. La armé con Claude, Gemini, DeepSeek y otras IAs porque la quería para mi trabajo, y ahora espero te ayude también. Es gratis, sin fines comerciales, y abierta a comentarios y traducciones.

## Qué hace 🧐

- **Pega y listo:** pega un link, o deja el cuadro vacío y toma el que tengas copiado.
- **Baja solo el trozo que necesitas:** elige inicio y fin y descarga únicamente ese clip, sin bajar el video completo. Ideal para videos largos (de horas).
- **Tu calidad:** MP4, resoluciones específicas (hasta 4K) o solo audio (M4A / MP3).
- **Cola inteligente:** agrega varios links, deja la cola guardada para la próxima, y si el archivo ya existe el nuevo se guarda con fecha y hora para no pisarlo.
- **Hecha para Mac:** abre en el Finder o manda a la Papelera desde la ventana.
- **Español e inglés.** La comunidad puede sumar más idiomas.

## Ojo con esto 👀

- Esta versión es para Macs con **Apple Silicon** (M1 o más nuevos). No abre en Macs con Intel.
- La app no está firmada con el certificado de pago de Apple, así que la primera vez macOS puede avisar que viene de un desarrollador no identificado.

## Cómo instalarla 🤓

1. Baja `YT-MEDIA-DOWNLOADER-1.0.1.dmg` y arrastra la app a *Aplicaciones*.
2. Solo la primera vez, macOS la va a bloquear. Abre la app Terminal, pega esto y presiona Enter: `xattr -cr /Applications/YT-MEDIA-DOWNLOADER.app`. Después abre la app normalmente. (Alternativa: cierra el aviso con **Listo**, no elijas "Mover al basurero", y busca **Abrir igualmente** en *Ajustes del Sistema → Privacidad y seguridad*. No siempre aparece.)
3. Si faltan yt-dlp o FFmpeg, la app te pregunta si quieres bajarlos (los verifica antes de instalar).

**Comprueba tu descarga** (deja `SHA256SUMS.txt` junto al DMG):

```
shasum -a 256 -c SHA256SUMS.txt
```

## Gracias

**Esto no es solo una cara bonita 💅🏼.** Funciona gracias a [yt-dlp](https://github.com/yt-dlp/yt-dlp), [FFmpeg](https://ffmpeg.org) y las compilaciones para Mac de [Martin Riedl](https://ffmpeg.martin-riedl.de), más pywebview, PyObjC, certifi, Python y PyInstaller. Detalle completo en el [README](https://github.com/dnzpm/yt-media-downloader-app/blob/main/README.md).

¿Encontraste un error o tienes una idea? Abre un [issue](https://github.com/dnzpm/yt-media-downloader-app/issues). Úsala bajo tu propio riesgo y según las leyes de tu país y los Términos de Servicio de cada plataforma. Ver [LICENSE](https://github.com/dnzpm/yt-media-downloader-app/blob/main/LICENSE).
