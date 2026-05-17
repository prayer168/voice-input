import time
import threading
import keyboard


class HotkeyManager:
    """
    用輪詢方式偵測 Ctrl 狀態，比 hook 事件更穩定。
    - 按住 Ctrl → on_ctrl_down
    - 放開 Ctrl → on_ctrl_up
    - Escape    → on_escape
    """

    POLL_INTERVAL = 0.02   # 20ms，足夠靈敏

    def __init__(self, on_ctrl_down, on_ctrl_up, on_escape):
        self._on_ctrl_down = on_ctrl_down
        self._on_ctrl_up   = on_ctrl_up
        self._on_escape    = on_escape

        self._running          = False
        self._suppressed       = False
        self._ctrl_was_pressed = False
        self._esc_was_pressed  = False
        self._lock             = threading.Lock()

    def start(self):
        self._running = True
        threading.Thread(target=self._poll_loop, daemon=True).start()

    def stop(self):
        self._running = False

    def suppress(self):
        """注入文字時暫停，防止 Ctrl+V 誤觸。"""
        with self._lock:
            self._suppressed       = True
            self._ctrl_was_pressed = False

    def resume(self):
        with self._lock:
            self._suppressed = False

    def _poll_loop(self):
        while self._running:
            try:
                ctrl_now = keyboard.is_pressed("ctrl")
                esc_now  = keyboard.is_pressed("esc")

                with self._lock:
                    suppressed   = self._suppressed
                    ctrl_was     = self._ctrl_was_pressed
                    esc_was      = self._esc_was_pressed

                # --- Escape ---
                if esc_now and not esc_was:
                    with self._lock:
                        self._esc_was_pressed = True
                    threading.Thread(target=self._on_escape, daemon=True).start()
                elif not esc_now and esc_was:
                    with self._lock:
                        self._esc_was_pressed = False

                # --- Ctrl（忽略 suppress 期間）---
                if not suppressed:
                    if ctrl_now and not ctrl_was:
                        with self._lock:
                            self._ctrl_was_pressed = True
                        threading.Thread(target=self._on_ctrl_down, daemon=True).start()
                    elif not ctrl_now and ctrl_was:
                        with self._lock:
                            self._ctrl_was_pressed = False
                        threading.Thread(target=self._on_ctrl_up, daemon=True).start()
                else:
                    # suppress 期間，追蹤 Ctrl 狀態但不觸發
                    with self._lock:
                        self._ctrl_was_pressed = ctrl_now

            except Exception:
                pass

            time.sleep(self.POLL_INTERVAL)
