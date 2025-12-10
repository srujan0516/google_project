"""
Twilio Integration Module
Handles voice calls, call recording, and webhook processing
"""

from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class TwilioManager:
    """
    Manages Twilio voice API interactions
    """
    
    def __init__(self, account_sid, auth_token):
        """
        Initialize Twilio client
        
        Args:
            account_sid: Twilio account SID
            auth_token: Twilio auth token
        """
        self.account_sid = account_sid
        self.auth_token = auth_token
        self.client = Client(account_sid, auth_token)
        logger.info("Twilio client initialized")
    
    def start_call(self, to_number, from_number, url):
        """
        Initiate a call
        
        Args:
            to_number: Recipient phone number
            from_number: Twilio phone number
            url: Webhook URL for call handling
        
        Returns:
            Call object with call SID
        """
        try:
            logger.info(f"Initiating call to {to_number} from {from_number}")
            call = self.client.calls.create(
                to=to_number,
                from_=from_number,
                url=url,
                record=True,
                recording_channels="mono"
            )
            logger.info(f"Call created with SID: {call.sid}")
            return call
        except Exception as e:
            logger.error(f"Failed to initiate call: {e}")
            raise
    
    def end_call(self, call_sid):
        """
        End an active call
        
        Args:
            call_sid: Twilio call SID
        
        Returns:
            Updated call object
        """
        try:
            logger.info(f"Ending call: {call_sid}")
            call = self.client.calls(call_sid).update(status="completed")
            logger.info(f"Call {call_sid} ended")
            return call
        except Exception as e:
            logger.error(f"Failed to end call: {e}")
            raise
    
    def get_call_details(self, call_sid):
        """
        Retrieve call details
        
        Args:
            call_sid: Twilio call SID
        
        Returns:
            Call details dictionary
        """
        try:
            call = self.client.calls(call_sid).fetch()
            return {
                'call_sid': call.sid,
                'status': call.status,
                'direction': call.direction,
                'from': call.from_,
                'to': call.to,
                'duration': call.duration,
                'start_time': call.start_time,
                'end_time': call.end_time,
                'price': call.price,
                'price_unit': call.price_unit
            }
        except Exception as e:
            logger.error(f"Failed to get call details: {e}")
            return None
    
    def get_recordings(self, call_sid, limit=10):
        """
        Get recordings for a call
        
        Args:
            call_sid: Twilio call SID
            limit: Number of recordings to fetch
        
        Returns:
            List of recording objects
        """
        try:
            recordings = self.client.calls(call_sid).recordings.stream(limit=limit)
            return list(recordings)
        except Exception as e:
            logger.error(f"Failed to get recordings: {e}")
            return []
    
    def get_recording_url(self, recording_sid):
        """
        Get download URL for a recording
        
        Args:
            recording_sid: Twilio recording SID
        
        Returns:
            Recording URL
        """
        return f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}/Recordings/{recording_sid}"


class VoiceResponseBuilder:
    """
    Builds Twilio VoiceResponse objects for dynamic call flow
    """
    
    @staticmethod
    def gather_user_input(message, num_digits=None, timeout=10, finish_on_key='#'):
        """
        Create a gather response to collect user input
        
        Args:
            message: Message to play before gathering
            num_digits: Expected number of digits
            timeout: Timeout in seconds
            finish_on_key: Key to finish input
        
        Returns:
            VoiceResponse object
        """
        response = VoiceResponse()
        
        # Play message
        response.say(message, voice="alice", language="en-US")
        
        # Gather input
        gather = response.gather(
            num_digits=num_digits,
            timeout=timeout,
            finish_on_key=finish_on_key,
            action="/call/handle_input",
            method="POST"
        )
        
        return response
    
    @staticmethod
    def record_audio(message, max_length=30, timeout=5):
        """
        Create a record response for collecting user audio
        
        Args:
            message: Message before recording
            max_length: Maximum recording length in seconds
            timeout: Silence timeout in seconds
        
        Returns:
            VoiceResponse object
        """
        response = VoiceResponse()
        
        # Play message
        response.say(message, voice="alice", language="en-US")
        
        # Record audio
        response.record(
            action="/call/process_audio",
            method="POST",
            max_length=max_length,
            timeout=timeout,
            transcribe=True,
            transcribe_callback="/call/transcription"
        )
        
        return response
    
    @staticmethod
    def play_message(message, play_beep=True):
        """
        Create a response to play a message
        
        Args:
            message: Message to play
            play_beep: Whether to play beep before message
        
        Returns:
            VoiceResponse object
        """
        response = VoiceResponse()
        response.say(message, voice="alice", language="en-US")
        return response
    
    @staticmethod
    def play_audio_file(url):
        """
        Create a response to play an audio file
        
        Args:
            url: URL to audio file
        
        Returns:
            VoiceResponse object
        """
        response = VoiceResponse()
        response.play(url)
        return response
    
    @staticmethod
    def hangup():
        """
        End the call
        
        Returns:
            VoiceResponse object
        """
        response = VoiceResponse()
        response.hangup()
        return response
    
    @staticmethod
    def redirect(url):
        """
        Redirect call flow to new URL
        
        Args:
            url: Webhook URL
        
        Returns:
            VoiceResponse object
        """
        response = VoiceResponse()
        response.redirect(url)
        return response
