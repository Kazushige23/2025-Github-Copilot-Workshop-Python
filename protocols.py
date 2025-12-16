from typing import Protocol
from abc import ABC, abstractmethod

class TimeProvider(Protocol):
    """時間提供インターフェース（テスト用モック可能）"""
    def now(self) -> float:
        """現在の時間を返す（秒）"""
        ...

    def sleep(self, seconds: float) -> None:
        """指定秒数待機"""
        ...