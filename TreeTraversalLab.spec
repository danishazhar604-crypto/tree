# -*- mode: python ; coding: utf-8 -*-
block_cipher = None
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets')],
    hiddenimports=['PySide6.QtMultimedia'],
    cipher=block_cipher,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name='TreeTraversalLab',
    console=False,
    icon='assets/icons/app_icon.ico',
)
coll = COLLECT(
    exe, a.binaries, a.zipfiles, a.datas,
    name='TreeTraversalLab_Portable',
)
