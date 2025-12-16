from flask import Flask, render_template, request, jsonify
from config import Config
from services.timer_service import TimerService

app = Flask(__name__)
app.config.from_object(Config)

# グローバルタイマーサービス（セッション管理用）
timer_service = TimerService()

@app.route('/')
def index():
    """メインUIを表示"""
    return render_template('index.html')

@app.route('/api/timer/start', methods=['POST'])
def start_timer():
    """タイマー開始"""
    timer_service.start()
    return jsonify({
        'status': 'started',
        'phase': timer_service.get_current_phase(),
        'remaining': timer_service.get_remaining_time()
    })

@app.route('/api/timer/pause', methods=['POST'])
def pause_timer():
    """タイマー一時停止"""
    timer_service.pause()
    return jsonify({
        'status': 'paused',
        'remaining': timer_service.get_remaining_time()
    })

@app.route('/api/timer/resume', methods=['POST'])
def resume_timer():
    """タイマー再開"""
    timer_service.resume()
    return jsonify({
        'status': 'resumed',
        'remaining': timer_service.get_remaining_time()
    })

@app.route('/api/timer/stop', methods=['POST'])
def stop_timer():
    """タイマー停止"""
    timer_service.stop()
    return jsonify({
        'status': 'stopped',
        'phase': timer_service.get_current_phase(),
        'remaining': timer_service.get_remaining_time()
    })

@app.route('/api/timer/status', methods=['GET'])
def get_timer_status():
    """タイマー状態取得"""
    return jsonify({
        'state': timer_service.get_state().value,
        'phase': timer_service.get_current_phase(),
        'remaining': timer_service.get_remaining_time(),
        'completed_cycles': timer_service.completed_cycles
    })

if __name__ == '__main__':
    app.run(debug=app.config['DEBUG'])
