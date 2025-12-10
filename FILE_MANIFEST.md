# DialTutor Project - Complete File Manifest

## 📋 File Organization & Descriptions

### Root Directory Files

| File | Purpose | Size |
|------|---------|------|
| `README.md` | Main documentation with features and usage | 📖 |
| `PROJECT_SUMMARY.md` | Executive summary and project overview | 📊 |
| `QUICKSTART.md` | 5-minute setup guide for rapid deployment | ⚡ |
| `SETUP.md` | Detailed deployment and configuration guide | 🚀 |
| `API.md` | Complete API endpoint documentation | 📡 |
| `ARCHITECTURE.md` | System architecture and data flow diagrams | 🏗️ |
| `requirements.txt` | Python package dependencies | 📦 |
| `.env.example` | Environment variable template | 🔐 |
| `.gitignore` | Git ignore rules | 📝 |
| `run.py` | Development server entry point | ▶️ |
| `wsgi.py` | Production WSGI application | 🚢 |

### Application Source (`app/`)

#### Core Application Files
| File | Purpose |
|------|---------|
| `app/__init__.py` | Flask app factory and initialization |
| `app/routes.py` | Health check and info endpoints |

#### AI Engine Module (`app/ai_engine/`)
| File | Purpose |
|------|---------|
| `app/ai_engine/__init__.py` | Module initialization |
| `app/ai_engine/asr.py` | Speech recognition using OpenAI Whisper |
| `app/ai_engine/grammar.py` | Grammar checking via LanguageTool |
| `app/ai_engine/tts.py` | Text-to-speech (gTTS/Coqui) |
| `app/ai_engine/engine.py` | AI Tutor orchestrator (main learning logic) |

**Key Classes:**
- `SpeechRecognizer` - Converts audio to text
- `GrammarChecker` - Identifies and corrects grammar errors
- `TextToSpeech` - Converts text responses to audio
- `AITutor` - Main orchestrator combining all AI components

#### Telephony Module (`app/telephony/`)
| File | Purpose |
|------|---------|
| `app/telephony/__init__.py` | Module initialization |
| `app/telephony/twilio_api.py` | Twilio API wrapper and TwiML builder |
| `app/telephony/session.py` | Call session management and storage |
| `app/telephony/routes.py` | Webhook handlers for Twilio events |

**Key Classes:**
- `TwilioManager` - Manages Twilio API interactions
- `VoiceResponseBuilder` - Constructs TwiML responses
- `CallSession` - Represents a single call session
- `SessionManager` - Manages multiple active sessions

#### Utilities Module (`app/utils/`)
| File | Purpose |
|------|---------|
| `app/utils/__init__.py` | Module initialization |
| `app/utils/logger.py` | Logging configuration and setup |
| `app/utils/helpers.py` | Helper functions and utilities |

**Key Functions:**
- `setup_logger()` - Configure logging with file and console handlers
- `load_json_file()` - Load JSON files safely
- `save_json_file()` - Save data to JSON files
- `sanitize_input()` - Clean user input

### Configuration (`config/`)
| File | Purpose |
|------|---------|
| `config/__init__.py` | Module initialization |
| `config/config.py` | Environment-based configuration classes |

**Configuration Classes:**
- `Config` - Base configuration with common settings
- `DevelopmentConfig` - Debug mode, mock services
- `TestingConfig` - Unit test configuration
- `ProductionConfig` - Security-hardened production settings

### Data Directory (`data/`)
**Purpose**: Store session JSON files
- `session_{call_sid}.json` - Individual call session data
- Contains: transcriptions, corrections, analytics, metadata

### Logs Directory (`logs/`)
**Purpose**: Application logging with daily rotation
- `dialtutor_YYYYMMDD.log` - Daily log files
- DEBUG and above level messages
- Both file and console output

### Static Assets (`static/`)

#### Audio Directory (`static/audio/`)
**Purpose**: Generated TTS audio files
- `{timestamp}.mp3` - gTTS generated responses
- `{timestamp}.wav` - Coqui TTS generated responses

#### Recordings Directory (`static/recordings/`)
**Purpose**: User audio recordings
- `{call_sid}_{turn}.wav` - Recorded user speech from Twilio

