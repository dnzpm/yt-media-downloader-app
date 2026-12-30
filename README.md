# YT-MEDIA-DOWNLOADER

Interfaz gráfica de escritorio para macOS diseñada para facilitar la gestión y descarga de archivos de audio y video mediante herramientas de código abierto.

Desarrollado por **DNZ** (`github.com/dnzpm`) bajo Licencia MIT. La única versión oficial de este software es la publicada en el repositorio original del autor.

## 1. Naturaleza de la herramienta
YT-MEDIA-DOWNLOADER es una utilidad de interfaz visual (*wrapper*) que actúa como puente hacia herramientas de línea de comandos (`yt-dlp` y `FFmpeg`) instaladas localmente o gestionadas por la aplicación. En macOS, si el sistema bloquea la primera apertura por no estar firmada ni notarizada, puedes habilitarla en Ajustes del Sistema → Privacidad y seguridad. Esta aplicación no incluye buscadores de contenido protegido ni servidores propios, y su autor no aloja, distribuye ni controla material audiovisual de terceros.

## 2. Cumplimiento legal según el país del usuario
Las leyes sobre propiedad intelectual, derechos de autor, excepciones de copia privada y elusión de medidas técnicas de protección varían sustancialmente de un país a otro. **Es obligación exclusiva del usuario conocer y cumplir las leyes vigentes en su país o jurisdicción** antes de descargar, convertir o almacenar cualquier archivo, limitando el uso de esta herramienta a contenido propio, de dominio público, bajo licencias abiertas o con autorización expresa del titular.

## 3. Responsabilidad del usuario (Contenido y Equipo)
La instalación, ejecución y uso de esta aplicación corren **por cuenta y riesgo exclusivo del usuario**. El autor original queda exento de toda responsabilidad en dos ámbitos fundamentales:

### A. Sobre el contenido y plataformas de terceros
* Infracciones a derechos de autor, propiedad intelectual, marcas o derechos conexos sobre los archivos descargados o convertidos.
* Incumplimiento de los Términos de Servicio o políticas de uso de plataformas de terceros (incluyendo, entre otras, YouTube).
* Cualquier uso ilícito, distribución no autorizada o actividad contraria a la legislación vigente en el territorio del usuario.

### B. Sobre la ejecución y estabilidad en el sistema del usuario
* Fallos de funcionamiento, bloqueos ("cuelgues"), congelamientos de pantalla, reinicios o cierres inesperados de la aplicación o del sistema operativo.
* Alto consumo de CPU, memoria RAM, batería o temperatura derivado de procesos de descarga o conversión multimedia (como el procesamiento con FFmpeg).
* Corrupción, sobrescritura o pérdida de archivos locales, así como saturación del espacio en disco.
* Errores provocados por cambios externos en los sitios web de origen o por versiones desactualizadas de los motores subyacentes (`yt-dlp` / `FFmpeg`).

## 4. Exclusión de garantías y limitación de responsabilidad
El software se suministra **"TAL CUAL" ("AS IS")** y **"SEGÚN DISPONIBILIDAD"**, sin garantías expresas ni implícitas de comerciabilidad, idoneidad para un propósito particular, rendimiento continuo o ausencia de errores. En la máxima medida permitida por la ley aplicable, el autor no responderá en ningún caso por daños directos, indirectos, incidentales, especiales o consecuentes derivados del uso, mal uso o imposibilidad de uso del software.

## 5. Licencia, modificaciones y redistribución (Forks)
El código fuente de esta interfaz gráfica se distribuye bajo la **Licencia MIT** (ver archivo `LICENSE`). Cualquier persona es libre de usar, copiar, modificar, fusionar, publicar o redistribuir el código bajo las siguientes condiciones:

1. **Atribución obligatoria:** Toda copia, derivado o redistribución del software debe conservar el archivo `LICENSE` original y mantener el crédito visible al autor original.
2. **Exención sobre versiones modificadas:** Si un tercero crea un *fork*, modifica el código, empaqueta ejecutables propios o redistribuye una versión alterada de esta aplicación, el autor original no tiene vínculo, control ni responsabilidad alguna sobre dichas modificaciones, ni sobre posibles fallos, código malicioso o usos indebidos introducidos en versiones de terceros.
3. **Uso de nombre y respaldo:** Las versiones modificadas o redistribuidas por terceros deben indicar claramente que han sido alteradas respecto al proyecto original y no cuentan con el respaldo ni afiliación del autor original.

## 6. Agradecimientos y componentes de terceros
YT-MEDIA-DOWNLOADER funciona gracias al trabajo de los creadores y comunidades de las siguientes herramientas de código abierto:

| Componente | Autor / Organización | Licencia | Repositorio / Sitio oficial |
| :--- | :--- | :--- | :--- |
| **yt-dlp** | Comunidad yt-dlp | Unlicense (fuente; binarios con deps. GPLv3+/MIT/BSD/MPLv2) | `github.com/yt-dlp/yt-dlp` |
| **FFmpeg** | Proyecto FFmpeg / Fabrice Bellard | LGPLv2.1+ / GPLv3+ (según compilación) | `ffmpeg.org` / `github.com/yt-dlp/FFmpeg-Builds` |
| **pywebview** | Roman Sirokov | BSD-3-Clause | `github.com/r0x0r/pywebview` |
| **Python** | Python Software Foundation | PSF License | `python.org` |
| **PyInstaller** | Equipo de PyInstaller | GPLv2+ (con excepción de bootloader) | `github.com/pyinstaller/pyinstaller` |

