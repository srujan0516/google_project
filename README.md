# DialTutor: AI-Powered Spoken English Learning Over Phone Calls

An innovative AI-driven spoken English learning platform accessible through regular phone calls without requiring smartphones, internet access, or digital literacy.

## 🎯 Overview

DialTutor transforms ordinary phone calls into interactive English learning sessions. Users can simply dial a number, speak naturally, and receive real-time English feedback through an AI tutor. The system is designed to be accessible to everyone in India—from rural learners to MSME workers.

### Key Features

- ✅ **Works on any phone** - No app, no smartphone, no internet required
- ✅ **Real-time feedback** - Grammar correction and pronunciation guidance
- ✅ **Adaptive learning** - Teaching adjusts to user skill level
- ✅ **Multi-turn conversations** - Natural conversational practice
- ✅ **Concurrent calls** - Multiple users can practice simultaneously
- ✅ **Low cost** - Scalable and affordable solution

## 🏗️ Project Structure

```
dialtutor/
├── app/                          # Main application
│   ├── __init__.py              # Flask app factory
│   ├── routes.py                # Main routes (health, status, info)
│   ├── ai_engine/               # AI components
│   │   ├── asr.py              # Automatic Speech Recognition (Whisper)
│   │   ├── grammar.py          # Grammar checking (LanguageTool)
│   │   ├── tts.py              # Text-to-Speech (gTTS/Coqui)
│   │   └── engine.py           # AI Tutor orchestrator
│   ├── telephony/               # Twilio integration
│   │   ├── twilio_api.py       # Twilio API wrapper
│   │   ├── session.py          # Call session management
│   │   └── routes.py           # Webhook endpoints
│   └── utils/                   # Utilities
│       ├── logger.py           # Logging setup
│       └── helpers.py          # Helper functions
├── config/                      # Configuration
│   ├── config.py               # Environment-based configs
│   └── __init__.py
├── data/                        # Session data storage
├── logs/                        # Application logs
├── static/
│   ├── audio/                  # Generated TTS audio
│   └── recordings/             # User recordings
├── tests/                       # Test suite
│   └── test_app.py
├── .env.example                # Environment template
├── .gitignore
├── requirements.txt            # Python dependencies
├── run.py                      # Development server
├── wsgi.py                     # Production WSGI
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Twilio Account (free trial available)
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   cd c:\Users\saisr\OneDrive\Desktop\callGPT\dialtutor
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

5. **Configure Twilio**
   - Sign up at https://www.twilio.com
   - Get your Account SID and Auth Token
   - Add to `.env`

6. **Run the application**
   ```bash
   python run.py
   ```

The server will start at `http://localhost:5000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Twilio
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Flask
SECRET_KEY=your_secret_key
FLASK_ENV=development

# AI Engine
AI_ASR_MODEL=tiny        # tiny, small, medium, large
AI_TTS_ENGINE=gtts       # gtts or coqui
AI_LANGUAGE=en

# Call Settings
MAX_TURNS_PER_CALL=3
RECORDING_MAX_LENGTH=20
RECORDING_TIMEOUT=3
```

### Configuration Classes

- **DevelopmentConfig** - Local development with debug mode
- **TestingConfig** - Unit testing configuration
- **ProductionConfig** - Production with security hardening

## 📡 API Endpoints

### Health & Status
- `GET /health` - Health check
- `GET /status` - System status
- `GET /info` - System information

### Telephony (Twilio Webhooks)
- `POST /call/incoming` - Incoming call handler
- `POST /call/process_audio` - Audio processing
- `POST /call/handle_input` - DTMF input handling
- `POST /call/hangup` - Call end handler
- `POST /call/transcription` - Transcription callback
- `GET /call/status` - Active calls status
- `GET /call/session/<call_sid>` - Session details

## 🧠 AI Engine Architecture

### 1. Automatic Speech Recognition (ASR)
Uses OpenAI Whisper for converting user speech to text:
- Models: tiny, small, medium, large
- Confidence scores
- Multi-language support
- Fast inference on CPU

```python
from app.ai_engine.asr import SpeechRecognizer

recognizer = SpeechRecognizer(model_size="tiny")
result = recognizer.transcribe("path/to/audio.wav")
```

### 2. Grammar Correction
Uses LanguageTool for identifying and correcting grammar:
- Tense errors
- Articles (a/an/the)
- Word order
- Preposition mistakes
- Subject-verb agreement

```python
from app.ai_engine.grammar import GrammarChecker

checker = GrammarChecker()
result = checker.check_grammar("I are happy")
# Returns: errors with suggestions
```

### 3. Text-to-Speech (TTS)
Converts AI responses to natural-sounding audio:
- gTTS (free, cloud-based)
- Coqui TTS (local, more natural)

```python
from app.ai_engine.tts import TextToSpeech

