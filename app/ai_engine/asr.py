"""
Automatic Speech Recognition (ASR) Module
Uses OpenAI Whisper for speech-to-text conversion
"""

import os
import json
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# Whisper is optional in development
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    logger.warning("Whisper not installed. Install via: pip install openai-whisper")


class SpeechRecognizer:
    """
    Handles speech recognition using Whisper
    """
    
    def __init__(self, model_size="tiny"):
        """
        Initialize speech recognizer
        
        Args:
            model_size: 'tiny', 'small', 'medium', 'large'
                       Use 'tiny' for speed, 'small' for better accuracy
        """
        global WHISPER_AVAILABLE
        
        self.model_size = model_size
        self.model = None
        self.whisper_available = WHISPER_AVAILABLE
        
        if self.whisper_available:
            try:
                logger.info(f"Loading Whisper model: {model_size}")
                self.model = whisper.load_model(model_size)
            except Exception as e:
                logger.error(f"Failed to load Whisper model: {e}")
                self.whisper_available = False
    
    def transcribe(self, audio_path, language="en"):
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file
            language: Language code (default: 'en' for English)
        
        Returns:
            Dictionary with 'text', 'confidence', and 'language'
        """
        if not os.path.exists(audio_path):
            logger.error(f"Audio file not found: {audio_path}")
            return {
                'text': '',
                'confidence': 0,
                'language': language,
                'error': 'Audio file not found'
            }
        
        if not self.whisper_available or self.model is None:
            logger.warning("Whisper not available, returning mock transcription")
            return self._mock_transcribe()
        
        try:
            logger.info(f"Transcribing audio: {audio_path}")
            result = self.model.transcribe(audio_path, language=language)
            
            return {
                'text': result.get('text', '').strip(),
                'confidence': result.get('confidence', 0.9),
                'language': language,
                'segments': result.get('segments', [])
            }
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return {
                'text': '',
                'confidence': 0,
                'language': language,
                'error': str(e)
            }
    
    def transcribe_stream(self, audio_bytes, language="en"):
        """
        Transcribe audio from bytes (for streaming)
        
        Args:
            audio_bytes: Audio data as bytes
            language: Language code
        
        Returns:
            Dictionary with transcription result
        """
        if not WHISPER_AVAILABLE or self.model is None:
            return self._mock_transcribe()
        
        try:
            # Note: Streaming transcription requires handling in real-time
            # This is a simplified version
            logger.info("Streaming transcription requested")
            return self._mock_transcribe()
        except Exception as e:
            logger.error(f"Streaming transcription error: {e}")
            return {
                'text': '',
                'confidence': 0,
                'language': language,
                'error': str(e)
            }
    
    @staticmethod
    def _mock_transcribe():
        """Mock transcription for testing without Whisper"""
        return {
            'text': 'This is a mock transcription. Please install and configure Whisper.',
            'confidence': 0.95,
            'language': 'en',
            'mock': True
        }
    
    def is_ready(self):
        """Check if recognizer is ready to use"""
        return WHISPER_AVAILABLE and self.model is not None
