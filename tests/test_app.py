"""
Test suite for DialTutor
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from app import create_app


@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app('testing')
    return app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


class TestHealthCheck:
    """Test health check endpoints"""
    
    def test_health_endpoint(self, client):
        """Test /health endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        assert response.json['status'] == 'healthy'
    
    def test_status_endpoint(self, client):
        """Test /status endpoint"""
        response = client.get('/status')
        assert response.status_code == 200
        assert response.json['service'] == 'DialTutor'
    
    def test_info_endpoint(self, client):
        """Test /info endpoint"""
        response = client.get('/info')
        assert response.status_code == 200
        assert 'features' in response.json


class TestAIEngine:
    """Test AI engine components"""
    
    def test_asr_availability(self):
        """Test speech recognizer"""
        from app.ai_engine.asr import SpeechRecognizer
        recognizer = SpeechRecognizer()
        assert recognizer is not None
    
    def test_grammar_checker(self):
        """Test grammar checker"""
        from app.ai_engine.grammar import GrammarChecker
        checker = GrammarChecker()
        result = checker.check_grammar("I are happy")
        assert 'errors' in result or 'mock' in result
    
    def test_tts_creation(self):
        """Test text-to-speech"""
        from app.ai_engine.tts import TextToSpeech
        tts = TextToSpeech(engine='gtts')
        assert tts is not None


class TestSessionManagement:
    """Test call session management"""
    
    def test_session_creation(self):
        """Test creating a call session"""
        from app.telephony.session import SessionManager
        
        session = SessionManager.create_session(
            'test_sid_123',
            '+1234567890',
            '+0987654321'
        )
        
        assert session is not None
        assert session.call_sid == 'test_sid_123'
        assert SessionManager.get_session('test_sid_123') is not None
    
    def test_session_end(self):
        """Test ending a call session"""
        from app.telephony.session import SessionManager
        
        SessionManager.create_session('test_sid_456', '+1111111111', '+2222222222')
        result = SessionManager.end_session('test_sid_456')
        
        assert result == True


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
