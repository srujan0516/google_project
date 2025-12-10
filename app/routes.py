"""
Main application routes for DialTutor
Health checks, status endpoints, and general info
"""

from flask import Blueprint, jsonify
from app.utils.logger import setup_logger

main_bp = Blueprint('main', __name__)
logger = setup_logger(__name__)


@main_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'DialTutor',
        'message': 'AI-Powered Spoken English Learning System'
    }), 200


@main_bp.route('/status', methods=['GET'])
def status():
    """System status endpoint"""
    from app.ai_engine.engine import AITutor
    
    tutor = AITutor()
    ai_status = tutor.is_ready()
    
    return jsonify({
        'service': 'DialTutor',
        'version': '0.1.0',
        'phase': 'MVP Development',
        'status': 'operational',
        'ai_engine': ai_status
    }), 200


@main_bp.route('/info', methods=['GET'])
def info():
    """System information endpoint"""
    from app.ai_engine.engine import AITutor
    
    # Get AI Tutor instance to check Gemini status
    tutor = AITutor()
    status = tutor.is_ready()
    
    return jsonify({
        'name': 'DialTutor',
        'description': 'AI-driven spoken English learning system over phone calls',
        'target_users': ['students', 'rural_learners', 'msme_workers', 'job_seekers'],
        'accessibility': 'Works on any phone with voice capability',
        'features': [
            'Multi-turn conversational learning',
            'Real-time grammar correction',
            'Adaptive teaching',
            'Multiple concurrent calls',
            'No app or internet required'
        ],
        'tech_stack': {
            'telephony': 'Twilio Voice API',
            'backend': 'Python Flask + Gunicorn',
            'asr': 'OpenAI Whisper / SpeechRecognition',
            'grammar': 'LanguageTool',
            'tts': 'gTTS or Coqui TTS',
            'ai': 'Google Gemini API'
        },
        'ai_engine_status': status
    }), 200
