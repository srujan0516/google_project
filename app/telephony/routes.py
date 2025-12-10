"""
Telephony Routes
Webhook endpoints for Twilio call handling
"""

from flask import Blueprint, request, jsonify
from app.telephony.twilio_api import VoiceResponseBuilder
from app.telephony.session import SessionManager
from app.ai_engine.engine import AITutor
from app.utils.logger import setup_logger
import os

logger = setup_logger(__name__)

telephony_bp = Blueprint('telephony', __name__, url_prefix='/call')

# Initialize AI tutor
ai_tutor = AITutor(language="en", tts_engine="gtts")

# Global turn limits per call
MAX_TURNS = 3


@telephony_bp.route('/incoming', methods=['POST'])
def incoming_call():
    """
    Handle incoming call from Twilio
    Entry point for new calls
    """
    try:
        call_sid = request.form.get('CallSid')
        from_number = request.form.get('From')
        to_number = request.form.get('To')
        call_status = request.form.get('CallStatus')
        
        logger.info(f"Incoming call: SID={call_sid}, From={from_number}, Status={call_status}")
        
        # Create session
        session = SessionManager.create_session(call_sid, from_number, to_number)
        
        # Get greeting
        greeting = ai_tutor.get_greeting()
        
        # Build response - say greeting then record user input
        response = VoiceResponseBuilder.record_audio(
            message=greeting['text'],
            max_length=20,
            timeout=3
        )
        
        return str(response)
    
    except Exception as e:
        logger.error(f"Error handling incoming call: {e}")
        response = VoiceResponseBuilder.play_message(
            "Sorry, there was an error. Please try again later."
        )
        return str(response)


@telephony_bp.route('/process_audio', methods=['POST'])
def process_audio():
    """
    Handle recorded user audio
    Process speech and generate response
    """
    try:
        call_sid = request.form.get('CallSid')
        recording_url = request.form.get('RecordingUrl')
        recording_sid = request.form.get('RecordingSid')
        
        logger.info(f"Processing audio for call {call_sid}")
        logger.info(f"Recording URL: {recording_url}")
        
        # Get session
        session = SessionManager.get_session(call_sid)
        if not session:
            logger.error(f"Session not found for {call_sid}")
            response = VoiceResponseBuilder.play_message(
                "Session expired. Please call again."
            )
            response.hangup()
            return str(response)
        
        # Download and save recording (simplified - in production use streaming)
        audio_path = f"static/recordings/{call_sid}_{session.turn_count}.wav"
        os.makedirs(os.path.dirname(audio_path), exist_ok=True)
        
        # In real implementation, download from recording_url
        logger.info(f"Audio would be saved to: {audio_path}")
        
        # Process input through AI engine
        result = ai_tutor.process_user_input(audio_path)
        
        if result['success']:
            # Record in session
            session.add_user_input(
                audio_path=audio_path,
                transcription=result['transcription'],
                confidence=result['confidence'],
                grammar_issues=result['grammar_issues']
            )
            
            session.add_correction(
                original_text=result['transcription'],
                corrected_text='',
                feedback=result['correction']
            )
            
            response_text = result['response_text']
            
            # Check if we've reached maximum turns
            if session.turn_count >= MAX_TURNS:
                response_text += " Thank you for practicing with DialTutor. Goodbye!"
                response = VoiceResponseBuilder.play_message(response_text)
                response.hangup()
                session.end_session()
                return str(response)
            else:
                # Continue conversation
                response = VoiceResponseBuilder.record_audio(
                    message=response_text,
                    max_length=20,
                    timeout=3
                )
                return str(response)
        else:
            # Handle recognition failure
            error_message = result.get('response', 'Could not process audio. Please try again.')
            response = VoiceResponseBuilder.record_audio(
                message=error_message,
                max_length=20,
                timeout=3
            )
            return str(response)
    
    except Exception as e:
        logger.error(f"Error processing audio: {e}")
        response = VoiceResponseBuilder.play_message(
            "Sorry, there was an error processing your audio."
        )
        response.hangup()
        return str(response)


@telephony_bp.route('/handle_input', methods=['POST'])
def handle_input():
    """
    Handle DTMF (keypad) input from user
    """
    try:
        call_sid = request.form.get('CallSid')
        digits = request.form.get('Digits')
        
        logger.info(f"Received DTMF input: {digits} for call {call_sid}")
        
        # Handle menu options
        if digits == '1':
            # Start conversation
            response = VoiceResponseBuilder.record_audio(
                message="Let's start. Can you tell me about your day?",
                max_length=20,
                timeout=3
            )
        elif digits == '2':
            # Exit
            response = VoiceResponseBuilder.play_message("Goodbye!")
            response.hangup()
        else:
            # Invalid input
            response = VoiceResponseBuilder.record_audio(
                message="Invalid option. Please try again.",
                max_length=20,
                timeout=3
            )
        
        return str(response)
    
    except Exception as e:
        logger.error(f"Error handling input: {e}")
        response = VoiceResponseBuilder.play_message("Error processing request.")
        response.hangup()
        return str(response)


@telephony_bp.route('/hangup', methods=['POST'])
def hangup():
    """
    Handle call hangup/end
    """
    try:
        call_sid = request.form.get('CallSid')
        call_status = request.form.get('CallStatus')
        call_duration = request.form.get('CallDuration', '0')
        
        logger.info(f"Call ended: {call_sid}, Status: {call_status}, Duration: {call_duration}s")
        
        # End session
        SessionManager.end_session(call_sid)
        
        return jsonify({'success': True})
    
    except Exception as e:
        logger.error(f"Error handling hangup: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@telephony_bp.route('/transcription', methods=['POST'])
def transcription_callback():
    """
    Handle Twilio transcription callback
    """
    try:
        call_sid = request.form.get('CallSid')
        transcription_text = request.form.get('SpeechResult')
        confidence = float(request.form.get('Confidence', 0))
        
        logger.info(f"Transcription received: {call_sid}")
        logger.debug(f"Text: {transcription_text}, Confidence: {confidence}")
        
        return jsonify({'success': True})
    
    except Exception as e:
        logger.error(f"Error in transcription callback: {e}")
        return jsonify({'success': False}), 500


@telephony_bp.route('/status', methods=['GET'])
def call_status():
    """
    Get status of active calls and sessions
    """
    try:
        active_sessions = SessionManager.get_active_sessions()
        session_count = SessionManager.get_session_count()
        
        sessions_info = []
        for call_sid, session in active_sessions.items():
            sessions_info.append({
                'call_sid': call_sid,
                'from': session.from_number,
                'duration_seconds': session.get_duration(),
                'turns': session.turn_count,
                'level': session.language_level
            })
        
        return jsonify({
            'active_calls': session_count,
            'sessions': sessions_info,
            'ai_tutor_ready': ai_tutor.is_ready()
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting call status: {e}")
        return jsonify({'error': str(e)}), 500


@telephony_bp.route('/session/<call_sid>', methods=['GET'])
def get_session(call_sid):
    """
    Get details of a specific session
    """
    try:
        session = SessionManager.get_session(call_sid)
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        return jsonify(session.to_dict()), 200
    
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        return jsonify({'error': str(e)}), 500
