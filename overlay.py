import random
import tkinter as tk
from recorder import State
from caret import get_caret_screen_pos

_STATE_CONFIG = {
    State.IDLE:             {"visible": False, "text": "",     "color": "#ff5f57"},
    State.VAD_RECORDING:    {"visible": True,  "text": "VAD", "color": "#ff5f57"},
    State.MANUAL_RECORDING: {"visible": True,  "text": "REC", "color": "#ff5f57"},
    State.TRANSCRIBING:     {"visible": True,  "text": "...", "color": "#f7a600"},
}

NUM_BARS  = 16
BAR_W     = 3
BAR_GAP   = 2
BAR_MAX_H = 24
BAR_MIN_H = 2
CANVAS_W  = NUM_BARS * (BAR_W + BAR_GAP) - BAR_GAP
PAD_X     = 12
PAD_Y     = 6
OFFSET_Y  = 8   # 游標下方距離


class Overlay:
    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.93)
        self.root.configure(bg="#1c1c1e")

        # 上排：狀態文字
        self._label = tk.Label(
            self.root, text="", bg="#1c1c1e", fg="#ffffff",
            font=("Segoe UI", 8, "bold"), padx=PAD_X, pady=PAD_Y,
        )
        self._label.pack()

        # 下排：音量條
        self._canvas = tk.Canvas(
            self.root, width=CANVAS_W, height=BAR_MAX_H,
            bg="#1c1c1e", highlightthickness=0,
        )
        self._canvas.pack(padx=PAD_X, pady=(0, PAD_Y))

        self._bar_ids = []
        for i in range(NUM_BARS):
            x0 = i * (BAR_W + BAR_GAP)
            x1 = x0 + BAR_W
            bid = self._canvas.create_rectangle(
                x0, BAR_MAX_H - BAR_MIN_H, x1, BAR_MAX_H,
                fill="#ff5f57", outline="",
            )
            self._bar_ids.append(bid)

        self._smoothed   = [0.0] * NUM_BARS
        self._target_vol = 0.0
        self._bar_color  = "#ff5f57"
        self._recording  = False
        self._visible    = False

        self.root.withdraw()
        self._tick()

    # --- 公開介面 ---

    def update_state(self, state: State):
        self.root.after(0, self._apply_state, state)

    def update_volume(self, rms: float):
        self._target_vol = min(rms / 0.08, 1.0)

    # --- 內部 ---

    def _apply_state(self, state: State):
        cfg = _STATE_CONFIG.get(state, {"visible": False})
        self._visible   = cfg["visible"]
        self._recording = self._visible and state != State.TRANSCRIBING
        self._bar_color = cfg.get("color", "#ff5f57")

        if self._visible:
            self._label.config(text=cfg["text"], fg=cfg["color"])
            self._reposition()
            self.root.deiconify()
        else:
            self._target_vol = 0.0
            self.root.withdraw()

    def _reposition(self):
        """將視窗定位在目前輸入游標下方。"""
        try:
            cx, cy = get_caret_screen_pos()
        except Exception:
            cx, cy = 20, 40

        sw = self.root.winfo_screenwidth()
        win_w = CANVAS_W + PAD_X * 2
        x = min(cx, sw - win_w - 10)
        y = cy + OFFSET_Y
        self.root.geometry(f"+{x}+{y}")

    def _tick(self):
        if self._visible:
            self._reposition()   # 跟隨游標位移

        for i, bid in enumerate(self._bar_ids):
            if self._recording:
                variation = random.uniform(0.5, 1.0)
                target = self._target_vol * variation
            else:
                # 辨識中：小幅待機波動
                target = random.uniform(0.05, 0.15)

            self._smoothed[i] += (target - self._smoothed[i]) * 0.4
            h = max(BAR_MIN_H, int(self._smoothed[i] * BAR_MAX_H))
            x0 = i * (BAR_W + BAR_GAP)
            self._canvas.coords(bid, x0, BAR_MAX_H - h, x0 + BAR_W, BAR_MAX_H)
            self._canvas.itemconfig(bid, fill=self._bar_color)

        self.root.after(60, self._tick)

    def run(self):
        self.root.mainloop()

    def quit(self):
        self.root.quit()