### Tests (`tests/`)
| File | Purpose |
|------|---------|
| `tests/__init__.py` | Test package initialization |
| `tests/test_app.py` | Unit tests for all components |

**Test Classes:**
- `TestHealthCheck` - Health endpoint tests
- `TestAIEngine` - AI component tests
- `TestSessionManagement` - Session management tests

---

## 🗂️ Directory Tree

```
dialtutor/
│
├── 📄 README.md                      # Main documentation
├── 📄 PROJECT_SUMMARY.md             # Project overview
├── 📄 QUICKSTART.md                  # 5-minute setup
├── 📄 SETUP.md                       # Deployment guide
├── 📄 API.md                         # API documentation
├── 📄 ARCHITECTURE.md                # Architecture details
├── 📄 requirements.txt               # Dependencies
├── 📄 .env.example                   # Env template
├── 📄 .gitignore                     # Git ignore
├── 📄 run.py                         # Dev server
├── 📄 wsgi.py                        # Prod WSGI
│
├── 📁 app/                           # Main application
│   ├── 📄 __init__.py               # Flask app factory
│   ├── 📄 routes.py                 # Main routes
│   │
│   ├── 📁 ai_engine/                # AI/ML components
│   │   ├── 📄 __init__.py
│   │   ├── 📄 asr.py                # Whisper integration
│   │   ├── 📄 grammar.py            # LanguageTool integration
│   │   ├── 📄 tts.py                # gTTS/Coqui integration
│   │   └── 📄 engine.py             # Main AI tutor
│   │
│   ├── 📁 telephony/                # Twilio integration
│   │   ├── 📄 __init__.py
│   │   ├── 📄 twilio_api.py         # Twilio wrapper
│   │   ├── 📄 session.py            # Session management
│   │   └── 📄 routes.py             # Webhook handlers
│   │
│   └── 📁 utils/                    # Utilities
│       ├── 📄 __init__.py
│       ├── 📄 logger.py             # Logging setup
│       └── 📄 helpers.py            # Helper functions
│
├── 📁 config/                       # Configuration
│   ├── 📄 __init__.py
│   └── 📄 config.py                 # Config classes
│
├── 📁 data/                         # Session data
│   └── 📄 session_*.json            # Call session data
│
├── 📁 logs/                         # Application logs
│   └── 📄 dialtutor_*.log           # Daily log files
│
├── 📁 static/                       # Static assets
│   ├── 📁 audio/                    # TTS output
│   │   └── 📄 *.mp3/*.wav           # Generated audio
│   └── 📁 recordings/               # User recordings
│       └── 📄 *.wav                 # User speech
│
└── 📁 tests/                        # Test suite
    ├── 📄 __init__.py
    └── 📄 test_app.py               # Unit tests
```

---

## 📝 File Statistics

| Category | Count | Types |
|----------|-------|-------|
| Python files | 18 | `.py` |
| Documentation | 7 | `.md` |
| Configuration | 3 | `.env`, `.gitignore`, `.txt` |
| Data directories | 3 | Empty (created at runtime) |
| **Total** | **31** | **Files & directories** |

### Code Statistics
- **Total Python code**: ~2,500 lines
- **Main application logic**: ~1,000 lines
- **AI engine modules**: ~700 lines
- **Telephony integration**: ~600 lines
- **Configuration & utilities**: ~200 lines

---

## 🔄 Data Flow Between Files

### Call Handling Flow
```
External User Call
        ↓
    (Twilio)
        ↓
`telephony/routes.py` (/call/incoming)
        ↓
`telephony/session.py` (create session)
        ↓
`ai_engine/engine.py` (get greeting)
        ↓
`ai_engine/tts.py` (convert to audio)
        ↓
`telephony/twilio_api.py` (build TwiML)
        ↓
Response back to user
```

### Audio Processing Flow
```
User speaks (recorded by Twilio)
        ↓
`telephony/routes.py` (/call/process_audio)
        ↓
`ai_engine/asr.py` (Whisper transcription)
        ↓
`ai_engine/grammar.py` (Check grammar)
        ↓
`ai_engine/engine.py` (Generate response)
        ↓
`ai_engine/tts.py` (Convert to speech)
        ↓
`telephony/session.py` (Store session data)
        ↓
`telephony/twilio_api.py` (Build TwiML)
        ↓
Response back to user
```

