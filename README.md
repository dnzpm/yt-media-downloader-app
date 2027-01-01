# YT-MEDIA-DOWNLOADER

**English** · [Español](#español)

A Mac app that downloads YouTube videos and audio through a simple little window. No Terminal, no commands.

I came up with it, but we built it together with Claude, Gemini, DeepSeek and so many others I can't remember 😏🍺🤖
Taking turns depending on whoever still had some daily limit left.

I don't code, I make videos. I just wanted to download videos without using the terminal or apps with daily limits. That's how it started; then I wanted to queue them up so I wouldn't have to wait one by one, and ideas kept piling on from there.

I'm sharing it in case it helps someone else, and because your feedback can make it better. It's non-commercial.

![YT-MEDIA-DOWNLOADER in dark mode with a download queue and one clipped video](assets/screenshots/YT-MEDIA-DOWNLOADER-02.jpg)

## What you can do

- **Paste a link and go.** If you leave the box empty and press *Add*, it takes the link you have copied.
- **Download just the part you need ✂️:** set the start and end and get only that clip, without downloading the whole video. Great for very long videos (hours long).
- **Build a queue** of downloads and watch each one's progress. You can keep the queue saved for next time.
- **Pick the quality per video:** regular MP4, specific resolutions (up to 4K), or audio only (M4A / MP3).
- **Paste several links at once:** up to 11 in one go (it asks first when you hit 11). The queue holds 20.
- **Drag to reorder** the queue: the list order is the download order.
- **Auto-clear:** turn it on and finished videos leave the list when you add new links (your files stay).
- **Light or dark:** it follows your Mac, or you pick one in *View → Appearance*.
- **Auto mode:** turn it on and videos start downloading as soon as you add them.
- **No overwriting:** if a file with that name already exists, the new one gets the date and time added at the end.
- **Reveal in Finder** or **move to Trash** right from the window.
- **In English and Spanish**, and [you can add your language](locales/README.md).

It works with YouTube for now. I'd like to add other platforms later.

Select an item to see its actions: download, pause, retry, copy the link, reveal in Finder or move to the Trash.

![The actions bar and the confirmation before moving a file to the Trash](assets/screenshots/YT-MEDIA-DOWNLOADER-03.jpg)

<details>
<summary>More screenshots</summary>

![Empty queue](assets/screenshots/YT-MEDIA-DOWNLOADER-01.jpg)

![Light mode: paused, done and duplicate items](assets/screenshots/YT-MEDIA-DOWNLOADER-04.jpg)

![A selected clip and the actions bar](assets/screenshots/YT-MEDIA-DOWNLOADER-05.jpg)

</details>

## How to install

> This version is for Macs with **Apple Silicon** (M1 or newer). It won't open on an Intel Mac.

1. Download `YT-MEDIA-DOWNLOADER-1.1.0.dmg` from [Releases](https://github.com/dnzpm/yt-media-downloader-app/releases).
2. Open it and drag **YT-MEDIA-DOWNLOADER** into your *Applications* folder.
3. **The first time you open it**, macOS may warn you that it's from an unidentified developer. That's expected: the app isn't signed with Apple's paid certificate. You can open it like this:
   - **Option A (the one that works every time):** open the Terminal app, paste this and press Enter: `xattr -cr /Applications/YT-MEDIA-DOWNLOADER.app`. Then open the app as usual.
   - **Option B:** close the warning with **Done** (don't choose "Move to Trash"), then look in *System Settings → Privacy & Security*, *Security* section, for an **Open Anyway** button. It doesn't always appear; if it doesn't, use Option A.

**To check the file wasn't corrupted:** in the folder where you saved the DMG and `SHA256SUMS.txt`, run `shasum -a 256 -c SHA256SUMS.txt`. It should say *OK*.

## The first time you use it

If your Mac is missing **yt-dlp** or **FFmpeg** (the two programs that do the real work), the app tells you and asks if you want to download them. They're stored in an app folder (`~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin/`) and verified before installing. While they download, you can see the progress at the bottom right. If you already have them (for example through Homebrew), the app uses those and doesn't ask.

## Something broken, or got ideas?

Tell me in [Issues](https://github.com/dnzpm/yt-media-downloader-app/issues). If the app fails on a video, copy the error message shown on the row. It helps a lot.

## Thank you

**This isn't just a pretty face 💅🏼**. Underneath there's an enormous amount of work by other people, and without them this app wouldn't exist:

| Who | What it does here | License | Link |
| :--- | :--- | :--- | :--- |
| **yt-dlp** | Does the actual downloading | Unlicense (the program; its internal parts have other licenses) | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **FFmpeg** | Merges audio and video, clips and converts | LGPL / GPL, depending on the build | [ffmpeg.org](https://ffmpeg.org) |
| **Martin Riedl** | Publishes the Mac FFmpeg builds the app downloads | See his site | [ffmpeg.martin-riedl.de](https://ffmpeg.martin-riedl.de) · [source](https://gitlab.com/martinr92/ffmpeg) |
| **pywebview** | Makes the app window possible | BSD-3-Clause | [github.com/r0x0r/pywebview](https://github.com/r0x0r/pywebview) |
| **PyObjC** | Connects the app to macOS dialogs and menus | MIT | [github.com/ronaldoussoren/pyobjc](https://github.com/ronaldoussoren/pyobjc) |
| **certifi** | Certificates for secure internet connections | MPL-2.0 | [github.com/certifi/python-certifi](https://github.com/certifi/python-certifi) |
| **Python** | The language it's written in | PSF | [python.org](https://www.python.org) |
| **PyInstaller** | Packages everything into a Mac app | GPLv2+ (with bootloader exception) | [pyinstaller.org](https://pyinstaller.org) |

*The `yt-dlp_macos` program bundles third-party components under GPLv3+, MIT, BSD-3-Clause and MPLv2 licenses, detailed in `THIRD_PARTY_LICENSES.txt` in the official yt-dlp repository. The complete FFmpeg source code is available in its official repositories.*

---

## Legal notice

### 1. What this tool is
YT-MEDIA-DOWNLOADER is a visual interface (*wrapper*) that acts as a bridge to command-line programs (`yt-dlp` and `FFmpeg`), installed on your Mac or managed by the app. It doesn't include search engines for protected content or any servers of its own, and its author doesn't host, distribute or control third-party audiovisual material.

### 2. The laws of your country
Laws on intellectual property, copyright, private copying and circumvention of technical protection measures vary a lot from country to country. **It is each person's sole responsibility to know and follow the laws of their country** before downloading, converting or storing any file, and to use this tool only with their own content, public-domain works, openly licensed media, or material the rights holder has explicitly authorized.

### 3. Your responsibility
Installing and using this app is **at the sole risk of the person using it**. The author is not liable in two areas:

**A. Content and third-party platforms**
* Infringement of copyright, intellectual property, trademarks or related rights on downloaded or converted files.
* Violation of the Terms of Service of third-party platforms (including, without limitation, YouTube).
* Any unlawful use, unauthorized distribution, or activity contrary to the law of the user's territory.

**B. How it runs on your device**
* Malfunctions, freezes, hangs, reboots or unexpected crashes of the app or the operating system.
* High CPU, memory, battery or thermal usage during downloads or conversions (for example, FFmpeg processing).
* Corruption, overwriting or loss of files, or running out of disk space.
* Errors caused by changes on source websites or by outdated versions of `yt-dlp` or `FFmpeg`.

### 4. No warranty
The software is provided **"AS IS"** and **"AS AVAILABLE"**, without warranties of any kind, express or implied, including merchantability, fitness for a particular purpose, continuous performance, or freedom from errors. To the maximum extent permitted by law, the author is not liable for any direct, indirect, incidental, special or consequential damages arising from the use, misuse or inability to use the software.

### 5. License, copies and modified versions
The code is distributed under the **MIT License** (see the [`LICENSE`](LICENSE) file). You can use, copy, modify and redistribute it under that license, keeping the copyright notice and the license text.

If someone makes a *fork*, modifies the code, or publishes their own version of the app:
1. They must clearly state it is a modified version and **not the official one**, and that it has no endorsement from the original author.
2. The original author has no affiliation, control or liability over those versions, nor over bugs, malicious code or misuse introduced in them.

The only official version is the one published in this repository.

### 6. Trademarks
"FFmpeg" is a trademark of Fabrice Bellard. "macOS" is a trademark of Apple Inc. "YouTube" and the names of other platforms belong to their respective owners and are mentioned only to describe compatibility. This project is not affiliated with any of them.

---

# Español

[English](#yt-media-downloader) · **Español**

Una app para Mac que baja videos y audio de YouTube con una ventanita simple. Sin abrir la Terminal, sin comandos.

La pensé yo, pero la hicimos con Claude, Gemini, DeepSeek y tantos que no recuerdo 😏🍺🤖
Turnándonos según quién tuviera el límite diario sin agotar.

No programo, hago videos. Solo quería bajar videos sin usar terminal ni apps con límites diarios. Así partió; después quise dejarlos en cola para no esperar uno por uno, y de ahí se fueron sumando ideas.

La comparto por si le sirve a alguien más, y porque con tus comentarios puede ir mejorando. No tiene fines comerciales.

![YT-MEDIA-DOWNLOADER en modo oscuro con una cola de descargas y un video recortado](assets/screenshots/YT-MEDIA-DOWNLOADER-02.jpg)

## Qué puedes hacer

- **Pegar un link y listo.** Si dejas el cuadro vacío y aprietas *Agregar*, toma el link que tengas copiado.
- **Bajar solo el trozo que necesitas ✂️:** marca inicio y fin y descarga solo ese tramo, sin bajar el video completo. Ideal para videos largos (de horas).
- **Armar una cola** de descargas y mirar el avance de cada una. Puedes dejarla guardada para la próxima vez.
- **Elegir calidad en cada video:** MP4 normal, resoluciones específicas (hasta 4K) o solo audio (M4A / MP3).
- **Pegar varios links de una:** hasta 11 por vez (al llegar a 11 te pregunta). La cola aguanta 20.
- **Arrastrar para ordenar** la cola: el orden de la lista es el orden de descarga.
- **Auto-limpiar:** si lo activas, los ya descargados salen de la lista cuando agregas links nuevos (tus archivos se quedan).
- **Clara u oscura:** sigue a tu Mac, o la eliges en *Visualización → Apariencia*.
- **Modo Auto:** si lo activas, baja los videos apenas los agregas.
- **Sin pisar archivos:** si ya tienes un archivo con ese nombre, el nuevo se guarda con la fecha y la hora al final.
- **Abrir en el Finder** o **mover a la Papelera** desde la misma ventana.
- **En español y en inglés**, y [puedes sumar tu idioma](locales/README.md).

Por ahora funciona con YouTube. Quiero sumar otras plataformas más adelante.

Selecciona un elemento para ver sus acciones: descargar, pausar, reintentar, copiar el link, mostrar en el Finder o mover a la Papelera.

![Un elemento seleccionado y la barra de acciones](assets/screenshots/YT-MEDIA-DOWNLOADER-05.jpg)

<details>
<summary>Más capturas (en inglés)</summary>

![Cola vacía](assets/screenshots/YT-MEDIA-DOWNLOADER-01.jpg)

![Modo claro: elementos pausados, completos y duplicados](assets/screenshots/YT-MEDIA-DOWNLOADER-04.jpg)

![Confirmación antes de mandar un archivo a la Papelera](assets/screenshots/YT-MEDIA-DOWNLOADER-03.jpg)

</details>

## Cómo instalarla

> Esta versión es para Macs con **Apple Silicon** (M1 o más nuevos). En un Mac con Intel no abre.

1. Baja el archivo `YT-MEDIA-DOWNLOADER-1.1.0.dmg` desde [Releases](https://github.com/dnzpm/yt-media-downloader-app/releases).
2. Ábrelo y arrastra **YT-MEDIA-DOWNLOADER** a tu carpeta *Aplicaciones*.
3. **La primera vez que la abras**, macOS puede avisarte que viene de un desarrollador no identificado. Es normal: la app no está firmada con el certificado de pago de Apple. Puedes abrirla así:
   - **Opción A (la que funciona siempre):** abre la app Terminal, pega esto y presiona Enter: `xattr -cr /Applications/YT-MEDIA-DOWNLOADER.app`. Después abre la app normalmente.
   - **Opción B:** cierra el aviso con **Listo** (no elijas "Mover al basurero") y busca en *Ajustes del Sistema → Privacidad y seguridad*, sección *Seguridad*, un botón **Abrir igualmente**. No siempre aparece; si no está, usa la Opción A.

**Si quieres comprobar que el archivo no se dañó:** en la carpeta donde bajaste el DMG y `SHA256SUMS.txt`, pega `shasum -a 256 -c SHA256SUMS.txt`. Debe decir *OK*.

## La primera vez que la usas

Si en tu Mac faltan **yt-dlp** o **FFmpeg** (los dos programas que hacen el trabajo de verdad), la app te avisa y te pregunta si quieres bajarlos. Se guardan en una carpeta de la app (`~/Library/Application Support/YT-MEDIA-DOWNLOADER/bin/`) y se verifican antes de instalar. Mientras bajan, ves el avance abajo a la derecha. Si los tienes instalados de antes (por ejemplo con Homebrew), la app los usa y no te pregunta nada.

## ¿Algo no funciona o tienes ideas?

Cuéntame en [Issues](https://github.com/dnzpm/yt-media-downloader-app/issues). Si la app falla con un video, copia el mensaje de error que aparece en la fila: ayuda mucho.

## Gracias

**Esto no es solo una cara bonita 💅🏼**. Por debajo hay un trabajo enorme que hicieron otras personas, y sin ellas esta app no existiría:

| Quién | Para qué sirve aquí | Licencia | Enlace |
| :--- | :--- | :--- | :--- |
| **yt-dlp** | Es el que baja los videos | Unlicense (el programa; sus piezas internas tienen otras licencias) | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **FFmpeg** | Une audio y video, recorta y convierte | LGPL / GPL, según la compilación | [ffmpeg.org](https://ffmpeg.org) |
| **Martin Riedl** | Publica las compilaciones de FFmpeg para Mac que descarga la app | Ver su sitio | [ffmpeg.martin-riedl.de](https://ffmpeg.martin-riedl.de) · [código](https://gitlab.com/martinr92/ffmpeg) |
| **pywebview** | Hace posible la ventana de la app | BSD-3-Clause | [github.com/r0x0r/pywebview](https://github.com/r0x0r/pywebview) |
| **PyObjC** | Conecta la app con los avisos y menús de macOS | MIT | [github.com/ronaldoussoren/pyobjc](https://github.com/ronaldoussoren/pyobjc) |
| **certifi** | Certificados para conectarse a internet de forma segura | MPL-2.0 | [github.com/certifi/python-certifi](https://github.com/certifi/python-certifi) |
| **Python** | El lenguaje en que está escrita | PSF | [python.org](https://www.python.org) |
| **PyInstaller** | Empaqueta todo en una app para Mac | GPLv2+ (con excepción para el cargador) | [pyinstaller.org](https://pyinstaller.org) |

*El programa `yt-dlp_macos` incluye piezas de terceros con licencias GPLv3+, MIT, BSD-3-Clause y MPLv2, detalladas en `THIRD_PARTY_LICENSES.txt` del repositorio oficial de yt-dlp. El código completo de FFmpeg está en sus repositorios oficiales.*

---

## Aviso legal

### 1. Qué es esta herramienta
YT-MEDIA-DOWNLOADER es una interfaz visual (*wrapper*) que sirve de puente hacia programas de línea de comandos (`yt-dlp` y `FFmpeg`), instalados en tu Mac o gestionados por la app. No incluye buscadores de contenido protegido ni servidores propios, y su autor no aloja, distribuye ni controla material audiovisual de terceros.

### 2. Las leyes de tu país
Las leyes de propiedad intelectual, derechos de autor, copia privada y elusión de medidas técnicas de protección cambian mucho de un país a otro. **Es responsabilidad exclusiva de cada persona conocer y cumplir las leyes de su país** antes de descargar, convertir o guardar cualquier archivo, y usar esta herramienta solo con contenido propio, de dominio público, con licencias abiertas o con autorización de quien tiene los derechos.

### 3. Tu responsabilidad
La instalación y el uso de esta app son **por cuenta y riesgo exclusivo de quien la usa**. El autor queda exento de responsabilidad en dos ámbitos:

**A. Contenido y plataformas de terceros**
* Infracciones a derechos de autor, propiedad intelectual, marcas o derechos conexos sobre los archivos descargados o convertidos.
* Incumplimiento de los Términos de Servicio de plataformas de terceros (incluyendo, entre otras, YouTube).
* Cualquier uso ilícito, distribución no autorizada o actividad contraria a la ley del territorio de quien la usa.

**B. Funcionamiento en tu equipo**
* Fallos, bloqueos, congelamientos, reinicios o cierres inesperados de la app o del sistema.
* Alto consumo de CPU, memoria, batería o temperatura durante descargas o conversiones (por ejemplo, el procesamiento con FFmpeg).
* Corrupción, sobrescritura o pérdida de archivos, o falta de espacio en disco.
* Errores por cambios en los sitios de origen o por versiones desactualizadas de `yt-dlp` o `FFmpeg`.

### 4. Sin garantías
El software se entrega **"TAL CUAL" ("AS IS")** y **"SEGÚN DISPONIBILIDAD"**, sin garantías expresas ni implícitas de comerciabilidad, idoneidad para un propósito particular, rendimiento continuo o ausencia de errores. En la máxima medida que permita la ley, el autor no responde por daños directos, indirectos, incidentales, especiales o consecuentes derivados del uso, mal uso o imposibilidad de uso del software.

### 5. Licencia, copias y versiones modificadas
El código se distribuye bajo la **Licencia MIT** (ver el archivo [`LICENSE`](LICENSE)). Puedes usarlo, copiarlo, modificarlo y redistribuirlo según esa licencia, conservando el aviso de copyright y el texto de la licencia.

Si alguien hace un *fork*, modifica el código o publica su propia versión de la app:
1. Debe indicar claramente que es una versión modificada y que **no es la oficial** ni cuenta con el respaldo del autor original.
2. El autor original no tiene vínculo, control ni responsabilidad sobre esas versiones, ni sobre fallos, código malicioso o usos indebidos que se introduzcan en ellas.

La única versión oficial es la publicada en este repositorio.

### 6. Marcas
"FFmpeg" es una marca registrada de Fabrice Bellard. "macOS" es una marca registrada de Apple Inc. "YouTube" y los nombres de otras plataformas pertenecen a sus respectivos dueños y se mencionan solo para describir compatibilidad. Este proyecto no está afiliado a ninguno de ellos.
