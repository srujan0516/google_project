"""
Grammar Correction Module
Uses LanguageTool for grammar and style checking
"""

import json
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# LanguageTool is optional
try:
    from language_tool_python import LanguageTool
    LANGUAGE_TOOL_AVAILABLE = True
except ImportError:
    LANGUAGE_TOOL_AVAILABLE = False
    logger.warning("language-tool-python not installed. Install via: pip install language-tool-python")


class GrammarChecker:
    """
    Checks and corrects grammar using LanguageTool
    """
    
    def __init__(self, language="en-US"):
        """
        Initialize grammar checker
        
        Args:
            language: Language code (e.g., 'en-US', 'en-GB')
        """
        self.language = language
        self.tool = None
        
        if LANGUAGE_TOOL_AVAILABLE:
            try:
                logger.info(f"Initializing LanguageTool for {language}")
                self.tool = LanguageTool(language)
            except Exception as e:
                logger.error(f"Failed to initialize LanguageTool: {e}")
    
    def check_grammar(self, text):
        """
        Check grammar and style issues
        
        Args:
            text: Text to check
        
        Returns:
            Dictionary with issues and suggestions
        """
        if not text or not isinstance(text, str):
            return {'errors': [], 'corrected_text': text, 'issue_count': 0}
        
        if not LANGUAGE_TOOL_AVAILABLE or self.tool is None:
            logger.warning("LanguageTool not available, returning mock results")
            return self._mock_check()
        
        try:
            logger.debug(f"Checking grammar: {text[:50]}...")
            matches = self.tool.check(text)
            
            errors = []
            for match in matches:
                errors.append({
                    'message': match.message,
                    'offset': match.offset,
                    'length': match.length,
                    'category': match.category,
                    'corrections': match.replacements[:3] if match.replacements else []
                })
            
            return {
                'errors': errors,
                'issue_count': len(errors),
                'original_text': text,
                'language': self.language
            }
        except Exception as e:
            logger.error(f"Grammar check error: {e}")
            return {'errors': [], 'corrected_text': text, 'error': str(e)}
    
    def get_corrected_text(self, text):
        """
        Get auto-corrected text
        
        Args:
            text: Original text
        
        Returns:
            Corrected text with best suggestions applied
        """
        if not LANGUAGE_TOOL_AVAILABLE or self.tool is None:
            return text
        
        try:
            corrected = self.tool.correct(text)
            return corrected
        except Exception as e:
            logger.error(f"Auto-correction error: {e}")
            return text
    
    @staticmethod
    def _mock_check():
        """Mock grammar check for testing"""
        return {
            'errors': [
                {
                    'message': 'Example grammar issue',
                    'offset': 0,
                    'length': 5,
                    'category': 'GRAMMAR',
                    'corrections': ['corrected_word']
                }
            ],
            'issue_count': 1,
            'mock': True
        }
    
    def is_ready(self):
        """Check if grammar checker is ready"""
        return LANGUAGE_TOOL_AVAILABLE and self.tool is not None


class GrammarTemplate:
    """
    Rule-based grammar correction and response templates
    """
    
    # Grammar error templates
    GRAMMAR_TEMPLATES = {
        'tense_error': 'I noticed you used past tense. Try using {suggestion}',
        'article_error': 'In English, we usually say "{suggestion}" instead of "{original}"',
        'word_order': 'The correct word order would be: {suggestion}',
        'preposition': 'The correct preposition is: {suggestion}',
        'subject_verb_agreement': 'The verb should agree with the subject. Try: {suggestion}',
    }
    
    # Coaching templates
    COACHING_TEMPLATES = {
        'greeting': [
            'Hello! Welcome to DialTutor. Today we\'ll practice English conversation.',
            'Hi there! I\'m your AI English tutor. Let\'s have a short conversation.',
            'Welcome to DialTutor. Can you tell me how your day was?'
        ],
        'follow_up': [
            'That\'s great! Can you tell me more about {topic}?',
            'Interesting! What happened next?',
            'I see. Did anything else happen?'
        ],
        'correction': [
            'Good effort! A better way to say that would be: {suggestion}',
            'You\'re close! Native speakers would say: {suggestion}',
            'Perfect! Just a small correction: {suggestion}'
        ],
        'encouragement': [
            'You\'re doing great! Keep practicing.',
            'Excellent! Your pronunciation is improving.',
            'Well done! That was much better.'
        ]
    }
    
    @staticmethod
    def get_template(category, template_type):
        """Get a template for coaching"""
        templates = GrammarTemplate.COACHING_TEMPLATES.get(category, [])
        if isinstance(templates, list):
            import random
            return random.choice(templates)
        return templates
