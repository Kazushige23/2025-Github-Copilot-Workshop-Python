import pytest
from unittest.mock import Mock
from services.timer_service import TimerService, TimerState

class MockTimeProvider:
    """モック時間提供クラス"""
    def __init__(self, initial_time=0.0):
        self.current_time = initial_time

    def now(self):
        return self.current_time

    def advance(self, seconds):
        self.current_time += seconds

@pytest.fixture
def mock_time():
    return MockTimeProvider()

@pytest.fixture
def timer_service(mock_time):
    return TimerService(time_provider=mock_time)

def test_timer_initial_state(timer_service):
    """初期状態のテスト"""
    assert timer_service.get_state() == TimerState.STOPPED
    assert timer_service.get_current_phase() == "work"
    assert timer_service.get_remaining_time() == 25 * 60  # 25分

def test_timer_start(timer_service, mock_time):
    """タイマー開始のテスト"""
    timer_service.start()
    assert timer_service.get_state() == TimerState.RUNNING
    assert mock_time.now() == timer_service.start_time

def test_timer_pause_and_resume(timer_service, mock_time):
    """一時停止と再開のテスト"""
    timer_service.start()
    mock_time.advance(10)  # 10秒経過
    timer_service.pause()
    assert timer_service.get_state() == TimerState.PAUSED
    remaining_before_resume = timer_service.get_remaining_time()

    timer_service.resume()
    assert timer_service.get_state() == TimerState.RUNNING
    assert timer_service.get_remaining_time() == remaining_before_resume

def test_timer_complete_work_phase(timer_service, mock_time):
    """作業フェーズ完了のテスト"""
    timer_service.start()
    mock_time.advance(25 * 60)  # 25分経過
    completed = timer_service.update()
    assert completed is True
    assert timer_service.get_current_phase() == "short_break"
    assert timer_service.get_remaining_time() == 5 * 60  # 5分

def test_timer_complete_cycle(timer_service, mock_time):
    """4サイクル後の長い休憩テスト"""
    for cycle in range(4):
        # 作業フェーズ
        timer_service.start()
        mock_time.advance(25 * 60)  # 作業完了
        timer_service.update()  # 休憩開始
        # 休憩フェーズ
        timer_service.start()
        if cycle < 3:
            mock_time.advance(5 * 60)  # 短い休憩完了
        else:
            mock_time.advance(15 * 60)  # 長い休憩完了（4サイクル目）
        timer_service.update()  # 作業開始

    assert timer_service.completed_cycles == 4
    assert timer_service.get_current_phase() == "work"  # 長い休憩後に作業に戻る

def test_long_break_after_four_cycles(timer_service, mock_time):
    """4サイクル後に長い休憩が発生するテスト"""
    # 3サイクル完了
    for _ in range(3):
        timer_service.start()
        mock_time.advance(25 * 60)
        timer_service.update()
        timer_service.start()
        mock_time.advance(5 * 60)
        timer_service.update()

    # 4サイクル目の作業
    timer_service.start()
    mock_time.advance(25 * 60)
    timer_service.update()

    assert timer_service.get_current_phase() == "long_break"
    assert timer_service.get_remaining_time() == 15 * 60

def test_timer_stop(timer_service):
    """タイマー停止のテスト"""
    timer_service.start()
    timer_service.stop()
    assert timer_service.get_state() == TimerState.STOPPED
    assert timer_service.get_current_phase() == "work"