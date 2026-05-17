import ctypes
import time
import pyperclip


def inject_text(text: str):
    if not text:
        return

    prev = pyperclip.paste()
    pyperclip.copy(text)
    time.sleep(0.05)

    # 用 Windows SendInput 模擬 Ctrl+V，不走 keyboard 鉤子，避免誤觸熱鍵
    _send_ctrl_v()
    time.sleep(0.1)
    pyperclip.copy(prev)


# --- Windows SendInput 實作 ---

KEYEVENTF_KEYUP   = 0x0002
VK_CONTROL        = 0x11
VK_V              = 0x56
INPUT_KEYBOARD    = 1


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk",         ctypes.c_ushort),
        ("wScan",       ctypes.c_ushort),
        ("dwFlags",     ctypes.c_ulong),
        ("time",        ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT)]
    _anonymous_ = ("_input",)
    _fields_   = [("type", ctypes.c_ulong), ("_input", _INPUT)]


def _send_ctrl_v():
    extra = ctypes.c_ulong(0)
    inputs = (INPUT * 4)(
        INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=VK_CONTROL, dwExtraInfo=ctypes.pointer(extra))),
        INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=VK_V,       dwExtraInfo=ctypes.pointer(extra))),
        INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=VK_V,       dwFlags=KEYEVENTF_KEYUP,
                            dwExtraInfo=ctypes.pointer(extra))),
        INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=VK_CONTROL, dwFlags=KEYEVENTF_KEYUP,
                            dwExtraInfo=ctypes.pointer(extra))),
    )
    ctypes.windll.user32.SendInput(4, inputs, ctypes.sizeof(INPUT))
