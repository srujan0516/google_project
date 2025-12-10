# DialTutor Project Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     USER PHONE CALL                           │
│                        (any device)                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ (Voice)
                           ▼
        ┌──────────────────────────────────────┐
        │      TWILIO VOICE PLATFORM            │
        │  - Call recording                     │
        │  - Audio streaming                    │
        │  - Phone number provisioning          │
        └──────────────────┬───────────────────┘
                           │
                           │ (HTTP Webhooks)
                           ▼
        ┌──────────────────────────────────────┐
        │      DIALTUTOR FLASK BACKEND         │
        │  - Call lifecycle management         │
        │  - Session orchestration              │
        │  - Webhook handlers                  │
        └────────────┬──────────────┬──────────┘
                     │              │
        ┌────────────▼────┐    ┌────▼────────────┐
        │   AI ENGINE     │    │  SESSION MGMT   │
        │                 │    │                 │
        │ ┌─────────────┐ │    │ ┌─────────────┐ │
        │ │   Whisper   │ │    │ │ Call Track  │ │
        │ │   (ASR)     │ │    │ │ Session DB  │ │
        │ └─────────────┘ │    │ └─────────────┘ │
        │                 │    │                 │
        │ ┌─────────────┐ │    │ ┌─────────────┐ │
        │ │Language Tool│ │    │ │ Analytics   │ │
        │ │ (Grammar)   │ │    │ │ Progress    │ │
        │ └─────────────┘ │    │ └─────────────┘ │
        │                 │    │                 │
        │ ┌─────────────┐ │    └─────────────────┘
        │ │ gTTS/Coqui  │ │
        │ │   (TTS)     │ │
        │ └─────────────┘ │
        └─────────────────┘
                │
                │ (Response Audio)
                ▼
        Twilio → User Phone
```

## Module Breakdown

### 1. **Telephony Layer** (`app/telephony/`)

Handles all voice call interactions via Twilio API.

**Key Classes:**
- `TwilioManager`: Wrapper around Twilio REST API
  - Initiating calls
  - Retrieving call details
  - Accessing recordings
  
- `VoiceResponseBuilder`: Constructs TwiML responses
  - Building voice menus
  - Recording user input
  - Playing audio/messages
  
- `CallSession`: Represents a single user session
  - Tracks transcriptions
  - Stores corrections
  - Records metadata
  
- `SessionManager`: Manages multiple sessions
  - In-memory session storage
  - Session lifecycle (create, get, end)
  - Analytics aggregation

**Routes** (`telephony/routes.py`):
- `POST /call/incoming` → Handle new calls
- `POST /call/process_audio` → Process user speech
- `POST /call/handle_input` → Handle keypad input
- `POST /call/hangup` → Clean up after call
- `GET /call/status` → View active calls

### 2. **AI Engine** (`app/ai_engine/`)

Orchestrates all AI/ML components for language learning.

**Key Components:**

**ASR Module** (`asr.py`):
- Speech-to-text using OpenAI Whisper
- Supports multiple model sizes: tiny, small, medium, large
- Returns transcription + confidence score
- Handles audio files and streams

**Grammar Module** (`grammar.py`):
- Grammar checking via LanguageTool
- Identifies errors: tense, articles, word order, prepositions
- Provides corrections and suggestions
- Rule-based templates for coaching feedback

**TTS Module** (`tts.py`):
- Text-to-speech conversion
- Supports gTTS (cloud) and Coqui (local)
- Generates natural-sounding responses
- Saves audio files for Twilio playback

**AI Tutor** (`engine.py`):
- Main orchestrator combining all AI components
- Process flow:
  1. Receive user audio
  2. Transcribe with Whisper
  3. Check grammar with LanguageTool
  4. Generate coaching response
  5. Convert response to speech with TTS
  6. Return audio + metadata

### 3. **Application Core** (`app/`)

Main Flask application and routing.

**Structure:**
- `__init__.py`: Flask app factory
- `routes.py`: Health/status endpoints
- `utils/`: Logging, helpers, utilities
- `config/`: Environment-based configuration

**Configuration** (`config/config.py`):
- Base config (shared settings)
- DevelopmentConfig (debug, mock services)
- TestingConfig (unit test setup)
- ProductionConfig (security, real services)

### 4. **Data Storage**

**Session Data** (`/data/`):
- JSON files: `session_{call_sid}.json`
- Contains: transcriptions, corrections, metadata, analytics

**Recordings** (`/static/recordings/`):
- User audio files from Twilio
- Format: `{call_sid}_{turn_number}.wav`

**Audio Output** (`/static/audio/`):
- Generated TTS responses
- Named: `{timestamp}.mp3` or `{timestamp}.wav`

**Logs** (`/logs/`):
- Daily rotating logs: `dialtutor_YYYYMMDD.log`
- Debug, info, warning, error, critical levels

## Data Flow

### Incoming Call Flow

```
1. User dials number
   ↓
2. Twilio receives call
   ↓
3. Twilio POST to /call/incoming
   ↓
4. SessionManager.create_session()
   ↓
5. AITutor.get_greeting()
   ↓
6. VoiceResponseBuilder.record_audio()
   ↓
7. Return TwiML to Twilio
   ↓
8. Twilio greets user and records speech
```

### Audio Processing Flow

```
1. User speaks (Twilio records)
   ↓
2. Twilio POST to /call/process_audio with RecordingUrl
   ↓
