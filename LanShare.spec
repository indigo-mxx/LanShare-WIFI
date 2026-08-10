# -*- mode: python ; coding: utf-8 -*-
# 精简打包：排除 Conda 里常见但未使用的大型库，避免 Qt 多绑定冲突。

block_cipher = None

_excludes = [
    "PyQt5",
    "PySide6",
    "PyQt6",
    "PySide2",
    "IPython",
    "jupyter",
    "notebook",
    "matplotlib",
    "sphinx",
    "pytest",
    "black",
    "docutils",
    "numpy",
    "pandas",
    "scipy",
    "cv2",
    "zmq",
    "PIL",
    "tkinter.test",
]

a = Analysis(
    ["gui.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=["jinja2.ext"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=_excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="LanShare",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
