"""
Gemini AI Agent Module
Uses Google Gemini API for intelligent conversational responses
Provides context-aware coaching and real-time feedback
"""

import os
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# Try to import Gemini
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("google-generativeai not installed. Install via: pip install google-generativeai")


class GeminiAgent:
    """
    Intelligent speaking agent using Google Gemini API
    Provides context-aware responses for English learning
    """
    
    def __init__(self, api_key=None):
        """
        Initialize Gemini Agent
        
        Args:
            api_key: Google Gemini API key (or from GEMINI_API_KEY env var)
        """
        self.api_key = api_key or os.environ.get('GEMINI_API_KEY')
        self.client = None
        self.model = None
        self.conversation_history = {}
        
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found in environment variables")
            return
        
        if GEMINI_AVAILABLE:
            try:
                logger.info("Initializing Gemini API")
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                logger.info("Gemini API initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini API: {e}")
                self.model = None
    
    def generate_response(self, user_text, user_id=None, context=None):
        """
        Generate intelligent response using Gemini
        
        Args:
            user_text: User's transcribed text
            user_id: Unique user identifier (for conversation history)
            context: Additional context (proficiency level, topic, etc.)
        
        Returns:
            Dictionary with response and metadata
        """
        if not self.model:
            logger.warning("Gemini model not available, using fallback")
            return self._fallback_response(user_text)
        
        try:
            # Build conversation context
            prompt = self._build_prompt(user_text, context)
            
            logger.debug(f"Generating response for: {user_text[:50]}...")
            
            # Generate response using Gemini
            response = self.model.generate_content(prompt)
            
            if response.text:
                return {
                    'success': True,
                    'response': response.text,
                    'user_input': user_text,
                    'model': 'gemini-pro',
                    'language_level': context.get('level', 'beginner') if context else 'beginner'
                }
            else:
                logger.warning("Empty response from Gemini")
                return self._fallback_response(user_text)
        
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return self._fallback_response(user_text)
    
    def generate_coaching_feedback(self, user_text, transcription_confidence, grammar_issues):
        """
        Generate personalized coaching feedback
        
        Args:
            user_text: User's transcribed text
            transcription_confidence: ASR confidence score
            grammar_issues: List of grammar errors
        
        Returns:
            Coaching feedback and suggestions
        """
        if not self.model:
            logger.warning("Gemini model not available")
            return self._fallback_feedback(grammar_issues)
        
        try:
            context = {
                'user_text': user_text,
                'confidence': transcription_confidence,
                'grammar_errors': grammar_issues
            }
            
            prompt = self._build_feedback_prompt(context)
            
            response = self.model.generate_content(prompt)
            
            return {
                'success': True,
                'feedback': response.text,
                'corrections': [e.get('corrections', []) for e in grammar_issues],
                'encouragement_level': 'high' if transcription_confidence > 0.8 else 'medium'
            }
        
        except Exception as e:
            logger.error(f"Error generating feedback: {e}")
            return self._fallback_feedback(grammar_issues)
    
    def create_follow_up_question(self, user_text, context=None):
        """
        Generate intelligent follow-up questions
        
        Args:
            user_text: User's previous response
            context: Conversation context
        
        Returns:
            Follow-up question
        """
        if not self.model:
            return "Can you tell me more about that?"
        
        try:
            prompt = f"""You are an English tutor having a conversation with a learner. 
            The learner just said: "{user_text}"
            
            Generate a natural follow-up question to keep the conversation going and help them practice English.
            The question should be friendly, encouraging, and appropriate for their level.
            Keep the question short (under 20 words).
            Only respond with the question, nothing else."""
            
            response = self.model.generate_content(prompt)
            return response.text if response.text else "Can you tell me more about that?"
        
        except Exception as e:
            logger.error(f"Error generating follow-up: {e}")
            return "That's great! Can you tell me more?"
    
    def evaluate_proficiency(self, user_text):
        """
        Evaluate user's English proficiency level
        
        Args:
            user_text: User's spoken text
        
        Returns:
            Proficiency evaluation
        """
        if not self.model:
            return {'level': 'beginner', 'score': 0}
        
        try:
            prompt = f"""Analyze this English text and determine the speaker's proficiency level.
            Text: "{user_text}"
            
            Respond in JSON format:
            {{
                "level": "beginner|intermediate|advanced",
                "score": 0-100,
                "strengths": ["list of strengths"],
                "areas_to_improve": ["list of areas"],
                "estimated_cefr": "A1|A2|B1|B2|C1|C2"
            }}
            
            Only respond with the JSON, nothing else."""
            
            response = self.model.generate_content(prompt)
            
            # Try to parse JSON response
            import json
            try:
                evaluation = json.loads(response.text)
                return evaluation
            except:
                return {'level': 'beginner', 'score': 50}
        
        except Exception as e:
            logger.error(f"Error evaluating proficiency: {e}")
            return {'level': 'beginner', 'score': 0}
    
    def _build_prompt(self, user_text, context=None):
        """
        Build context-aware prompt for Gemini
        
        Args:
            user_text: User's input text
            context: Additional context dictionary
        
        Returns:
            Formatted prompt string
        """
        level = context.get('level', 'beginner') if context else 'beginner'
        
        return f"""You are a friendly and encouraging English conversation tutor.

User proficiency level: {level}
User said: "{user_text}"

Your task:
1. Respond naturally as a conversation partner
2. Provide gentle corrections if needed
3. Ask a follow-up question to continue the conversation
4. Use simple vocabulary if the user is a beginner
5. Be encouraging and supportive

Respond in 2-3 sentences, keeping it conversational and warm."""
    
    def _build_feedback_prompt(self, context):
        """Build prompt for generating coaching feedback"""
        user_text = context.get('user_text', '')
        confidence = context.get('confidence', 0)
        grammar_errors = context.get('grammar_errors', [])
        
        errors_str = ', '.join([e.get('message', 'grammar error') for e in grammar_errors[:2]])
        
        return f"""As an English tutor, provide brief feedback on this student's response.

Student said: "{user_text}"
Confidence: {confidence:.0%}
Grammar issues: {errors_str if errors_str else 'None detected'}

Provide:
1. One piece of positive feedback (encouraging)
2. One gentle correction if needed
3. A suggestion for improvement

Keep it short (2-3 sentences) and supportive."""
    
    @staticmethod
    def _fallback_response(user_text):
        """Fallback response when Gemini is unavailable"""
        return {
            'success': False,
            'response': 'That\'s great! Can you tell me more about that?',
            'user_input': user_text,
            'model': 'fallback',
            'message': 'Using fallback response (Gemini unavailable)'
        }
    
    @staticmethod
    def _fallback_feedback(grammar_issues):
        """Fallback feedback when Gemini is unavailable"""
        return {
            'success': False,
            'feedback': 'Good effort! Keep practicing.',
            'corrections': [e.get('corrections', []) for e in grammar_issues] if grammar_issues else [],
            'encouragement_level': 'medium'
        }
    
    def is_ready(self):
        """Check if Gemini agent is ready to use"""
        return GEMINI_AVAILABLE and self.model is not None


