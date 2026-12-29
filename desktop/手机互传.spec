# 单 exe 打包：main.py 按参数区分启动器/桌面/服务，onefile 只产出 手机互传.exe
# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=['.', '../server'],
    binaries=[],
    datas=[],
    hiddenimports=['launcher', 'desktop_app', 'serve', 'ps_common', 'creds_store',
                   'ps_desktop_common', 'version', 'native_ui', 'segno',
                   'pystray', 'PIL.Image', 'PIL.ImageDraw'],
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
    a.binaries,
    a.datas,
    [],
    name='手机互传',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    icon='app.ico',
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
