# -*- mode: python ; coding: utf-8 -*-

import os

_CODESIGN_IDENTITY = os.environ.get('YTD_CODESIGN_IDENTITY') or None
_ENTITLEMENTS_FILE = os.environ.get('YTD_ENTITLEMENTS_FILE') or None

# La versión sale de version.py (única fuente)
_ns = {}
exec(open(os.path.join(SPECPATH, 'version.py'), encoding='utf-8').read(), _ns)
_APP_VERSION = _ns['APP_VERSION']


a = Analysis(
    ['app.py'],
    pathex=['.'],
    binaries=[],
    datas=[('ui', 'ui'), ('assets', 'assets'), ('locales', 'locales')],
    hiddenimports=['deps_manager', 'deps_hook', 'i18n', 'version', 'certifi'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='YT-MEDIA-DOWNLOADER',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=_CODESIGN_IDENTITY,
    entitlements_file=_ENTITLEMENTS_FILE,
    icon=['assets/YT-MEDIA-DOWNLOADER.icns'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='YT-MEDIA-DOWNLOADER',
)
app = BUNDLE(
    coll,
    name='YT-MEDIA-DOWNLOADER.app',
    icon='assets/YT-MEDIA-DOWNLOADER.icns',
    bundle_identifier='com.dnzpm.yt-media-downloader',
    info_plist={
        'CFBundleName': 'YT-MEDIA-DOWNLOADER',
        'CFBundleDisplayName': 'YT-MEDIA-DOWNLOADER',
        'CFBundleShortVersionString': _APP_VERSION,
        'CFBundleVersion': _APP_VERSION,
        'NSHumanReadableCopyright': '© DNZ — yt-dlp, FFmpeg, pywebview',
    },
)
