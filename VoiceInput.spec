# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

block_cipher = None

ct2_datas, ct2_binaries, ct2_hiddenimports = collect_all('ctranslate2')
fw_datas,  fw_binaries,  fw_hiddenimports  = collect_all('faster_whisper')
tk_datas,  tk_binaries,  tk_hiddenimports  = collect_all('tokenizers')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=ct2_binaries + fw_binaries + tk_binaries,
    datas=[('config.json', '.')] + ct2_datas + fw_datas + tk_datas,
    hiddenimports=(
        ct2_hiddenimports + fw_hiddenimports + tk_hiddenimports + [
            'sounddevice', 'pyperclip', 'keyboard',
            'pystray', 'PIL', 'PIL.Image', 'PIL.ImageDraw',
            'numpy', 'tkinter',
        ]
    ),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='VoiceInput',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    uac_admin=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VoiceInput',
)
