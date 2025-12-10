"""
Text-to-Speech Module
Converts text responses to natural audio output
Supports both gTTS and Coqui TTS
"""

import os
import io
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# Try to import TTS libraries
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    logger.warning("gTTS not installed. Install via: pip install gtts")

try:
    from TTS.api import TTS
    COQUI_AVAILABLE = True
except ImportError:
    COQUI_AVAILABLE = False
    logger.warning("Coqui TTS not installed. Install via: pip install TTS")


class TextToSpeech:
    """
    Converts text to speech using gTTS or Coqui TTS
    """
    
    def __init__(self, engine="gtts", language="en", output_dir="static/audio"):
        """
        Initialize TTS engine
        
        Args:
            engine: 'gtts' or 'coqui'
            language: Language code
            output_dir: Directory to save audio files
        """
        self.engine = engine
        self.language = language
        self.output_dir = output_dir
        self.tts_instance = None
        
        os.makedirs(output_dir, exist_ok=True)
        
        if engine == "gtts" and GTTS_AVAILABLE:
            logger.info("Using gTTS for text-to-speech")
        elif engine == "coqui" and COQUI_AVAILABLE:
            logger.info("Initializing Coqui TTS (this may take time on first run)")
            try:
                # Use English model by default
                self.tts_instance = TTS(model_name="tts_models/en/ljspeech/glow-tts", 
                                       gpu=False)  # Set gpu=True if CUDA available
            except Exception as e:
                logger.error(f"Failed to initialize Coqui TTS: {e}")
                self.tts_instance = None
        else:
            logger.warning(f"TTS engine '{engine}' not available")
    
    def text_to_speech(self, text, filename=None):
        """
        Convert text to speech
        
        Args:
            text: Text to convert
            filename: Optional filename to save audio (without extension)
        
        Returns:
            Dictionary with audio file path or bytes
        """
        if not text or not isinstance(text, str):
            return {'error': 'Invalid text input', 'success': False}
        
        try:
            if self.engine == "gtts" and GTTS_AVAILABLE:
                return self._gtts_convert(text, filename)
            elif self.engine == "coqui" and self.tts_instance:
                return self._coqui_convert(text, filename)
            else:
                return self._mock_tts(text, filename)
        except Exception as e:
            logger.error(f"TTS conversion error: {e}")
            return {'error': str(e), 'success': False}
    
    def _gtts_convert(self, text, filename=None):
        """Convert using gTTS"""
        try:
            logger.debug(f"Converting text to speech (gTTS): {text[:50]}...")
            tts = gTTS(text=text, lang=self.language, slow=False)
            
            if filename:
                filepath = os.path.join(self.output_dir, f"{filename}.mp3")
                tts.save(filepath)
                logger.info(f"Audio saved: {filepath}")
                return {
                    'success': True,
                    'filepath': filepath,
                    'url': f"/static/audio/{filename}.mp3",
                    'engine': 'gtts'
                }
            else:
                # Return as bytes
                audio_bytes = io.BytesIO()
                tts.write_to_fp(audio_bytes)
                audio_bytes.seek(0)
                return {
                    'success': True,
                    'bytes': audio_bytes.getvalue(),
                    'engine': 'gtts'
                }
        except Exception as e:
            logger.error(f"gTTS error: {e}")
            raise
    
    def _coqui_convert(self, text, filename=None):
        """Convert using Coqui TTS"""
        try:
            logger.debug(f"Converting text to speech (Coqui): {text[:50]}...")
            
            if filename:
                filepath = os.path.join(self.output_dir, f"{filename}.wav")
                self.tts_instance.tts_to_file(text=text, file_path=filepath)
                logger.info(f"Audio saved: {filepath}")
                return {
                    'success': True,
                    'filepath': filepath,
                    'url': f"/static/audio/{filename}.wav",
                    'engine': 'coqui'
                }
            else:
                # Coqui TTS requires file output
                temp_file = os.path.join(self.output_dir, "temp.wav")
                self.tts_instance.tts_to_file(text=text, file_path=temp_file)
                with open(temp_file, 'rb') as f:
                    audio_bytes = f.read()
                os.remove(temp_file)
                return {
                    'success': True,
                    'bytes': audio_bytes,
                    'engine': 'coqui'
                }
        except Exception as e:
            logger.error(f"Coqui TTS error: {e}")
            raise
    
    def _mock_tts(self, text, filename=None):
        """Mock TTS for testing"""
        logger.warning("Using mock TTS - no audio generated")
        return {
            'success': True,
            'text': text,
            'mock': True,
            'engine': 'mock',
            'message': 'Install gtts or Coqui TTS for actual audio generation'
        }
    
    def is_ready(self):
        """Check if TTS is ready"""
        if self.engine == "gtts":
            return GTTS_AVAILABLE
        elif self.engine == "coqui":
            return COQUI_AVAILABLE and self.tts_instance is not None
        return False