tts = TextToSpeech(engine="gtts")
result = tts.text_to_speech("Hello! How are you?")
```

### 4. AI Tutor Orchestrator
Coordinates all components for learning sessions:

```python
from app.ai_engine.engine import AITutor

tutor = AITutor(language="en", tts_engine="gtts")

# Get greeting
greeting = tutor.get_greeting()

# Process user input
result = tutor.process_user_input("path/to/audio.wav")
# Returns: transcription, corrections, response, audio
```

## 📞 Call Flow Diagram

```
User Calls → Twilio → Flask Backend → AI Engine
                          ↓
                    ASR (Whisper)
                         ↓
                  Grammar Check (LanguageTool)
                         ↓
                  Response Generation
                         ↓
                   TTS (gTTS/Coqui)
                         ↓
              Response Audio → Twilio → User
```

## 📊 Session Management

Each call creates a session with:
- Call metadata (from, to, duration)
- Turn-by-turn transcriptions
- Grammar corrections applied
- Confidence scores
- User proficiency level

Sessions are stored in `/data/` directory:

```json
{
  "call_sid": "CA1234567890",
  "from_number": "+911234567890",
  "duration_seconds": 120,
  "turn_count": 3,
  "user_inputs": [
    {
      "turn": 1,
      "transcription": "I am happy",
      "confidence": 0.95,
      "grammar_issues": []
    }
  ],
  "corrections": [
    {
      "original": "I are happy",
      "corrected": "I am happy",
      "feedback": "Good effort!"
    }
  ]
}
```

## 🧪 Testing

Run unit tests:

```bash
pytest tests/ -v
```

Run with coverage:

```bash
pytest tests/ --cov=app
```

## 📈 Performance & Scaling

### Current Performance (MVP)
- Response time: 2-3 seconds per turn
- Concurrent calls: 2-3 (Twilio trial limit)
- Accuracy: 90%+ with clear speech

### Production Scaling
1. **Upgrade Twilio Plan** - Support 1000+ concurrent calls
2. **Distributed Backend** - Multiple gunicorn workers
3. **Redis Session Store** - In-memory session management
4. **Audio Streaming** - Real-time ASR processing
5. **Database** - PostgreSQL for user data and analytics
6. **CDN** - Distribute TTS audio globally

## 🔐 Security

- Environment-based credentials
- HTTPS in production (SESSION_COOKIE_SECURE)
- CORS configuration
- Input sanitization
- Rate limiting (to be implemented)

## 📝 Logging

Logs are stored in `/logs/` with daily rotation:

```
logs/
├── dialtutor_20231209.log
├── dialtutor_20231210.log
└── ...
```

Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

## 🚢 Deployment

### Development (Local)
```bash
python run.py
```

### Production (Gunicorn)
```bash
gunicorn wsgi:app --workers 4 --threads 2 --bind 0.0.0.0:8000
```

### Deployment Platforms
- Heroku
- AWS (EC2, Lambda)
- Google Cloud Run
- DigitalOcean
- Azure App Service

## 🔗 Integration with Ngrok (Development)

For Twilio to reach your local server:

1. Install ngrok: `choco install ngrok` (Windows)
2. Run: `ngrok http 5000`
3. Copy ngrok URL to Twilio webhook configuration
4. Example: `https://xxxxx.ngrok.io/call/incoming`

## 🌐 Future Enhancements

### Phase 2 - Pilot Rollout
- Exotel integration for local numbers
- User registration and progress tracking
- SMS-based progress notifications
- Accent-specific speech recognition
- Dashboard for monitoring

### Phase 3 - Production Scale
- Streaming ASR for real-time feedback
- Multiple teaching modules (Interview prep, Customer service)
- LLM-powered context memory
- User accounts with progress analytics
- Monetization (subscriptions, B2B packages)

## 📱 Mobile App Companion (Future)

Optional mobile app for:
- Real-time session monitoring
- Progress tracking
- Achievement badges
- Peer comparison

## 💡 Teaching Philosophy

1. **Practice over theory** - Learn through conversation
2. **Immediate feedback** - Correct in real-time
3. **Adaptive difficulty** - Adjust to learner level
4. **Encouragement-first** - Build confidence
5. **Accessible to all** - Works on any device

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

[Choose an appropriate license - MIT, Apache 2.0, GPL 3.0, etc.]

## 📧 Contact & Support

- Email: support@dialtutor.com
- Issues: GitHub Issues
- Documentation: [Link]
- Website: [Link]

## 🎓 Resources

- [Twilio Voice API](https://www.twilio.com/docs/voice/quickstart/python)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [LanguageTool](https://languagetool.org)
- [gTTS](https://github.com/pndurette/gTTS)
- [Coqui TTS](https://github.com/coqui-ai/TTS)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 🙏 Acknowledgments

Special thanks to the communities behind Twilio, OpenAI Whisper, LanguageTool, and Flask for building amazing open-source tools.

---

**DialTutor** - Making English Learning Accessible to Everyone ✨
