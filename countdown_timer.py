from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Optional

TimeProvider = Callable[[], datetime]


@dataclass
class CountdownState:
    remaining_seconds: int
    should_beep: bool
    finished: bool


@dataclass
class CountdownTimer:
    """
    カウントダウンの状態管理のみを担当するクラス。
    GUI や音再生には依存しない。
    """

    target_time: datetime
    time_provider: TimeProvider
    _last_remaining: Optional[int] = field(default=None, init=False)

    def update(self) -> CountdownState:
        """
        現在時刻から残り秒数を計算し、
        - 10秒前〜0秒の間で毎秒 beep するか
        - 終了したか
        を判定して返す。
        """
        now = self.time_provider()
        delta = self.target_time - now
        remaining_seconds = max(int(delta.total_seconds()), 0)

        finished = remaining_seconds == 0

        should_beep = False
        if self._last_remaining is None:
            # 初回
            should_beep = False
        else:
            # 10秒以下になってから、残り秒数が変化したタイミングで beep
            if (
                0 < remaining_seconds <= 10
                and remaining_seconds != self._last_remaining
            ):
                should_beep = True

        self._last_remaining = remaining_seconds

        return CountdownState(
            remaining_seconds=remaining_seconds,
            should_beep=should_beep,
            finished=finished,
        )
