"""
Configuration settings for DialTutor
"""

import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    # Twilio
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')
    
    # AI Engine
    AI_ASR_MODEL = os.environ.get('AI_ASR_MODEL', 'tiny')  # tiny, small, medium, large
    AI_TTS_ENGINE = os.environ.get('AI_TTS_ENGINE', 'gtts')  # gtts or coqui
    AI_LANGUAGE = os.environ.get('AI_LANGUAGE', 'en')
    
    # OpenAI (if using LLM for response generation)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    
    # Call Settings
    MAX_TURNS_PER_CALL = int(os.environ.get('MAX_TURNS_PER_CALL', 3))
    RECORDING_MAX_LENGTH = int(os.environ.get('RECORDING_MAX_LENGTH', 20))
    RECORDING_TIMEOUT = int(os.environ.get('RECORDING_TIMEOUT', 3))
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.path.join(BASE_DIR, '..', 'logs', 'dialtutor.log')
    
    # Storage
    UPLOAD_FOLDER = os.path.join(BASE_DIR, '..', 'static', 'recordings')
    AUDIO_FOLDER = os.path.join(BASE_DIR, '..', 'static', 'audio')
    DATA_FOLDER = os.path.join(BASE_DIR, '..', 'data')
    
    # Features
    ENABLE_TRANSCRIPTION = True
    ENABLE_GRAMMAR_CHECK = True
    ENABLE_TTS = True
    ENABLE_ANALYTICS = True
    
    # CORS
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*')


class DevelopmentConfig(Config):
    """Development configuration"""
    
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False
    
    # Use local development settings
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', 'test_account_sid')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', 'test_auth_token')
    
    # Shorter limits for testing
    MAX_TURNS_PER_CALL = 3
    RECORDING_MAX_LENGTH = 20


class TestingConfig(Config):
    """Testing configuration"""
    
    DEBUG = True
    TESTING = True
    SESSION_COOKIE_SECURE = False
    
    # Mock credentials for testing
    TWILIO_ACCOUNT_SID = 'test_sid'
    TWILIO_AUTH_TOKEN = 'test_token'
    
    # Test settings
    MAX_TURNS_PER_CALL = 2
    ENABLE_TTS = False


class ProductionConfig(Config):
    """Production configuration"""
    
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    
    # Production must have valid credentials
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')
    
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        raise ValueError("Production requires TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN")
    
    # Better models for production
    AI_ASR_MODEL = os.environ.get('AI_ASR_MODEL', 'small')
    AI_TTS_ENGINE = os.environ.get('AI_TTS_ENGINE', 'coqui')
    
    # Longer sessions
    MAX_TURNS_PER_CALL = int(os.environ.get('MAX_TURNS_PER_CALL', 10))
