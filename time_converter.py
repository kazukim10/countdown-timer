from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Tuple

JST = timezone(timedelta(hours=9))


@dataclass(frozen=True)
class TimeConverter:
    """タイムゾーン変換と時刻計算を担当するクラス。"""

    @staticmethod
    def now_jst() -> datetime:
        """現在の日本時間を返す。"""
        # time.time() を利用してエポック秒から生成（要件対応）
        epoch_seconds = time.time()
        return datetime.fromtimestamp(epoch_seconds, tz=JST)

    @staticmethod
    def build_target_jst(
        target_hms: Tuple[int, int, int],
        utc_offset_hours: int,
    ) -> datetime:
        """
        ユーザーが選択した UTC±X のローカル時刻（時分秒）を、
        日本時間の目標時刻（datetime, JST）に変換する。

        - 入力: (時, 分, 秒) は「UTC±X のローカル時刻」
        - 出力: JST の datetime
        - もしその時刻が「すでに過去」であれば、翌日扱いにする。
        """
        now_jst = TimeConverter.now_jst()

        # ユーザーが選んだタイムゾーン
        user_tz = timezone(timedelta(hours=utc_offset_hours))

        # 「ユーザーのタイムゾーンにおける今日の target_hms」
        target_hour, target_minute, target_second = target_hms
        candidate_in_user_tz = datetime(
            year=now_jst.year,
            month=now_jst.month,
            day=now_jst.day,
            hour=target_hour,
            minute=target_minute,
            second=target_second,
            tzinfo=user_tz,
        )

        # それを JST に変換
        candidate_in_jst = candidate_in_user_tz.astimezone(JST)

        # すでに過去なら翌日にする
        if candidate_in_jst <= now_jst:
            candidate_in_user_tz_next_day = candidate_in_user_tz + timedelta(
                days=1
            )
            candidate_in_jst = candidate_in_user_tz_next_day.astimezone(JST)

        return candidate_in_jst
