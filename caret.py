import ctypes
from ctypes import wintypes


class GUITHREADINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize",       wintypes.DWORD),
        ("flags",        wintypes.DWORD),
        ("hwndActive",   wintypes.HWND),
        ("hwndFocus",    wintypes.HWND),
        ("hwndCapture",  wintypes.HWND),
        ("hwndMenuOwner",wintypes.HWND),
        ("hwndMoveSize", wintypes.HWND),
        ("hwndCaret",    wintypes.HWND),
        ("rcCaret",      wintypes.RECT),
    ]


def get_caret_screen_pos():
    """
    取得目前輸入游標的螢幕座標（左下角）。
    若取不到則 fallback 到滑鼠游標位置。
    """
    info = GUITHREADINFO(cbSize=ctypes.sizeof(GUITHREADINFO))
    ok = ctypes.windll.user32.GetGUIThreadInfo(0, ctypes.byref(info))
    if ok and info.hwndCaret:
        pt = wintypes.POINT(info.rcCaret.left, info.rcCaret.bottom)
        ctypes.windll.user32.ClientToScreen(info.hwndCaret, ctypes.byref(pt))
        return pt.x, pt.y

    pt = wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y
