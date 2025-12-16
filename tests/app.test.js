/**
 * @jest-environment jsdom
 */

// タイマー管理クラス
class PomodoroTimer {
    constructor() {
        this.interval = null;
        this.isRunning = false;
        this.updateInterval();
    }

    updateInterval() {
        if (this.interval) clearInterval(this.interval);
        this.interval = setInterval(() => this.updateTimer(), 1000);
    }

    async updateTimer() {
        try {
            const response = await fetch('/api/timer/status');
            const data = await response.json();

            this.updateDisplay(data);
            this.updateButtons(data.state);

            if (data.remaining === 0 && this.isRunning) {
                this.showNotification();
                this.isRunning = false;
            }
        } catch (error) {
            console.error('タイマー更新エラー:', error);
        }
    }

    updateDisplay(data) {
        // 時間表示
        const minutes = Math.floor(data.remaining / 60);
        const seconds = data.remaining % 60;
        document.getElementById('timer-display').textContent =
            `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;

        // フェーズ表示
        const phaseNames = {
            'work': '作業時間',
            'short_break': '短い休憩',
            'long_break': '長い休憩'
        };
        document.getElementById('phase-display').textContent = phaseNames[data.phase] || '作業時間';

        // プログレスバー
        this.updateProgress(data.remaining, data.phase);

        // サイクル数
        document.getElementById('cycles').textContent = data.completed_cycles;
    }

    updateProgress(remaining, phase) {
        const totalTimes = {
            'work': 25 * 60,
            'short_break': 5 * 60,
            'long_break': 15 * 60
        };
        const total = totalTimes[phase] || 25 * 60;
        const progress = ((total - remaining) / total) * 565.48; // SVG円周
        document.getElementById('progress-circle').style.strokeDashoffset = 565.48 - progress;
    }

    updateButtons(state) {
        const startBtn = document.getElementById('start-btn');
        const pauseBtn = document.getElementById('pause-btn');
        const resumeBtn = document.getElementById('resume-btn');
        const stopBtn = document.getElementById('stop-btn');

        startBtn.disabled = state === 'running';
        pauseBtn.disabled = state !== 'running';
        resumeBtn.style.display = state === 'paused' ? 'inline-block' : 'none';
        pauseBtn.style.display = state === 'paused' ? 'none' : 'inline-block';
    }

    async start() {
        try {
            const response = await fetch('/api/timer/start', { method: 'POST' });
            const data = await response.json();
            this.isRunning = true;
            this.updateDisplay(data);
        } catch (error) {
            console.error('スタートエラー:', error);
        }
    }

    async pause() {
        try {
            const response = await fetch('/api/timer/pause', { method: 'POST' });
            const data = await response.json();
            this.isRunning = false;
            this.updateDisplay(data);
        } catch (error) {
            console.error('ポーズエラー:', error);
        }
    }

    async resume() {
        try {
            const response = await fetch('/api/timer/resume', { method: 'POST' });
            const data = await response.json();
            this.isRunning = true;
            this.updateDisplay(data);
        } catch (error) {
            console.error('レジュームエラー:', error);
        }
    }

    async stop() {
        try {
            const response = await fetch('/api/timer/stop', { method: 'POST' });
            const data = await response.json();
            this.isRunning = false;
            this.updateDisplay(data);
        } catch (error) {
            console.error('ストップエラー:', error);
        }
    }

    showNotification() {
        // ブラウザ通知
        if ('Notification' in window && Notification.permission === 'granted') {
            new Notification('ポモドーロタイマー', {
                body: '時間です！',
                icon: '/static/favicon.ico'
            });
        }

        // UI通知
        const notification = document.getElementById('notification');
        notification.style.display = 'block';
        setTimeout(() => {
            notification.style.display = 'none';
        }, 3000);

        // 音声通知（オプション）
        const audio = new Audio('/static/notification.mp3');
        audio.play().catch(() => {}); // 音声ファイルがない場合は無視
    }
}

const fs = require('fs');
const path = require('path');

// Mock DOM elements
document.body.innerHTML = `
    <div id="timer-display">25:00</div>
    <div id="phase-display">作業時間</div>
    <span id="cycles">0</span>
    <button id="start-btn"></button>
    <button id="pause-btn"></button>
    <button id="resume-btn"></button>
    <button id="stop-btn"></button>
    <div id="notification"></div>
    <circle id="progress-circle"></circle>
`;

describe('PomodoroTimer', () => {
    let timer;

    beforeEach(() => {
        // Reset mocks
        fetch.mockClear();
        timer = new PomodoroTimer();
    });

    test('should initialize correctly', () => {
        expect(timer.isRunning).toBe(false);
        expect(timer.interval).toBeDefined();
    });

    test('should update display correctly', async () => {
        const mockData = {
            state: 'running',
            phase: 'work',
            remaining: 1500, // 25分
            completed_cycles: 2
        };

        fetch.mockResolvedValueOnce({
            json: () => Promise.resolve(mockData)
        });

        await timer.updateTimer();

        expect(document.getElementById('timer-display').textContent).toBe('25:00');
        expect(document.getElementById('phase-display').textContent).toBe('作業時間');
        expect(document.getElementById('cycles').textContent).toBe('2');
    });

    test('should start timer', async () => {
        const mockResponse = {
            status: 'started',
            phase: 'work',
            remaining: 1500
        };

        fetch.mockResolvedValueOnce({
            json: () => Promise.resolve(mockResponse)
        });

        await timer.start();

        expect(fetch).toHaveBeenCalledWith('/api/timer/start', { method: 'POST' });
        expect(timer.isRunning).toBe(true);
    });

    test('should pause timer', async () => {
        const mockResponse = { status: 'paused', remaining: 1200 };

        fetch.mockResolvedValueOnce({
            json: () => Promise.resolve(mockResponse)
        });

        await timer.pause();

        expect(fetch).toHaveBeenCalledWith('/api/timer/pause', { method: 'POST' });
        expect(timer.isRunning).toBe(false);
    });

    test('should show notification', () => {
        timer.showNotification();

        const notification = document.getElementById('notification');
        expect(notification.style.display).toBe('block');

        // Wait for timeout
        setTimeout(() => {
            expect(notification.style.display).toBe('none');
        }, 3100);
    });

    test('should update progress circle', () => {
        const circle = document.getElementById('progress-circle');
        timer.updateProgress(300, 'work'); // 残り5分 (25分中20分経過)

        // 25分中20分経過 = 80% progress
        const expectedOffset = 565.48 - (565.48 * 0.8);
        expect(circle.style.strokeDashoffset).toBe(expectedOffset.toString());
    });
});