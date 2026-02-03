from __future__ import annotations

import tkinter as tk
import tkinter.ttk as ttk
from datetime import datetime
from typing import Optional

from countdown_timer import CountdownTimer
from sound_player import SoundPlayer, TkBellSoundPlayer
from time_converter import JST, TimeConverter


class CountdownApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        self.title("Countdown Timer with Timezone")
        self.resizable(False, False)

        style = ttk.Style()
        style.theme_use("classic")

        # ロジック関連
        self._timer: Optional[CountdownTimer] = None
        self._running: bool = False

        # サウンド
        self.sound_player: SoundPlayer = TkBellSoundPlayer(widget=self)

        # UI 構築
        self._build_widgets()

        self.update_idletasks()

        # 現在時刻表示の更新開始
        self._update_current_time_label()

    # ---------- UI 構築 ----------

    def _build_widgets(self) -> None:
        padding = {"padx": 10, "pady": 5}

        # 現在時刻（JST）
        current_frame = ttk.Frame(self)
        current_frame.grid(row=0, column=0, sticky="w", **padding)

        ttk.Label(current_frame, text="現在時刻 (JST):").grid(
            row=0, column=0, sticky="w"
        )
        self.current_time_var = tk.StringVar(value="--:--:--")
        ttk.Label(current_frame, textvariable=self.current_time_var).grid(
            row=0, column=1, sticky="w"
        )

        # タイムゾーン選択
        tz_frame = ttk.Frame(self)
        tz_frame.grid(row=1, column=0, sticky="w", **padding)

        ttk.Label(tz_frame, text="タイムゾーン (UTC±X):").grid(
            row=0, column=0, sticky="w"
        )

        self.tz_var = tk.StringVar()
        tz_values = [f"UTC{offset:+d}" for offset in range(-12, 15)]
        self.tz_combo = ttk.Combobox(
            tz_frame,
            textvariable=self.tz_var,
            values=tz_values,
            state="readonly",
            width=8,
        )
        self.tz_combo.grid(row=0, column=1, sticky="w")
        self.tz_combo.set("UTC+9")  # デフォルト日本時間

        # 時刻入力（スピンボックス）
        time_frame = ttk.Frame(self)
        time_frame.grid(row=2, column=0, sticky="w", **padding)

        ttk.Label(time_frame, text="設定時刻 (選択TZのローカル時刻):").grid(
            row=0, column=0, columnspan=3, sticky="w"
        )

        self.hour_var = tk.StringVar(value="00")
        self.minute_var = tk.StringVar(value="00")
        self.second_var = tk.StringVar(value="00")

        self.hour_spin = tk.Spinbox(
            time_frame,
            from_=0,
            to=23,
            wrap=True,
            textvariable=self.hour_var,
            width=3,
            format="%02.0f",
        )
        self.minute_spin = tk.Spinbox(
            time_frame,
            from_=0,
            to=59,
            wrap=True,
            textvariable=self.minute_var,
            width=3,
            format="%02.0f",
        )
        self.second_spin = tk.Spinbox(
            time_frame,
            from_=0,
            to=59,
            wrap=True,
            textvariable=self.second_var,
            width=3,
            format="%02.0f",
        )

        self.hour_spin.grid(row=1, column=0, sticky="w")
        ttk.Label(time_frame, text=":").grid(row=1, column=1, sticky="w")
        self.minute_spin.grid(row=1, column=2, sticky="w")
        ttk.Label(time_frame, text=":").grid(row=1, column=3, sticky="w")
        self.second_spin.grid(row=1, column=4, sticky="w")

        # カウントダウン表示
        countdown_frame = ttk.Frame(self)
        countdown_frame.grid(row=3, column=0, sticky="w", **padding)

        ttk.Label(countdown_frame, text="残り時間:").grid(
            row=0, column=0, sticky="w"
        )
        self.remaining_var = tk.StringVar(value="--:--:--")
        ttk.Label(
            countdown_frame,
            textvariable=self.remaining_var,
            font=("Helvetica", 16, "bold"),
        ).grid(row=0, column=1, sticky="w")

        # ボタン
        button_frame = ttk.Frame(self)
        button_frame.grid(row=4, column=0, sticky="w", **padding)

        self.start_button = ttk.Button(
            button_frame, text="開始", command=self._on_start
        )
        self.start_button.grid(row=0, column=0, sticky="w")

    # ---------- 現在時刻表示 ----------

    def _update_current_time_label(self) -> None:
        now_jst = TimeConverter.now_jst()
        self.current_time_var.set(now_jst.strftime("%Y-%m-%d %H:%M:%S"))
        self.after(500, self._update_current_time_label)

    # ---------- 開始ボタン ----------

    def _on_start(self) -> None:
        if self._running:
            return

        try:
            hour = int(self.hour_var.get())
            minute = int(self.minute_var.get())
            second = int(self.second_var.get())
        except ValueError:
            return

        if not (0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
            return

        tz_str = self.tz_var.get()  # 例: "UTC+9"
        try:
            utc_offset_hours = int(tz_str.replace("UTC", ""))
        except ValueError:
            utc_offset_hours = 9  # フォールバックで JST

        target_jst = TimeConverter.build_target_jst(
            target_hms=(hour, minute, second),
            utc_offset_hours=utc_offset_hours,
        )

        self._timer = CountdownTimer(
            target_time=target_jst,
            time_provider=lambda: datetime.now(tz=JST),
        )
        self._running = True
        self._tick()

    # ---------- カウントダウン更新 ----------

    def _tick(self) -> None:
        if not self._running or self._timer is None:
            return

        state = self._timer.update()

        # 残り時間表示を更新
        h = state.remaining_seconds // 3600
        m = (state.remaining_seconds % 3600) // 60
        s = state.remaining_seconds % 60
        self.remaining_var.set(f"{h:02d}:{m:02d}:{s:02d}")

        # 10秒前〜の beep
        if state.should_beep:
            self.sound_player.play_tick()

        # 終了
        if state.finished:
            self.sound_player.play_final()
            self._running = False
            return

        # 次の tick
        self.after(1000, self._tick)


if __name__ == "__main__":
    app = CountdownApp()
    app.mainloop()
