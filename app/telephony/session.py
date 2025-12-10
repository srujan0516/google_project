"""
Call Session Management
Tracks and manages individual call sessions
"""

import json
import os
from datetime import datetime
from app.utils.logger import setup_logger
from app.utils.helpers import get_timestamp, save_json_file, load_json_file

logger = setup_logger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data')


class CallSession:
    """
    Represents a single call session with user
    """
    
    def __init__(self, call_sid, from_number, to_number):
        """
        Initialize call session
        
        Args:
            call_sid: Twilio call SID
            from_number: Caller's phone number
            to_number: Called number
        """
        self.call_sid = call_sid
        self.from_number = from_number
        self.to_number = to_number
        self.start_time = datetime.utcnow()
        self.start_timestamp = get_timestamp()
        self.end_time = None
        self.turn_count = 0
        self.user_inputs = []
        self.corrections = []
        self.status = "active"
        self.language_level = "beginner"
        self.session_file = os.path.join(DATA_DIR, f"session_{call_sid}.json")
        
        logger.info(f"CallSession created: {call_sid}")
    
    def add_user_input(self, audio_path, transcription, confidence, grammar_issues):
        """
        Record user input and analysis
        
        Args:
            audio_path: Path to recorded audio
            transcription: Transcribed text
            confidence: ASR confidence score
            grammar_issues: List of grammar errors found
        """
        self.turn_count += 1
        
        input_record = {
            'turn': self.turn_count,
            'timestamp': get_timestamp(),
            'audio_path': audio_path,
            'transcription': transcription,
            'confidence': confidence,
            'grammar_issues': grammar_issues,
            'length': len(transcription.split())  # Word count
        }
        
        self.user_inputs.append(input_record)
        logger.info(f"User input recorded for {self.call_sid} (Turn {self.turn_count})")
    
    def add_correction(self, original_text, corrected_text, feedback):
        """
        Record correction given to user
        
        Args:
            original_text: Original user text
            corrected_text: Corrected version
            feedback: Feedback message
        """
        correction_record = {
            'turn': self.turn_count,
            'timestamp': get_timestamp(),
            'original': original_text,
            'corrected': corrected_text,
            'feedback': feedback
        }
        
        self.corrections.append(correction_record)
    
    def set_language_level(self, level):
        """
        Update detected language proficiency level
        
        Args:
            level: 'beginner', 'intermediate', 'advanced'
        """
        self.language_level = level
        logger.info(f"Language level updated to {level} for {self.call_sid}")
    
    def end_session(self):
        """End the session and save data"""
        self.status = "completed"
        self.end_time = datetime.utcnow()
        self.save()
    
    def get_duration(self):
        """Get session duration in seconds"""
        if self.end_time:
            delta = self.end_time - self.start_time
            return delta.total_seconds()
        else:
            delta = datetime.utcnow() - self.start_time
            return delta.total_seconds()
    
    def to_dict(self):
        """Convert session to dictionary"""
        return {
            'call_sid': self.call_sid,
            'from_number': self.from_number,
            'to_number': self.to_number,
            'start_time': self.start_timestamp,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration_seconds': self.get_duration(),
            'turn_count': self.turn_count,
            'status': self.status,
            'language_level': self.language_level,
            'user_inputs': self.user_inputs,
            'corrections': self.corrections,
            'total_words_spoken': sum(inp['length'] for inp in self.user_inputs),
            'avg_confidence': self._calculate_avg_confidence()
        }
    
    def _calculate_avg_confidence(self):
        """Calculate average ASR confidence"""
        if not self.user_inputs:
            return 0
        
        total_confidence = sum(inp['confidence'] for inp in self.user_inputs)
        return total_confidence / len(self.user_inputs)
    
    def save(self):
        """Save session to file"""
        os.makedirs(DATA_DIR, exist_ok=True)
        save_json_file(self.session_file, self.to_dict())
        logger.info(f"Session saved: {self.session_file}")
    
    @staticmethod
    def load(call_sid):
        """Load session from file"""
        session_file = os.path.join(DATA_DIR, f"session_{call_sid}.json")
        data = load_json_file(session_file)
        
        if data:
            logger.info(f"Session loaded: {call_sid}")
            return data
        
        logger.warning(f"Session not found: {call_sid}")
        return None


class SessionManager:
    """
    Manages multiple call sessions
    """
    
    # In-memory session storage (in production, use Redis or database)
    _sessions = {}
    
    @classmethod
    def create_session(cls, call_sid, from_number, to_number):
        """Create a new call session"""
        session = CallSession(call_sid, from_number, to_number)
        cls._sessions[call_sid] = session
        return session
    
    @classmethod
    def get_session(cls, call_sid):
        """Get existing session"""
        return cls._sessions.get(call_sid)
    
    @classmethod
    def end_session(cls, call_sid):
        """End and save session"""
        session = cls._sessions.get(call_sid)
        if session:
            session.end_session()
            del cls._sessions[call_sid]
            return True
        return False
    
    @classmethod
    def get_active_sessions(cls):
        """Get all active sessions"""
        return {k: v for k, v in cls._sessions.items() if v.status == "active"}
    
    @classmethod
    def get_session_count(cls):
        """Get number of active sessions"""
        return len(cls._sessions)
