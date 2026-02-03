from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol

try:
    from playsound import playsound  # type: ignore[import]
except ImportError:
    playsound = None  # type: ignore[assignment]


class SoundPlayer(Protocol):
    """音再生のインターフェース。"""

    def play_tick(self) -> None:
        """10秒前からの毎秒の音。"""
        ...

    def play_final(self) -> None:
        """終了時の音。"""
        ...


@dataclass
class TkBellSoundPlayer:
    """
    Tkinter の bell() を使ったシンプルな実装。
    Tk の root（または任意の widget）を受け取る。
    """

    widget: "object"  # tk.Widget 相当（循環参照回避のため object としておく）

    def play_tick(self) -> None:
        try:
            self.widget.bell()
        except Exception:
            # 音が鳴らなくてもアプリは止めない
            pass

    def play_final(self) -> None:
        try:
            # 終了時は少し強調して複数回鳴らす
            for _ in range(3):
                self.widget.bell()
        except Exception:
            pass


@dataclass
class PlaysoundSoundPlayer:
    """
    playsound を使った実装。
    - playsound がインポートできない場合は何もしない安全設計。
    - ファイルパスはユーザーが指定する前提。
    """

    tick_sound_path: Optional[str] = None
    final_sound_path: Optional[str] = None

    def _safe_play(self, path: Optional[str]) -> None:
        if playsound is None:
            return
        if not path:
            return
        try:
            playsound(path)
        except Exception:
            # 音が鳴らなくてもアプリは止めない
            pass

    def play_tick(self) -> None:
        self._safe_play(self.tick_sound_path)

    def play_final(self) -> None:
        self._safe_play(self.final_sound_path)