3. Download audio from Twilio
   ↓
4. SpeechRecognizer.transcribe() - Whisper
   ↓
5. GrammarChecker.check_grammar() - LanguageTool
   ↓
6. Generate coaching response using templates
   ↓
7. TextToSpeech.text_to_speech() - gTTS/Coqui
   ↓
8. Save audio file
   ↓
9. Record metadata in CallSession
   ↓
10. Return TwiML with response audio
    ↓
11. Twilio plays response to user
    ↓
12. Loop to step 1 for next turn (max 3 turns)
```

## Session Lifecycle

```
┌─────────────┐
│ Incoming    │
│ Call        │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Session Created     │
│ - call_sid          │
│ - from/to numbers   │
│ - start_time        │
└──────┬──────────────┘
       │
       ▼
    ┌─────────────────────────────┐
    │ Turn Loop (max 3 turns)     │
    │                             │
    │ 1. Record user audio        │
    │ 2. Process with AI engine   │
    │ 3. Generate response        │
    │ 4. Play response            │
    │                             │
    └──────┬──────────────────────┘
           │
       ┌───┴────┐
       │         │
       │ (max   │ (turn
       │ turns  │  count <
       │  ==3)  │  max)
       │         │
       ▼         ▼
    ┌─────┐  ┌──────────┐
    │ End │  │Continue  │
    │     │  │Loop      │
    └─────┘  └──────────┘
       │
       ▼
┌──────────────────────┐
│ Session Ended        │
│ - end_time           │
│ - Save to JSON       │
│ - Calculate analytics│
└──────────────────────┘
```

## Technology Stack

### Communication
- **Twilio Voice API**: Phone call handling, recording, TTS
- **Flask**: Web framework, webhook handling
- **Gunicorn**: Production WSGI server

### AI/ML
- **OpenAI Whisper**: Speech recognition (tiny to large models)
- **LanguageTool**: Grammar checking
- **gTTS**: Cloud text-to-speech
- **Coqui TTS**: Local text-to-speech (optional)

### Data & Storage
- **JSON**: Session persistence (development)
- **PostgreSQL**: Production session store (future)
- **Redis**: Caching and session management (future)
- **AWS S3**: Audio file storage (future)

### Infrastructure
- **ngrok**: Local Twilio webhook tunneling (dev)
- **Docker**: Containerization (future)
- **Nginx**: Reverse proxy (production)
- **SSL/TLS**: HTTPS encryption (production)

## Scalability Considerations

### Current Limits (MVP)
- Concurrent calls: 2-3 (Twilio trial)
- Response latency: 2-3 seconds
- Storage: Local filesystem

### Scaling Roadmap

**Phase 1** (1000s of calls/day):
- Upgrade Twilio paid plan (100+ concurrent)
- Switch to PostgreSQL + Redis
- Multi-worker Gunicorn setup
- AWS S3 for audio files

**Phase 2** (10000s of calls/day):
- Microservices architecture
- Kubernetes deployment
- Distributed session cache (Redis cluster)
- Message queue (Celery/RabbitMQ)
- Real-time ASR (streaming Whisper)

**Phase 3** (100000s of calls/day):
- Multi-region deployment
- CDN for audio distribution
- Machine learning model optimization
- Advanced analytics pipeline

## Error Handling

**Call-level**:
- Lost connection → Hangup gracefully
- ASR failure → Ask to repeat
- Grammar checker error → Skip correction, continue

**Session-level**:
- Whisper timeout → Mock response
- TTS failure → Text response instead
- Storage error → In-memory backup

**System-level**:
- Twilio down → Graceful degradation
- Database error → Fallback to file storage
- All errors logged for debugging

## Performance Metrics

**Response Time Breakdown** (per turn):
- Record user input: 5-20 seconds (user speaks)
- Download audio: 0.5-1 second
- Transcribe (Whisper): 1-2 seconds
- Grammar check: 0.1-0.5 seconds
- Response generation: 0.1 seconds
- TTS conversion: 0.5-1 second
- **Total**: 2-3 seconds latency

**Resource Usage**:
- Memory: 500MB-1GB (with Whisper model)
- CPU: 30-50% per concurrent call
- Storage: ~100KB per session

## Security Considerations

1. **API Security**:
   - Validate all Twilio webhook signatures
   - HTTPS only in production
   - Rate limiting on endpoints

2. **Data Security**:
   - Never log PII (phone numbers)
   - Encrypt sensitive data in transit/rest
   - Regular backups of session data
   - GDPR/CCPA compliance

3. **Application Security**:
   - Input sanitization
   - CORS configuration
   - SQL injection prevention (if using DB)
   - XSS protection in any web UI

## Monitoring & Logging

**Metrics to Track**:
- Call success rate
- Average response time
- Grammar error frequency
- User proficiency level improvement
- Session completion rate

**Logs Contain**:
- Incoming call details
- Transcription results
- Grammar corrections applied
- TTS generation status
- Session lifecycle events

All logs rotated daily in `/logs/` directory.

## Future Enhancements

1. **LLM Integration**: GPT for context-aware responses
2. **Streaming ASR**: Real-time transcription
3. **Progress Dashboard**: User analytics and milestones
4. **Interview Prep**: Specialized coaching modules
5. **Multiple Languages**: Extend beyond English
6. **Mobile App**: Companion app for monitoring
7. **Social Features**: Peer comparison, leaderboards
