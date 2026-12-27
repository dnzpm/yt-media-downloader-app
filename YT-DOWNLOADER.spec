# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=[('ui', 'ui'), ('assets', 'assets')],
    hiddenimports=[],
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
    name='YT-DOWNLOADER',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/YT-DOWNLOADER.icns'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='YT-DOWNLOADER',
)
app = BUNDLE(
    coll,
    name='YT-DOWNLOADER.app',
    icon='assets/YT-DOWNLOADER.icns',
    bundle_identifier='com.donzepam.yt-downloader',
    info_plist={
        'CFBundleName': 'YT-DOWNLOADER',
        'CFBundleDisplayName': 'YT-DOWNLOADER',
        'CFBundleShortVersionString': '1.0.0-beta',
        'CFBundleVersion': '1.0.0-beta',
        'NSHumanReadableCopyright': '© DNZ — yt-dlp, FFmpeg, pywebview',
    },
)