*(Nota: Los ejecutables compilados como `yt-dlp_macos` integran dependencias de terceros bajo licencias GPLv3+, MIT, BSD-3-Clause y MPLv2 detalladas en `THIRD_PARTY_LICENSES.txt` del repositorio oficial de `yt-dlp`. El código fuente completo de FFmpeg está disponible en sus repositorios oficiales).*

## 7. Marcas registradas
"FFmpeg" es una marca registrada de Fabrice Bellard. "macOS" es una marca registrada de Apple Inc. "YouTube" y los nombres de otras plataformas compatibles pertenecen a sus respectivos propietarios y se mencionan únicamente con fines descriptivos de compatibilidad.

---

# YT-MEDIA-DOWNLOADER

Desktop graphical user interface for macOS designed to simplify managing and downloading audio and video files using open-source tools.

Developed by **DNZ** (`github.com/dnzpm`) under the MIT License. The only official version of this software is hosted in the original author's repository.

## 1. Nature of the Tool
YT-MEDIA-DOWNLOADER is a visual interface utility (*wrapper*) that acts as a bridge to command-line tools (`yt-dlp` and `FFmpeg`) installed locally or managed by the application. On macOS, if Gatekeeper blocks the first launch because the app is unsigned/notarized, allow it in System Settings → Privacy & Security. This application does not include search engines for copyrighted material or host any servers, and its author does not host, distribute, or control third-party audiovisual content.

## 2. Local Legal Compliance
Laws regarding intellectual property, copyright, private copying exceptions, and circumvention of technological protection measures vary substantially from country to country. **It is the sole obligation of the user to know and comply with the laws in force in their country or jurisdiction** before downloading, converting, or storing any file, limiting usage to self-owned content, public domain works, open-licensed media, or material with explicit authorization from the rights holder.

## 3. User Responsibility (Content and System)
The installation, execution, and use of this application are **at the user's sole risk and responsibility**. The original author is exempt from all liability in two primary areas:

### A. Content and Third-Party Platforms
* Infringement of copyright, intellectual property, trademarks, or related rights on downloaded or converted files.
* Violation of Terms of Service or usage policies of third-party platforms (including, without limitation, YouTube).
* Any unlawful use, unauthorized distribution, or activity contrary to applicable laws in the user's territory.

### B. Execution and Stability on the User's Device
* Malfunctions, freezes, screen hangs, reboots, or unexpected crashes of the application or the operating system.
* High CPU, RAM, battery, or thermal usage resulting from multimedia downloading or conversion processes (such as FFmpeg processing).
* Corruption, overwriting, or loss of local files, as well as disk space saturation.
* Errors caused by external changes on source websites or outdated versions of the underlying engines (`yt-dlp` / `FFmpeg`).

## 4. Disclaimer of Warranties and Limitation of Liability
The software is provided **"AS IS"** and **"AS AVAILABLE"**, without warranties of any kind, express or implied, including but not limited to merchantability, fitness for a particular purpose, continuous performance, or non-infringement. To the maximum extent permitted by applicable law, in no event shall the author be liable for any direct, indirect, incidental, special, or consequential damages arising out of the use, misuse, or inability to use the software.

## 5. License, Modifications, and Redistribution (Forks)
The source code of this graphical user interface is distributed under the **MIT License** (see the `LICENSE` file). Anyone is free to use, copy, modify, merge, publish, or redistribute the code under the following conditions:

1. **Mandatory Attribution:** Any copy, derivative work, or redistribution of the software must retain the original `LICENSE` file and maintain visible credit to the original author.
2. **Disclaimer on Modified Versions:** If a third party forks, modifies the code, packages custom executables, or redistributes an altered version of this application, the original author has no affiliation, control, or liability whatsoever for such modifications, nor for any bugs, malicious code, or misuse introduced in third-party versions.
3. **Naming and Endorsement:** Versions modified or redistributed by third parties must clearly state that they have been altered from the original project and are neither endorsed by nor affiliated with the original author.

## 6. Third-Party Credits and Licenses
YT-MEDIA-DOWNLOADER is made possible by the developers and communities behind the following open-source tools:

| Component | Author / Organization | License | Official Repository / Website |
| :--- | :--- | :--- | :--- |
| **yt-dlp** | yt-dlp Community | Unlicense (source; binaries w/ GPLv3+/MIT/BSD/MPLv2 deps) | `github.com/yt-dlp/yt-dlp` |
| **FFmpeg** | FFmpeg Project / Fabrice Bellard | LGPLv2.1+ / GPLv3+ (depending on build) | `ffmpeg.org` / `github.com/yt-dlp/FFmpeg-Builds` |
| **pywebview** | Roman Sirokov | BSD-3-Clause | `github.com/r0x0r/pywebview` |
| **Python** | Python Software Foundation | PSF License | `python.org` |
| **PyInstaller** | PyInstaller Team | GPLv2+ (with bootloader exception) | `github.com/pyinstaller/pyinstaller` |

*(Note: Compiled executables such as `yt-dlp_macos` bundle third-party dependencies under GPLv3+, MIT, BSD-3-Clause, and MPLv2 licenses detailed in `THIRD_PARTY_LICENSES.txt` in the official `yt-dlp` repository. The complete source code of FFmpeg is available in its official repositories).*

## 7. Trademarks
"FFmpeg" is a trademark of Fabrice Bellard. "macOS" is a trademark of Apple Inc. "YouTube" and the names of other supported platforms belong to their respective owners and are mentioned solely for descriptive compatibility purposes.
