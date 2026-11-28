# PyInstaller packaging contract. The build script owns invocation and manifesting.
a = Analysis(['scripts/launch_desktop.py'], pathex=['src'])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, name='dmd-mask-optimizer', console=False)
coll = COLLECT(exe, a.binaries, a.datas, name='dmd-mask-optimizer')
