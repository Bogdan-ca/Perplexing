"""The app icon, the tray frames and the .ico are drawn in code (ui.py); the tray itself is Windows-only (tray.py)."""
import struct
import sys

import pytest

from perplex_app import ui


def alpha(rgba: bytes, n: int, x: int, y: int) -> int:
    return rgba[(y * n + x) * 4 + 3]


@pytest.mark.parametrize("n", [16, 40, 48, 96])
def test_app_icon_is_a_tile_with_rounded_corners(n):
    px = ui.app_icon(n)
    assert len(px) == n * n * 4
    assert alpha(px, n, 0, 0) < 40  # the corner is cut by the rounding
    edge = 0 if n <= 24 else int(0.035 * n) + 1  # from 25 px the tile keeps a small margin, as Windows icons do
    assert alpha(px, n, n // 2, n // 2) == 255 and alpha(px, n, n // 2, edge) == 255
    assert edge == 0 or alpha(px, n, n // 2, 0) == 0


def test_tray_frames_cover_every_state_and_pulse_only_while_searching():
    for light in (True, False):
        fr = ui.tray_icons(20, light)
        assert set(fr) == set(ui.TRAY_STATES)
        assert len(fr["searching"]) == len(ui.PULSE) and all(len(fr[s]) == 1 for s in ("off", "on", "error"))
        for frames in fr.values():
            for f in frames:
                assert len(f) == 20 * 20 * 4 and alpha(f, 20, 0, 0) == 0  # drawn on nothing: the taskbar shows through
    dark, light = ui.tray_icon(20, "on", False), ui.tray_icon(20, "on", True)
    ring = (10 * 20 + 2) * 4  # a pixel on the ring, left of centre
    assert dark[ring] > 200 and light[ring] < 60  # white ring on a dark taskbar, ink ring on a light one


def test_ico_holds_every_size(tmp_path):
    p = tmp_path / "x.ico"
    ui.write_ico(str(p), sizes=(16, 32, 256))
    data = p.read_bytes()
    assert struct.unpack("<HHH", data[:6]) == (0, 1, 3)
    for i, n in enumerate((16, 32, 256)):
        w, h, *_, size, off = struct.unpack("<BBBBHHII", data[6 + 16 * i:22 + 16 * i])
        assert (w, h) == (n % 256, n % 256) and data[off:off + 8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows tray")
def test_tray_frames_become_windows_icons():
    from perplex_app import tray
    h = tray.hicon(ui.tray_icon(24, "searching", False, 0.55), 24)
    assert h
    assert tray.DestroyIcon(h)
