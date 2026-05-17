import threading
import pystray
from PIL import Image, ImageDraw


def _make_icon(color: str = "#e74c3c") -> Image.Image:
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # 外圈（深色背景圓）
    draw.ellipse([4, 4, size - 4, size - 4], fill="#2c3e50")
    # 麥克風圓點
    draw.ellipse([20, 20, size - 20, size - 20], fill=color)
    return img


class TrayIcon:
    def __init__(self, on_quit):
        self._on_quit = on_quit
        self._icon = pystray.Icon(
            name="VoiceInput",
            icon=_make_icon(),
            title="語音輸入法",
            menu=pystray.Menu(
                pystray.MenuItem("語音輸入法", None, enabled=False),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("結束", self._quit),
            ),
        )

    def start(self):
        threading.Thread(target=self._icon.run, daemon=True).start()

    def stop(self):
        self._icon.stop()

    def _quit(self, icon, item):
        self._on_quit()