class ConversationManager:
    """
    Manages conversation context and history for each user
    Keeps track of topics, proficiency progression, and preferences
    """
    
    def __init__(self):
        """Initialize conversation manager"""
        self.conversations = {}
        self.user_profiles = {}
    
    def create_conversation(self, user_id, initial_context=None):
        """
        Create new conversation for a user
        
        Args:
            user_id: Unique user identifier
            initial_context: Initial context (topic, level, etc.)
        
        Returns:
            Conversation object
        """
        conversation = {
            'user_id': user_id,
            'turns': [],
            'context': initial_context or {},
            'proficiency_level': 'beginner',
            'topics': [],
            'feedback_history': []
        }
        
        self.conversations[user_id] = conversation
        logger.info(f"Conversation created for user: {user_id}")
        return conversation
    
    def add_turn(self, user_id, user_input, ai_response, feedback=None):
        """
        Add turn to conversation history
        
        Args:
            user_id: User identifier
            user_input: User's input text
            ai_response: AI's response
            feedback: Optional feedback
        """
        if user_id not in self.conversations:
            self.create_conversation(user_id)
        
        turn = {
            'user_input': user_input,
            'ai_response': ai_response,
            'feedback': feedback,
            'timestamp': __import__('datetime').datetime.utcnow().isoformat()
        }
        
        self.conversations[user_id]['turns'].append(turn)
    
    def get_conversation_context(self, user_id):
        """Get current conversation context for a user"""
        return self.conversations.get(user_id, {})
    
    def update_proficiency(self, user_id, level):
        """Update user's proficiency level"""
        if user_id in self.conversations:
            self.conversations[user_id]['proficiency_level'] = level
            logger.info(f"User {user_id} proficiency updated to: {level}")