---

## 🎯 Key Entry Points

| Purpose | File | Function |
|---------|------|----------|
| Start server | `run.py` | `if __name__ == '__main__'` |
| Create Flask app | `app/__init__.py` | `create_app()` |
| Incoming call | `app/telephony/routes.py` | `incoming_call()` |
| Process audio | `app/telephony/routes.py` | `process_audio()` |
| Main AI logic | `app/ai_engine/engine.py` | `AITutor.process_user_input()` |
| Health check | `app/routes.py` | `health_check()` |
| Run tests | `tests/test_app.py` | `pytest tests/test_app.py` |

---

## 📦 Dependencies by File

### `asr.py`
- `whisper` (optional)
- `app.utils.logger`

### `grammar.py`
- `language_tool_python` (optional)
- `app.utils.logger`

### `tts.py`
- `gtts` (optional)
- `TTS` (optional - Coqui)
- `app.utils.logger`

### `engine.py`
- `app.ai_engine.asr`
- `app.ai_engine.grammar`
- `app.ai_engine.tts`
- `app.utils.logger`

### `twilio_api.py`
- `twilio`
- `app.utils.logger`

### `routes.py` (telephony)
- `flask`
- `app.telephony.twilio_api`
- `app.telephony.session`
- `app.ai_engine.engine`
- `app.utils.logger`

### `session.py`
- `json`
- `datetime`
- `app.utils.logger`
- `app.utils.helpers`

---

## 🔒 Environment Configuration Files

### `.env.example`
Template showing all configurable variables:
- Twilio credentials
- Flask settings
- AI model selection
- Call parameters
- Logging configuration

### `.gitignore`
Protects sensitive files:
- `.env` (actual credentials)
- `logs/` (log files)
- `venv/` (virtual environment)
- `__pycache__/` (Python cache)
- `.coverage` (test coverage)

---

## 📊 Output Files Created at Runtime

### Session Data Files
```
data/session_CA1234567890abcdef.json
{
  "call_sid": "CA1234567890abcdef",
  "from_number": "+911234567890",
  "user_inputs": [...],
  "corrections": [...]
}
```

### Log Files
```
logs/dialtutor_20240109.log
[2024-01-09 10:30:00] INFO - Incoming call: SID=CA...
[2024-01-09 10:30:05] DEBUG - Transcribed: "Hello"
[2024-01-09 10:30:10] INFO - User input recorded
```

### Audio Files
```
static/audio/2024_01_09_10_30_15.mp3  (TTS output)
static/recordings/CA1234567890_1.wav  (User recording)
```

---

## ✅ Project Completion Status

- ✅ Core application structure
- ✅ Flask app and routing
- ✅ AI engine (ASR, Grammar, TTS)
- ✅ Twilio integration
- ✅ Session management
- ✅ Configuration management
- ✅ Error handling and logging
- ✅ Unit tests
- ✅ Comprehensive documentation

---

## 📚 Documentation Map

| Document | Best For | Read Time |
|----------|----------|-----------|
| `README.md` | Overview & features | 10 min |
| `QUICKSTART.md` | Getting started | 5 min |
| `SETUP.md` | Deployment | 20 min |
| `API.md` | API integration | 15 min |
| `ARCHITECTURE.md` | System design | 15 min |
| `PROJECT_SUMMARY.md` | Complete overview | 10 min |

---

## 🚀 Next Steps After Setup

1. ✅ Created all project files
2. 📦 Install dependencies: `pip install -r requirements.txt`
3. 🔐 Configure `.env` with Twilio credentials
4. 🌐 Setup Twilio webhook with ngrok
5. ▶️ Run: `python run.py`
6. 📞 Make test call to your Twilio number
7. 📊 Monitor: `curl http://localhost:5000/call/status`
8. 🚀 Deploy to production using `SETUP.md`

---

**DialTutor Project - Complete and Ready for Development!**
