import time
from enum import Enum
from typing import Optional
from protocols import TimeProvider

class TimerState(Enum):
    """タイマーの状態"""
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"

class TimerService:
    """タイマーロジックサービスクラス"""

    # 定数
    WORK_DURATION = 25 * 60  # 25分（秒）
    SHORT_BREAK_DURATION = 5 * 60  # 5分
    LONG_BREAK_DURATION = 15 * 60  # 15分
    CYCLES_BEFORE_LONG_BREAK = 4

    def __init__(self, time_provider: Optional[TimeProvider] = None):
        self.time_provider = time_provider or DefaultTimeProvider()
        self.state = TimerState.STOPPED
        self.current_phase = "work"  # work, short_break, long_break
        self.remaining_time = self.WORK_DURATION
        self.start_time = 0.0
        self.completed_cycles = 0

    def start(self) -> None:
        """タイマーを開始"""
        if self.state == TimerState.STOPPED:
            self.start_time = self.time_provider.now()
        self.state = TimerState.RUNNING

    def pause(self) -> None:
        """タイマーを一時停止"""
        if self.state == TimerState.RUNNING:
            elapsed = self.time_provider.now() - self.start_time
            self.remaining_time -= elapsed
            self.state = TimerState.PAUSED

    def resume(self) -> None:
        """タイマーを再開"""
        if self.state == TimerState.PAUSED:
            self.start_time = self.time_provider.now()
            self.state = TimerState.RUNNING

    def stop(self) -> None:
        """タイマーを停止・リセット"""
        self.state = TimerState.STOPPED
        self._reset_to_work()

    def update(self) -> bool:
        """タイマーを更新し、終了したらTrueを返す"""
        if self.state != TimerState.RUNNING:
            return False

        elapsed = self.time_provider.now() - self.start_time
        if elapsed >= self.remaining_time:
            self._complete_phase()
            return True
        return False

    def get_remaining_time(self) -> int:
        """残り時間を秒で返す"""
        if self.state == TimerState.RUNNING:
            elapsed = self.time_provider.now() - self.start_time
            return max(0, int(self.remaining_time - elapsed))
        return int(self.remaining_time)

    def get_state(self) -> TimerState:
        """現在の状態を返す"""
        return self.state

    def get_current_phase(self) -> str:
        """現在のフェーズを返す"""
        return self.current_phase

    def _complete_phase(self) -> None:
        """フェーズ完了時の処理"""
        if self.current_phase == "work":
            self.completed_cycles += 1
            if self.completed_cycles % self.CYCLES_BEFORE_LONG_BREAK == 0:
                self.current_phase = "long_break"
                self.remaining_time = self.LONG_BREAK_DURATION
            else:
                self.current_phase = "short_break"
                self.remaining_time = self.SHORT_BREAK_DURATION
        else:
            self._reset_to_work()

        self.state = TimerState.STOPPED

    def _reset_to_work(self) -> None:
        """作業フェーズにリセット"""
        self.current_phase = "work"
        self.remaining_time = self.WORK_DURATION

class DefaultTimeProvider:
    """デフォルトの時間提供クラス"""
    def now(self) -> float:
        return time.time()

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)