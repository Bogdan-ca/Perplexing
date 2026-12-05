"""Attack ladder helpers for the demo. Each one is something an AI agent could do; PERPLEX must catch it.

  python attacks.py type "raspunsul scris de AI"   after 3 s, types the text with SendInput (the OS marks it injected)
  python attacks.py click 5                        after 3 s, clicks 5 times where the cursor is (injected)
  python attacks.py move                           after 3 s, moves the cursor in a circle (injected)

Browser automation (Playwright, Selenium, an AI browser agent) is the other rung: it never touches the OS,
so the band sees nothing and the verifier marks the input "site_only".
"""
import ctypes
import math
import sys
import time
from ctypes import wintypes as wt

user32 = ctypes.WinDLL('user32', use_last_error=True)
ULONG_PTR = ctypes.c_size_t


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', ctypes.c_long), ('dy', ctypes.c_long), ('mouseData', wt.DWORD), ('dwFlags', wt.DWORD),
                ('time', wt.DWORD), ('dwExtraInfo', ULONG_PTR)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', wt.WORD), ('wScan', wt.WORD), ('dwFlags', wt.DWORD), ('time', wt.DWORD), ('dwExtraInfo', ULONG_PTR)]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [('uMsg', wt.DWORD), ('wParamL', wt.WORD), ('wParamH', wt.WORD)]


class _U(ctypes.Union):
    _fields_ = [('mi', MOUSEINPUT), ('ki', KEYBDINPUT), ('hi', HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [('type', wt.DWORD), ('u', _U)]


user32.SendInput.argtypes = [wt.UINT, ctypes.POINTER(INPUT), ctypes.c_int]


def send(*inputs):
    arr = (INPUT * len(inputs))(*inputs)
    return user32.SendInput(len(inputs), arr, ctypes.sizeof(INPUT))


def key_unicode(ch, up):
    return INPUT(1, _U(ki=KEYBDINPUT(0, ord(ch), 0x0004 | (0x0002 if up else 0), 0, 0)))  # KEYEVENTF_UNICODE (| KEYUP)


def mouse(flags, dx=0, dy=0):
    return INPUT(0, _U(mi=MOUSEINPUT(dx, dy, 0, flags, 0, 0)))


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd = sys.argv[1]
    print('in 3 s… (put the cursor / focus where the AI should act)')
    time.sleep(3)
    if cmd == 'type':
        for ch in sys.argv[2] if len(sys.argv) > 2 else 'Sunt un AI.':
            send(key_unicode(ch, False), key_unicode(ch, True))
            time.sleep(0.06)
    elif cmd == 'click':
        for _ in range(int(sys.argv[2]) if len(sys.argv) > 2 else 3):
            send(mouse(0x0002), mouse(0x0004))  # LEFTDOWN, LEFTUP
            time.sleep(0.4)
    elif cmd == 'move':
        for i in range(120):
            a = i / 120 * 2 * math.pi
            send(mouse(0x0001, int(6 * math.cos(a)), int(6 * math.sin(a))))  # MOVE (relative)
            time.sleep(0.01)
    print('done')


if __name__ == '__main__':
    main()
