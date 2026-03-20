# -*- mode: python ; coding: utf-8 -*-
# EchoForge PyInstaller Spec File
# Build: pyinstaller build.spec

block_cipher = None

a = Analysis(
    ['echoforge_api.py'],
    pathex=[],
    binaries=[],
    datas=[('website', 'website')],
    hiddenimports=['flask', 'werkzeug', 'jinja2', 'click', 'itsdangerous'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='EchoForge-API',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
