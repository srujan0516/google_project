# DialTutor API Documentation

## Overview

DialTutor provides RESTful APIs for monitoring, managing, and analyzing spoken English learning sessions through phone calls.

## Base URL

- **Development**: `http://localhost:5000`
- **Production**: `https://your-domain.com`

## Authentication

Currently, the API does not require authentication (Development). In production, implement API keys or JWT tokens.

---

## Health & Status Endpoints

### GET /health
Check if the service is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "service": "DialTutor",
  "message": "AI-Powered Spoken English Learning System"
}
```

**Status Code:** 200

---

### GET /status
Get system status and version information.

**Response:**
```json
{
  "service": "DialTutor",
  "version": "0.1.0",
  "phase": "MVP Development",
  "status": "operational"
}
```

**Status Code:** 200

---

### GET /info
Get comprehensive system information.

**Response:**
```json
{
  "name": "DialTutor",
  "description": "AI-driven spoken English learning system over phone calls",
  "target_users": ["students", "rural_learners", "msme_workers", "job_seekers"],
  "accessibility": "Works on any phone with voice capability",
  "features": [
    "Multi-turn conversational learning",
    "Real-time grammar correction",
    "Adaptive teaching",
    "Multiple concurrent calls",
    "No app or internet required"
  ],
  "tech_stack": {
    "telephony": "Twilio Voice API",
    "backend": "Python Flask + Gunicorn",
    "asr": "OpenAI Whisper",
    "grammar": "LanguageTool",
    "tts": "gTTS or Coqui TTS"
  }
}
```

**Status Code:** 200

---

## Telephony Endpoints

### POST /call/incoming
**Internal Endpoint** - Called by Twilio for incoming calls.

**Parameters (Form Data):**
- `CallSid` (string): Unique call identifier
- `From` (string): Caller's phone number
- `To` (string): Recipient's phone number
- `CallStatus` (string): Status of the call

**Response:**
TwiML XML response to handle the call

**Example Flow:**
```
1. User calls +1234567890
2. Twilio sends POST to /call/incoming
3. Server responds with TwiML to greet user
4. Server asks user to speak
```

---

### POST /call/process_audio
**Internal Endpoint** - Process recorded user audio.

**Parameters (Form Data):**
- `CallSid` (string): Call identifier
- `RecordingUrl` (string): URL to the recording
- `RecordingSid` (string): Recording identifier

**Response:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say>That's great! Can you tell me more?</Say>
  <Record timeout="3" maxLength="20" />
</Response>
```

**Processing Steps:**
1. Download audio from RecordingUrl
2. Transcribe using Whisper
3. Check grammar using LanguageTool
4. Generate response
5. Convert response to speech
6. Return TwiML with audio

---

### POST /call/handle_input
Handle DTMF (keypad) input from user.

**Parameters (Form Data):**
- `CallSid` (string): Call identifier
- `Digits` (string): Pressed digits

**Possible Inputs:**
- `1` - Start conversation
- `2` - Exit
- `#` - Finish recording

**Response:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say>Let's start. Can you tell me about your day?</Say>
  <Record timeout="3" maxLength="20" />
</Response>
```

---

### POST /call/hangup
Called when user ends the call.

**Parameters (Form Data):**
- `CallSid` (string): Call identifier
- `CallStatus` (string): Final status ("completed", "busy", etc.)
- `CallDuration` (string): Duration in seconds

**Response:**
```json
{
  "success": true,
  "message": "Session saved successfully"
}
```

**Status Code:** 200

---

### POST /call/transcription
Callback for Twilio transcription results.

**Parameters (Form Data):**
- `CallSid` (string): Call identifier
- `SpeechResult` (string): Transcribed text
- `Confidence` (float): Confidence score (0.0 - 1.0)

**Response:**
```json
{
  "success": true,
  "received": true
}
```

**Status Code:** 200

---

### GET /call/status
Get status of all active calls and sessions.

**Response:**
```json
{
  "active_calls": 2,
  "sessions": [
    {
      "call_sid": "CA1234567890abcdef",
      "from": "+911234567890",
      "duration_seconds": 125,
      "turns": 3,
      "level": "beginner"
    },
    {
      "call_sid": "CA0987654321fedcba",
      "from": "+919876543210",
      "duration_seconds": 45,
      "turns": 1,
      "level": "intermediate"
    }
  ],
  "ai_tutor_ready": {
    "asr": true,
    "grammar": true,
    "tts": true,
    "all_ready": true
  }
}
```

**Status Code:** 200

---

### GET /call/session/{call_sid}
Get detailed information about a specific call session.

**Parameters:**
- `call_sid` (path): Twilio call SID

**Response:**
```json
{
  "call_sid": "CA1234567890abcdef",
  "from_number": "+911234567890",
  "to_number": "+1234567890",
  "start_time": "2024-01-09T10:30:00Z",
  "end_time": "2024-01-09T10:35:00Z",
  "duration_seconds": 300,
  "turn_count": 3,
  "status": "completed",
  "language_level": "beginner",
  "total_words_spoken": 47,
  "avg_confidence": 0.92,
  "user_inputs": [
    {
      "turn": 1,
      "timestamp": "2024-01-09T10:30:10Z",
      "audio_path": "static/recordings/CA1234567890_1.wav",
      "transcription": "My day was good",
      "confidence": 0.95,
      "grammar_issues": [
        {
          "message": "Use past tense",
          "offset": 0,
          "length": 2,
          "category": "TENSE",
          "corrections": ["My day has been good"]
        }
      ],
      "length": 4
    }
  ],
  "corrections": [
    {
      "turn": 1,
      "timestamp": "2024-01-09T10:30:15Z",
      "original": "My day was good",
      "corrected": "My day has been wonderful!",
      "feedback": "Great effort! Native speakers often say 'My day has been wonderful'"
    }
  ]
}
```

**Status Code:** 200

**Error Response (404):**
```json
{
  "error": "Session not found"
}
```

---

## Error Responses

All endpoints follow standard HTTP status codes:

### 200 - OK
Request succeeded.

### 400 - Bad Request
Invalid parameters or malformed request.

```json
{
  "error": "Invalid request format",
  "message": "Missing required parameter: CallSid"
}
```

### 404 - Not Found
Resource not found.

```json
{
  "error": "Session not found",
  "call_sid": "CA1234567890"
}
```

### 500 - Internal Server Error
Server error.

```json
{
  "error": "Internal server error",
  "message": "Failed to process request"
}
```

---

## Twilio Integration

### TwiML Responses

DialTutor uses Twilio's TwiML (Twilio Markup Language) to control call flow.

**Common TwiML Elements:**

1. **Say** - Play text-to-speech
   ```xml
   <Say voice="alice" language="en-US">Hello! Welcome to DialTutor</Say>
   ```

2. **Record** - Record user's voice
   ```xml
   <Record timeout="3" maxLength="20" action="/call/process_audio" />
   ```

3. **Gather** - Collect keypad input
   ```xml
   <Gather numDigits="1" timeout="5" action="/call/handle_input">
     <Say>Press 1 to start or 2 to exit</Say>
   </Gather>
   ```

4. **Play** - Play audio file
   ```xml
   <Play>https://example.com/audio.mp3</Play>
   ```

5. **Hangup** - End call
   ```xml
   <Hangup/>
   ```

### Webhook Security

In production, verify Twilio webhook signatures:

```python
from twilio.request_validator import RequestValidator

