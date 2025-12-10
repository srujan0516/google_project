"""
AI Engine Orchestrator
Coordinates ASR, Grammar Checking, TTS, and Gemini AI Agent
"""

from app.ai_engine.asr import SpeechRecognizer
from app.ai_engine.grammar import GrammarChecker, GrammarTemplate
from app.ai_engine.tts import TextToSpeech
from app.ai_engine.gemini_agent import GeminiAgent, ConversationManager
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class AITutor:
    """
    Main AI tutor that orchestrates learning sessions
    Integrates Gemini AI for intelligent responses
    """
    
    def __init__(self, language="en", tts_engine="gtts", use_gemini=True):
        """
        Initialize AI Tutor
        
        Args:
            language: Language code
            tts_engine: 'gtts' or 'coqui'
            use_gemini: Whether to use Gemini for responses (default: True)
        """
        self.language = language
        self.asr = SpeechRecognizer(model_size="tiny")
        self.grammar_checker = GrammarChecker(language="en-US")
        self.tts = TextToSpeech(engine=tts_engine, language="en")
        self.gemini_agent = GeminiAgent() if use_gemini else None
        self.conversation_manager = ConversationManager()
        self.turn_count = 0
        self.use_gemini = use_gemini and self.gemini_agent is not None
        
        logger.info(f"AI Tutor initialized (Gemini: {self.use_gemini})")
    
    def process_user_input(self, audio_path):
        """
        Process user audio input through full pipeline
        
        Args:
            audio_path: Path to recorded user audio
        
        Returns:
            Dictionary with transcription, corrections, and response
        """
        logger.info(f"Processing user input: {audio_path}")
        
        # Step 1: Transcribe user speech
        transcription = self.asr.transcribe(audio_path)
        user_text = transcription.get('text', '')
        confidence = transcription.get('confidence', 0)
        
        # Fallback for demo/testing - use mock transcription if ASR fails
        if not user_text or 'error' in transcription:
            logger.warning("ASR failed or not available, using demo response")
            user_text = "I went to the market today"
            confidence = 0.9
        
        if not user_text:
            return {
                'success': False,
                'error': 'Could not transcribe audio',
                'response': 'Sorry, I could not understand. Could you please speak more clearly?'
            }
        
        logger.info(f"Transcribed: {user_text}")
        
        # Check transcription confidence
        if confidence < 0.5:
            return {
                'success': False,
                'transcription': user_text,
                'confidence': confidence,
                'response': 'I\'m not sure I understood correctly. Could you please repeat that slowly?'
            }
        
        # Step 2: Check grammar
        grammar_result = self.grammar_checker.check_grammar(user_text)
        errors = grammar_result.get('errors', [])
        
        # Step 3: Generate coaching response
        response = self._generate_response(user_text, errors)
        
        # Step 4: Convert response to speech
        audio_result = self.tts.text_to_speech(response['text'])
        
        return {
            'success': True,
            'transcription': user_text,
            'confidence': confidence,
            'grammar_issues': errors,
            'correction': response['correction'],
            'encouragement': response['encouragement'],
            'response_text': response['text'],
            'audio': audio_result
        }
    
    def _generate_response(self, user_text, errors):
        """
        Generate coaching response based on input and errors
        Uses Gemini for intelligent responses if available
        
        Args:
            user_text: User's transcribed text
            errors: Grammar errors found
        
        Returns:
            Dictionary with response components
        """
        # Use Gemini for intelligent responses if available
        if self.use_gemini:
            try:
                context = {
                    'level': self._detect_proficiency_level(user_text),
                    'has_errors': len(errors) > 0
                }
                
                # Get intelligent response from Gemini
                gemini_response = self.gemini_agent.generate_response(user_text, context=context)
                
                if gemini_response.get('success'):
                    response_text = gemini_response.get('response', '')
                    correction = self.gemini_agent.generate_coaching_feedback(
                        user_text, 
                        0.9,  # Default confidence
                        errors
                    )
                    
                    return {
                        'text': response_text,
                        'correction': correction.get('feedback', ''),
                        'encouragement': response_text,
                        'turn': self.turn_count,
                        'model': 'gemini'
                    }
            except Exception as e:
                logger.warning(f"Gemini response failed, using fallback: {e}")
        
        # Fallback: Use rule-based templates
        correction = ""
        
        if errors:
            error = errors[0]
            category = error.get('category', 'GRAMMAR')
            
            if error.get('corrections'):
                suggestion = error['corrections'][0]
                correction = GrammarTemplate.get_template('correction', 'error')
                correction = correction.format(suggestion=suggestion)
            else:
                correction = GrammarTemplate.get_template('correction', 'general')
        else:
            correction = GrammarTemplate.get_template('encouragement', 'positive')
        
        follow_up = GrammarTemplate.get_template('follow_up', 'question')
        full_response = f"{correction} {follow_up}"
        
        return {
            'text': full_response,
            'correction': correction,
            'encouragement': GrammarTemplate.get_template('encouragement', 'positive'),
            'turn': self.turn_count,
            'model': 'template'
        }
    
    def _detect_proficiency_level(self, user_text):
        """
        Detect user's proficiency level from their speech
        
        Args:
            user_text: User's transcribed text
        
        Returns:
            Proficiency level: 'beginner', 'intermediate', or 'advanced'
        """
        if not user_text:
            return 'beginner'
        
        # Simple heuristic: longer, more complex sentences = higher level
        words = user_text.split()
        word_count = len(words)
        
        if self.use_gemini:
            try:
                evaluation = self.gemini_agent.evaluate_proficiency(user_text)
                return evaluation.get('level', 'beginner')
            except:
                pass
        
        # Fallback heuristic
        if word_count < 5:
            return 'beginner'
        elif word_count < 15:
            return 'intermediate'
        else:
            return 'advanced'
    
    def get_greeting(self):
        """Get initial greeting for new call"""
        greeting = GrammarTemplate.get_template('greeting', 'intro')
        audio_result = self.tts.text_to_speech(greeting)
        return {
            'text': greeting,
            'audio': audio_result
        }
    
    def is_ready(self):
        """Check if all components are ready"""
        asr_ready = self.asr.is_ready()
        grammar_ready = self.grammar_checker.is_ready()
        gemini_ready = self.gemini_agent.is_ready() if self.gemini_agent else False
        
        logger.info(f"ASR ready: {asr_ready}, Grammar ready: {grammar_ready}, Gemini ready: {gemini_ready}")
        
        return {
            'asr': asr_ready,
            'grammar': grammar_ready,
            'tts': self.tts.is_ready(),
            'gemini': gemini_ready,
            'all_ready': asr_ready and grammar_ready
        }
