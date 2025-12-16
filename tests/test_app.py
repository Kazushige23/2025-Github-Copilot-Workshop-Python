import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index(client):
    """GET / のテスト"""
    rv = client.get('/')
    assert rv.status_code == 200
    assert 'ポモドーロタイマー' in rv.get_data(as_text=True)

def test_start_timer(client):
    """POST /api/timer/start のテスト"""
    rv = client.post('/api/timer/start')
    assert rv.status_code == 200
    json_data = rv.get_json()
    assert json_data['status'] == 'started'
    assert json_data['phase'] == 'work'
    assert json_data['remaining'] <= 1500