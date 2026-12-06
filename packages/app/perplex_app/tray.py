"""The Perplex icon in the Windows tray (notification area), with ctypes only.

A hidden window on its own thread owns the icon and runs a message loop. The Tk side calls set(), notify() and
close(), which only post messages to that thread. Clicks come back as on_open() / on_quit(), called on the tray
thread, so those callbacks must only queue work for Tk.

The glyph follows the taskbar: a white ring on a dark taskbar, an ink one on a light taskbar. Its core shows the
state (off grey, searching amber pulse, on green, error red). Left click or Enter opens the window; right click
opens a menu with the state, Open and Quit.
"""
from __future__ import annotations

import ctypes
import struct
import threading
import winreg
from ctypes import wintypes as W

user32 = ctypes.WinDLL("user32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, W.HWND, W.UINT, W.WPARAM, W.LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [("style", W.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int),
                ("hInstance", W.HINSTANCE), ("hIcon", W.HICON), ("hCursor", W.HANDLE), ("hbrBackground", W.HBRUSH),
                ("lpszMenuName", W.LPCWSTR), ("lpszClassName", W.LPCWSTR)]


class GUID(ctypes.Structure):
    _fields_ = [("Data1", W.DWORD), ("Data2", W.WORD), ("Data3", W.WORD), ("Data4", W.BYTE * 8)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [("cbSize", W.DWORD), ("hWnd", W.HWND), ("uID", W.UINT), ("uFlags", W.UINT), ("uCallbackMessage", W.UINT),
                ("hIcon", W.HICON), ("szTip", W.WCHAR * 128), ("dwState", W.DWORD), ("dwStateMask", W.DWORD),
                ("szInfo", W.WCHAR * 256), ("uVersion", W.UINT), ("szInfoTitle", W.WCHAR * 64), ("dwInfoFlags", W.DWORD),
                ("guidItem", GUID), ("hBalloonIcon", W.HICON)]


def _proto(dll, name, res, *args):
    f = getattr(dll, name)
    f.restype, f.argtypes = res, list(args)
    return f


RegisterClassW = _proto(user32, "RegisterClassW", W.ATOM, ctypes.POINTER(WNDCLASSW))
CreateWindowExW = _proto(user32, "CreateWindowExW", W.HWND, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, ctypes.c_int,
                         ctypes.c_int, ctypes.c_int, ctypes.c_int, W.HWND, W.HMENU, W.HINSTANCE, W.LPVOID)
DefWindowProcW = _proto(user32, "DefWindowProcW", LRESULT, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
DestroyWindow = _proto(user32, "DestroyWindow", W.BOOL, W.HWND)
GetMessageW = _proto(user32, "GetMessageW", W.BOOL, ctypes.POINTER(W.MSG), W.HWND, W.UINT, W.UINT)
TranslateMessage = _proto(user32, "TranslateMessage", W.BOOL, ctypes.POINTER(W.MSG))
DispatchMessageW = _proto(user32, "DispatchMessageW", LRESULT, ctypes.POINTER(W.MSG))
PostMessageW = _proto(user32, "PostMessageW", W.BOOL, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
PostQuitMessage = _proto(user32, "PostQuitMessage", None, ctypes.c_int)
RegisterWindowMessageW = _proto(user32, "RegisterWindowMessageW", W.UINT, W.LPCWSTR)
CreatePopupMenu = _proto(user32, "CreatePopupMenu", W.HMENU)
AppendMenuW = _proto(user32, "AppendMenuW", W.BOOL, W.HMENU, W.UINT, ctypes.c_size_t, W.LPCWSTR)
SetMenuDefaultItem = _proto(user32, "SetMenuDefaultItem", W.BOOL, W.HMENU, W.UINT, W.UINT)
TrackPopupMenu = _proto(user32, "TrackPopupMenu", W.BOOL, W.HMENU, W.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                        W.HWND, W.LPVOID)
DestroyMenu = _proto(user32, "DestroyMenu", W.BOOL, W.HMENU)
SetForegroundWindow = _proto(user32, "SetForegroundWindow", W.BOOL, W.HWND)
GetCursorPos = _proto(user32, "GetCursorPos", W.BOOL, ctypes.POINTER(W.POINT))
GetSystemMetrics = _proto(user32, "GetSystemMetrics", ctypes.c_int, ctypes.c_int)
CreateIconFromResourceEx = _proto(user32, "CreateIconFromResourceEx", W.HICON, ctypes.c_void_p, W.DWORD, W.BOOL,
                                  W.DWORD, ctypes.c_int, ctypes.c_int, W.UINT)
DestroyIcon = _proto(user32, "DestroyIcon", W.BOOL, W.HICON)
Shell_NotifyIconW = _proto(shell32, "Shell_NotifyIconW", W.BOOL, W.DWORD, ctypes.POINTER(NOTIFYICONDATAW))
GetModuleHandleW = _proto(kernel32, "GetModuleHandleW", W.HMODULE, W.LPCWSTR)

WM_NULL, WM_DESTROY, WM_CLOSE, WM_SETTINGCHANGE, WM_CONTEXTMENU, WM_USER, WM_APP = 0, 2, 0x10, 0x1A, 0x7B, 0x400, 0x8000
NIN_SELECT, NIN_KEYSELECT, NIN_BALLOONUSERCLICK = WM_USER, WM_USER + 1, WM_USER + 5
CALLBACK, UPDATE, BALLOON = WM_APP + 1, WM_APP + 2, WM_APP + 3
NIM_ADD, NIM_MODIFY, NIM_DELETE, NIM_SETVERSION = 0, 1, 2, 4
NIF_MESSAGE, NIF_ICON, NIF_TIP, NIF_INFO, NIF_SHOWTIP = 0x1, 0x2, 0x4, 0x10, 0x80
NIIF_USER, NIIF_NOSOUND, NIIF_LARGE_ICON = 0x4, 0x10, 0x20
MF_STRING, MF_GRAYED, MF_SEPARATOR = 0x0, 0x1, 0x800
TPM_RIGHTBUTTON, TPM_NONOTIFY, TPM_RETURNCMD = 0x2, 0x80, 0x100
SM_CXICON, SM_CXSMICON = 11, 49
OPEN, QUIT = 1, 2


def light_taskbar() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            return winreg.QueryValueEx(k, "SystemUsesLightTheme")[0] == 1
    except OSError:
        return False  # Windows 10/11 default: dark taskbar


def hicon(rgba: bytes, n: int):
    """An HICON from straight RGBA: a 32-bit DIB (bottom-up BGRA, then an empty AND mask), as in an .ico."""
    px = bytearray(rgba)
    px[0::4], px[2::4] = px[2::4], px[0::4]
    row = n * 4
    bgra = b"".join(bytes(px[y * row:(y + 1) * row]) for y in reversed(range(n)))
    mask = bytes((n + 31) // 32 * 4 * n)
    data = struct.pack("<IiiHHIIiiII", 40, n, 2 * n, 1, 32, 0, len(bgra), 0, 0, 0, 0) + bgra + mask
    buf = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    h = CreateIconFromResourceEx(buf, len(data), True, 0x00030000, n, n, 0)
    if not h:
        raise ctypes.WinError(ctypes.get_last_error())
    return h


class Tray:
    def __init__(self, frames, balloon_icon, tip: str, on_open, on_quit):
        """frames(n, light) -> {state: [rgba, ...]}; balloon_icon(n) -> rgba (the app icon, for notifications)."""
        self.frames, self.balloon_icon = frames, balloon_icon
        self.on_open, self.on_quit = on_open, on_quit
        self.state, self.tip, self.info = ("off", 0), tip, ("", "")
        self.icons: dict = {}
        self.big = None
        self.hwnd = self._taskbar_created = None
        self.light = light_taskbar()
        self._err: BaseException | None = None
        self._ready = threading.Event()
        self._thread = threading.Thread(target=self._run, name="tray", daemon=True)
        self._thread.start()
        if not self._ready.wait(10) or self._err or not self.hwnd:
            raise RuntimeError(f"tray did not start: {self._err}")

    # ---- called from the Tk thread
    def set(self, state: str, frame: int, tip: str) -> None:
        if ((state, frame), tip) == (self.state, self.tip):
            return
        self.state, self.tip = (state, frame), tip
        PostMessageW(self.hwnd, UPDATE, 0, 0)

    def notify(self, title: str, text: str) -> None:
        self.info = (title, text)
        PostMessageW(self.hwnd, BALLOON, 0, 0)

    def close(self) -> None:
        if self.hwnd:
            PostMessageW(self.hwnd, WM_CLOSE, 0, 0)
            self._thread.join(2)

    # ---- the tray thread
    def _run(self) -> None:
        try:
            hinst = GetModuleHandleW(None)
            self._proc = WNDPROC(self._wndproc)  # kept alive: Windows calls it for as long as the window lives
            wc = WNDCLASSW(lpfnWndProc=self._proc, hInstance=hinst, lpszClassName="PerplexTray")
            if not RegisterClassW(ctypes.byref(wc)) and ctypes.get_last_error() != 1410:  # 1410: already registered
                raise ctypes.WinError(ctypes.get_last_error())
            self.hwnd = CreateWindowExW(0, "PerplexTray", "Perplex tray", 0, 0, 0, 0, 0, None, None, hinst, None)
            if not self.hwnd:
                raise ctypes.WinError(ctypes.get_last_error())
            self._taskbar_created = RegisterWindowMessageW("TaskbarCreated")  # Explorer restarted: add the icon again
            self._build()
            self._add()
        except BaseException as e:  # noqa: BLE001 - reported to the constructor
            self._err = e
            self._ready.set()
            return
        self._ready.set()
        msg = W.MSG()
        while GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            TranslateMessage(ctypes.byref(msg))
            DispatchMessageW(ctypes.byref(msg))

    def _build(self) -> None:
        old = [h for hs in self.icons.values() for h in hs] + ([self.big] if self.big else [])
        n = GetSystemMetrics(SM_CXSMICON) or 16
        self.icons = {s: [hicon(f, n) for f in fs] for s, fs in self.frames(n, self.light).items()}
        nb = GetSystemMetrics(SM_CXICON) or 32
        self.big = hicon(self.balloon_icon(nb), nb)
        for h in old:
            DestroyIcon(h)

    def _nid(self, flags: int) -> NOTIFYICONDATAW:
        nid = NOTIFYICONDATAW()
        nid.cbSize, nid.hWnd, nid.uID, nid.uFlags, nid.uCallbackMessage = ctypes.sizeof(nid), self.hwnd, 1, flags, CALLBACK
        state, frame = self.state
        hs = self.icons.get(state) or self.icons["off"]
        nid.hIcon = hs[min(frame, len(hs) - 1)]
        nid.szTip = self.tip[:127]
        return nid

    def _add(self) -> None:
        nid = self._nid(NIF_MESSAGE | NIF_ICON | NIF_TIP | NIF_SHOWTIP)
        Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid))
        nid.uVersion = 4  # NOTIFYICON_VERSION_4: NIN_SELECT / NIN_KEYSELECT / WM_CONTEXTMENU, keyboard included
        Shell_NotifyIconW(NIM_SETVERSION, ctypes.byref(nid))

    def _menu(self, x: int, y: int) -> None:
        if not (x or y):
            pt = W.POINT()
            GetCursorPos(ctypes.byref(pt))
            x, y = pt.x, pt.y
        m = CreatePopupMenu()
        AppendMenuW(m, MF_STRING | MF_GRAYED, 0, self.tip)
        AppendMenuW(m, MF_SEPARATOR, 0, None)
        AppendMenuW(m, MF_STRING, OPEN, "Deschide Perplex")
        AppendMenuW(m, MF_STRING, QUIT, "Ieșire")
        SetMenuDefaultItem(m, OPEN, 0)
        SetForegroundWindow(self.hwnd)  # else the menu does not close when the user clicks elsewhere
        cmd = TrackPopupMenu(m, TPM_RETURNCMD | TPM_RIGHTBUTTON | TPM_NONOTIFY, x, y, 0, self.hwnd, None)
        PostMessageW(self.hwnd, WM_NULL, 0, 0)
        DestroyMenu(m)
        if cmd == OPEN:
            self.on_open()
        elif cmd == QUIT:
            self.on_quit()

    def _wndproc(self, hwnd, msg, wp, lp):
        try:
            if msg == CALLBACK:
                ev = lp & 0xFFFF
                if ev in (NIN_SELECT, NIN_KEYSELECT, NIN_BALLOONUSERCLICK):
                    self.on_open()
                elif ev == WM_CONTEXTMENU:
                    self._menu(ctypes.c_short(wp & 0xFFFF).value, ctypes.c_short((wp >> 16) & 0xFFFF).value)
                return 0
            if msg == UPDATE:
                Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(self._nid(NIF_ICON | NIF_TIP | NIF_SHOWTIP)))
                return 0
            if msg == BALLOON:
                nid = self._nid(NIF_INFO)
                nid.szInfoTitle, nid.szInfo = self.info[0][:63], self.info[1][:255]
                nid.dwInfoFlags, nid.hBalloonIcon = NIIF_USER | NIIF_LARGE_ICON | NIIF_NOSOUND, self.big
                Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))
                return 0
            if msg == self._taskbar_created:
                self._add()
                return 0
            if msg == WM_SETTINGCHANGE and light_taskbar() != self.light:  # the user switched light / dark
                self.light = light_taskbar()
                self._build()
                Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(self._nid(NIF_ICON)))
            if msg == WM_CLOSE:
                Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self._nid(0)))
                DestroyWindow(hwnd)
                return 0
            if msg == WM_DESTROY:
                for h in [h for hs in self.icons.values() for h in hs] + ([self.big] if self.big else []):
                    DestroyIcon(h)
                self.icons, self.big = {}, None
                PostQuitMessage(0)
                return 0
        except Exception as e:  # noqa: BLE001 - a callback must not raise into Windows
            print(f"tray: {type(e).__name__}: {e}")
        return DefWindowProcW(hwnd, msg, wp, lp)
