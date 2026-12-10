# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py','.\\BasicWidget.py', '.\\CodeWidget.py', '.\\code_est\\estimate.py', '.\\code_est\\estimator.py',".\\code_est\\__init__.py",'.\\config.py','.\\HashThread.py', '.\\hash_est\\estimator.py', '.\\hash_est\\param.py', '.\\hash_est\\picnic.py', '.\\IsogenyThread.py', '.\\Isogeny_est\\CSIDH.py', '.\\LatticeWidget.py', '.\\lattice_est\\estimator.py', '.\\lattice_est\\lwe.py', '.\\lattice_est\\nd.py', '.\\lattice_est\\primal.py', '.\\lattice_est\\reduction.py', '.\\lattice_est\\sis.py', '.\\lattice_est\\util.py', '.\\main.py','.\\makespec.py', '.\\MPWidget.py', '.\\MP_est\\formular_code.py'],
    pathex=[],
    binaries=[],
    datas= [('.\\demo.qss',"demo.qss")],
    hiddenimports=["lattice_est"],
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
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='main',
)
