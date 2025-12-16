import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    DEBUG = os.environ.get('FLASK_DEBUG') or True
    TESTING = False

class TestConfig(Config):
    TESTING = True
    SECRET_KEY = 'test-secret-key'