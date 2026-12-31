# YT-MEDIA-DOWNLOADER v1.0.1

Primera versión pública de YT-MEDIA-DOWNLOADER: una app para Mac, sin fines comerciales, pensada por alguien que no programa y hecha junto a varias IAs, que quiere ir mejorándola con lo que cuente la gente. Está en español y en inglés. Por ahora baja videos y audio de YouTube desde una ventana simple, con cola de descargas.

*First public release of YT-MEDIA-DOWNLOADER: a non-commercial Mac app made by a non-programmer, hoping to grow it with community feedback. Available in English and Spanish. For now it downloads YouTube videos and audio from a simple window, with a queue.*

## Qué trae / What's included

- **Sin Terminal:** pega el link (o deja el cuadro vacío y se toma el que tengas copiado).
- **Calidad a tu gusto:** MP4 normal, resoluciones específicas (hasta 4K) o solo audio (M4A / MP3). Recorte de clips con la tijera.
- **Cola inteligente:** puedes dejarla guardada, y si el archivo ya existe, el nuevo se guarda con fecha y hora para no pisarlo.
- **Hecha para Mac:** abre en el Finder y manda a la Papelera desde la ventana.

## Importante / Heads up

- Esta versión es para Macs con **Apple Silicon** (M1 o más nuevos). No abre en Macs con Intel.
- *This build is for **Apple Silicon** Macs (M1 or newer). It won't open on Intel Macs.*

## Cómo instalarla y abrirla / How to install and open

1. Baja `YT-MEDIA-DOWNLOADER-1.0.1.dmg` y arrastra **YT-MEDIA-DOWNLOADER** a *Aplicaciones*.
2. **Primera vez:** como la app no está firmada con el certificado de pago de Apple, macOS puede avisar que viene de un desarrollador no identificado.
   - **Opción A:** clic derecho (o Control + clic) sobre la app → **Abrir** → confirmar.
   - **Opción B:** en la Terminal: `xattr -cr /Applications/YT-MEDIA-DOWNLOADER.app`
3. Si te faltan yt-dlp o FFmpeg, la app te pregunta si quieres bajarlos (los verifica antes de instalar).

## Verificación / Verification

Para comprobar que el DMG llegó intacto, desde la carpeta donde lo bajaste junto a `SHA256SUMS.txt`:

```
shasum -a 256 -c SHA256SUMS.txt
```

## Gracias / Thanks

Funciona gracias a [yt-dlp](https://github.com/yt-dlp/yt-dlp), [FFmpeg](https://ffmpeg.org) y las compilaciones para Mac de [Martin Riedl](https://ffmpeg.martin-riedl.de), además de pywebview, PyObjC, certifi, Python y PyInstaller. Detalle completo en el [README](README.md).

## Aviso / Notice

Proyecto sin fines comerciales. Se usa bajo tu propio riesgo y según las leyes de tu país y los Términos de Servicio de cada plataforma. Más detalle en el [README](README.md) y en [LICENSE](LICENSE).

*Non-commercial project. Use at your own risk and according to your local laws and each platform's Terms of Service. See the [README](README.md) and [LICENSE](LICENSE) for details.*