validator = RequestValidator(auth_token)
url = 'https://your-domain.com/call/incoming'
params = request.form.to_dict()
signature = request.headers.get('X-Twilio-Signature', '')

if not validator.validate(url, params, signature):
    return 'Unauthorized', 403
```

---

## Session Data Format

### Session File Structure

Sessions are saved as JSON in `/data/session_{call_sid}.json`

```json
{
  "call_sid": "CA1234567890",
  "from_number": "+911234567890",
  "to_number": "+1234567890",
  "start_time": "2024-01-09T10:30:00Z",
  "end_time": "2024-01-09T10:35:00Z",
  "duration_seconds": 300,
  "turn_count": 3,
  "status": "completed",
  "language_level": "beginner",
  "total_words_spoken": 47,
  "avg_confidence": 0.92,
  "user_inputs": [
    {
      "turn": 1,
      "timestamp": "2024-01-09T10:30:10Z",
      "audio_path": "static/recordings/CA1234567890_1.wav",
      "transcription": "My day was good",
      "confidence": 0.95,
      "grammar_issues": []
    }
  ],
  "corrections": [
    {
      "turn": 1,
      "timestamp": "2024-01-09T10:30:15Z",
      "original": "My day was good",
      "corrected": "My day has been wonderful!",
      "feedback": "Great effort!"
    }
  ]
}
```

---

## Rate Limiting (Future)

Rate limits will be implemented in production:

- **Unauthenticated**: 100 requests/hour
- **Authenticated**: 10,000 requests/hour

Responses will include rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 99
X-RateLimit-Reset: 1704816600
```

---

## Pagination (Future)

For list endpoints, pagination will be supported:

```
GET /call/sessions?page=1&limit=20
```

---

## Versioning

Current API version: **v1** (embedded in URL structure)

Future versions will be accessible at:
- `/api/v1/...`
- `/api/v2/...`

---

## Code Examples

### Python (requests library)

```python
import requests

# Check system health
response = requests.get('http://localhost:5000/health')
print(response.json())

# Get active sessions
response = requests.get('http://localhost:5000/call/status')
sessions = response.json()
print(f"Active calls: {sessions['active_calls']}")

# Get specific session
call_sid = 'CA1234567890'
response = requests.get(f'http://localhost:5000/call/session/{call_sid}')
session = response.json()
print(f"Session duration: {session['duration_seconds']} seconds")
```

### JavaScript (fetch API)

```javascript
// Check health
fetch('http://localhost:5000/health')
  .then(res => res.json())
  .then(data => console.log(data));

// Get active calls
fetch('http://localhost:5000/call/status')
  .then(res => res.json())
  .then(data => {
    console.log(`Active calls: ${data.active_calls}`);
  });
```

### cURL

```bash
# Health check
curl http://localhost:5000/health

# Get system info
curl http://localhost:5000/info

# Get active sessions
curl http://localhost:5000/call/status

# Get session details
curl http://localhost:5000/call/session/CA1234567890
```

---

## Webhooks Checklist

For production, ensure:

- ✅ All webhook URLs are HTTPS
- ✅ Twilio webhook timeout is set to 30 seconds
- ✅ Webhook signature validation is enabled
- ✅ Error handling logs all failed webhooks
- ✅ Failed webhooks are retried
- ✅ Sensitive data is not logged

---

## Support

For API issues and questions:
- Email: api-support@dialtutor.com
- GitHub Issues: [Link]
- Documentation: [Link]
