# Build on Windows (PyInstaller does not cross-compile):
#   cd packages\app
#   uv run --with pyinstaller pyinstaller MYOSIG.spec      ->  dist\Perplex.exe
import os
import sys

from PyInstaller.utils.hooks import collect_submodules

hidden = ["perplex_wire", "myosig_wire", "myosig_app.page_relay", "myosig_app.tray", "serial.tools.list_ports"]
for pkg in ("bleak", "pynput", "websockets"):
    hidden += collect_submodules(pkg)
if sys.platform == "win32":
    winrt = collect_submodules("winrt")  # bleak's Windows backend; without it the exe searches forever
    assert winrt, "winrt not installed in this environment: run from packages/app with uv"
    hidden += winrt

a = Analysis(
    [os.path.join(SPECPATH, "myosig_win.py")],
    pathex=[SPECPATH, os.path.join(SPECPATH, "..", "relay")],  # perplex_wire lives in packages/relay
    hiddenimports=hidden,
    excludes=["scipy", "pandas", "pyarrow", "matplotlib"],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, name="Perplex", console=False, upx=False,
          icon=os.path.join(SPECPATH, "perplex.ico"))  # python -m myosig_app.ui ico perplex.ico
