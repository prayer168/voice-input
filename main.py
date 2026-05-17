import json
import os
import sys
import threading
import time

from recorder import Recorder, State
from hotkey import HotkeyManager
from injector import inject_text
from overlay import Overlay
from tray import TrayIcon


def _base_dir() -> str:
    # 打包成 EXE 後，sys.executable 是 EXE 路徑；開發時用 __file__
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def load_config(filename="config.json") -> dict:
    path = os.path.join(_base_dir(), filename)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class App:
    def __init__(self):
        self.config = load_config()
        self.overlay = Overlay()

        self.recorder = Recorder(
            config=self.config,
            on_text=self._on_text,
            on_state_change=self._on_state_change,
            on_volume=self.overlay.update_volume,
        )

        self.hotkey = HotkeyManager(
            on_ctrl_down=self.recorder.start_manual,
            on_ctrl_up=self.recorder.stop_manual,
            on_escape=self.recorder.cancel,
        )

        self.tray = TrayIcon(on_quit=self.quit)

    def _on_text(self, text: str):
        if text:
            self.hotkey.suppress()
            try:
                inject_text(text)
            finally:
                self.hotkey.resume()

    def _on_state_change(self, state: State):
        self.overlay.update_state(state)

    def run(self):
        self.tray.start()
        self.hotkey.start()
        self.recorder.start()
        print("語音輸入法已啟動。")
        print("  Ctrl 單擊 → 開始 / 停止手動錄音")
        print("  Escape    → 取消錄音")
        print("  系統匣右鍵 → 結束")
        self.overlay.run()   # 主執行緒跑 tkinter 事件迴圈

    def quit(self):
        self.recorder.stop()
        self.hotkey.stop()
        self.tray.stop()
        self.overlay.quit()
        time.sleep(0.3)
        os._exit(0)   # 強制結束，確保所有執行緒都停止


if __name__ == "__main__":
    App().run()
