# DialTutor - Troubleshooting & FAQ Guide

## Common Issues & Solutions

### Installation Issues

#### ❌ Problem: "Python is not recognized"
```
'python' is not recognized as an internal or external command
```

**Solution:**
- Install Python from https://www.python.org
- Ensure "Add Python to PATH" is checked during installation
- Restart terminal and try again

#### ❌ Problem: "pip install fails"
```
ERROR: Could not find a version that satisfies the requirement
```

**Solution:**
1. Upgrade pip: `python -m pip install --upgrade pip`
2. Check internet connection
3. Try with --no-cache-dir: `pip install --no-cache-dir -r requirements.txt`

#### ❌ Problem: "ModuleNotFoundError: No module named 'twilio'"
```
ModuleNotFoundError: No module named 'twilio'
```

**Solution:**
```bash
pip install twilio
```

#### ❌ Problem: Virtual environment not activating
```
venv\Scripts\activate is not recognized
```

**Solution (Windows):**
```bash
# Recreate venv
python -m venv venv
venv\Scripts\activate.bat  # Use .bat instead of .ps1

# Or use PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
```

---

### Configuration Issues

#### ❌ Problem: ".env file not found"
```
KeyError: 'TWILIO_ACCOUNT_SID'
```

**Solution:**
1. Create `.env` file:
   ```bash
   copy .env.example .env
   ```
2. Edit `.env` with actual credentials
3. Restart Flask server

#### ❌ Problem: "Twilio credentials not working"
```
AuthenticationError: Invalid authentication credentials
```

**Solution:**
1. Verify credentials in Twilio Console
2. Check for typos in `.env`
3. Generate new auth token in Console
4. Ensure auth token is not wrapped in quotes in `.env`

#### ❌ Problem: "Port 5000 already in use"
```
OSError: [Errno 48] Address already in use
```

**Solution:**
```bash
# Option 1: Use different port
set PORT=5001
python run.py

# Option 2: Kill process using port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

---

### Twilio & Webhook Issues

#### ❌ Problem: "Webhook timeout"
```
Webhook did not return a valid TwiML response
```

**Solution:**
1. Check ngrok is running: `ngrok http 5000`
2. Verify Flask server is running: `python run.py`
3. Test endpoint: `curl -X POST http://localhost:5000/call/incoming`
4. Increase timeout in Twilio settings (30 seconds is max)
5. Check logs: `tail -f logs/dialtutor_*.log`

#### ❌ Problem: "ngrok URL keeps changing"
```
Forwarding URL changed from ...
```

**Solution:**
- Upgrade to ngrok pro for fixed URLs
- Or update Twilio webhook after each restart:
  1. Run: `ngrok http 5000`
  2. Copy new URL
  3. Update in Twilio Console
  4. Restart Flask

#### ❌ Problem: "Can't connect to ngrok URL"
```
Failed to connect to https://xxxxx.ngrok.io
```

**Solution:**
1. Verify ngrok is running: `ngrok http 5000`
2. Check ngrok URL is correct (https, not http)
3. Verify Twilio webhook URL matches exactly
4. Check firewall settings
5. Try: `curl https://xxxxx.ngrok.io/health`

#### ❌ Problem: "Calls not reaching webhook"
```
Incoming POST request never received
```

**Solution:**
1. Enable request logging in Flask (add print statements)
2. Check ngrok request inspector: http://localhost:4040
3. Verify webhook URL in Twilio Console
4. Test with curl: `curl -X POST -d "From=%2B1234567890" http://localhost:5000/call/incoming`
5. Check firewall/network settings

---

### Whisper & ASR Issues

#### ❌ Problem: "No module named 'whisper'"
```
ModuleNotFoundError: No module named 'whisper'
```

**Solution:**
```bash
pip install openai-whisper
# Also install FFmpeg:
# Windows: choco install ffmpeg
# macOS: brew install ffmpeg
# Linux: apt-get install ffmpeg
```

#### ❌ Problem: "FFmpeg not found"
```
FileNotFoundError: ffmpeg not found
```

**Solution:**
Install FFmpeg:
```bash
# Windows
choco install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Verify: ffmpeg -version
```

#### ❌ Problem: "Whisper model too large"
```
Out of memory trying to allocate XGB
```

**Solution:**
Use smaller model in `.env`:
```env
# Change from:
AI_ASR_MODEL=medium

# To:
AI_ASR_MODEL=tiny
```

**Model sizes:**
- `tiny` - 39MB (fastest, less accurate)
- `small` - 140MB (faster, good accuracy)
- `medium` - 140MB (slower, better accuracy)
- `large` - 2.9GB (slowest, best accuracy)

#### ❌ Problem: "Low transcription confidence"
```
Confidence: 0.45 (below 0.5 threshold)
```

**Solution:**
1. Ensure user speaks clearly and slowly
2. Reduce background noise
3. Increase recording timeout in `.env`
4. Use better microphone
5. Lower confidence threshold in code

---

### Grammar & Language Tool Issues

#### ❌ Problem: "LanguageTool not installed"
```
ModuleNotFoundError: No module named 'language_tool_python'
```

**Solution:**
```bash
pip install language-tool-python
```

#### ❌ Problem: "LanguageTool initialization fails"
```
Error: Could not start LanguageTool server
```

**Solution:**
1. Ensure Java is installed: `java -version`
2. Reinstall: `pip install --upgrade language-tool-python`
3. Check firewall (uses port 8081)
4. Restart Flask server

#### ❌ Problem: "Grammar checker too slow"
```
Grammar checking takes 10+ seconds
```

**Solution:**
1. Reduce text length (shorter sentences)
2. Use LanguageTool API instead (paid option)
3. Implement caching for common phrases
4. Run in background thread

---

### Text-to-Speech Issues

#### ❌ Problem: "gTTS installation fails"
```
ERROR: Could not install gTTS
```

**Solution:**
```bash
pip install gtts
# Or: pip install --upgrade gtts
```

#### ❌ Problem: "Audio file not generated"
```
FileNotFoundError: [Errno 2] No such file or directory: 'static/audio/...'
```

**Solution:**
1. Ensure directories exist:
   ```bash
   mkdir -p static/audio
   mkdir -p static/recordings
   ```
2. Check write permissions
3. Verify disk space available
4. Check gTTS is working: `python -c "from gtts import gTTS; gTTS('test').save('test.mp3')"`

#### ❌ Problem: "Audio quality is poor"
```
Response audio sounds robotic/distorted
```

**Solution:**
1. Switch to Coqui TTS for better quality:
   ```bash
   pip install TTS
   # Edit .env: AI_TTS_ENGINE=coqui
   ```
2. Adjust TTS parameters in `app/ai_engine/tts.py`
3. Test with longer sentences

#### ❌ Problem: "Coqui TTS too slow"
```
TTS generation takes 30+ seconds
```

**Solution:**
1. Use gTTS instead (faster cloud-based)
2. Use smaller Coqui model
3. Generate audio in background
4. Cache common responses

---

### Session & Data Issues

#### ❌ Problem: "Session data not saving"
```
Session file not found in data/ directory
```

**Solution:**
1. Check directory exists: `data/`
2. Verify write permissions
3. Check disk space
4. Enable debug logging to see error:
   ```env
   LOG_LEVEL=DEBUG
   ```

#### ❌ Problem: "Session file corrupted"
```
JSONDecodeError: Expecting value
```

**Solution:**
1. Delete corrupted file from `data/`
2. Session will be recreated on next call
3. Implement backup strategy

#### ❌ Problem: "Cannot find session by call_sid"
```
Session not found for CA1234567890
```

**Solution:**
1. Verify call_sid is correct
2. Check session was saved: `ls data/session_*.json`
3. Use: `GET /call/status` to see active sessions

---

### Logging Issues

#### ❌ Problem: "No log files created"
```
logs/ directory is empty
```

**Solution:**
1. Ensure logs directory exists:
   ```bash
   mkdir logs
   ```
2. Verify write permissions: `icacls logs /grant:r %username%:F`
3. Check Flask is actually running
4. Call `/health` endpoint to trigger logging

#### ❌ Problem: "Log file too large"
```
dialtutor_20240109.log is 500MB+
```

**Solution:**
1. Logs rotate daily automatically
2. Archive old logs: `mv logs/dialtutor_*.log logs/archive/`
3. Reduce log level: `LOG_LEVEL=WARNING` in `.env`
4. Implement log cleanup:
   ```python
   import os
   import glob
   for f in glob.glob('logs/dialtutor_*.log'):
       if os.path.getsize(f) > 100*1024*1024:  # 100MB
           os.remove(f)
   ```

---

### Runtime Issues

#### ❌ Problem: "Flask app crashes on startup"
```
Exception: Could not build URL adapter
```

**Solution:**
1. Check `app/__init__.py` for syntax errors
2. Verify all imports are correct
3. Check configuration in `config/config.py`
4. Run with debug: `FLASK_ENV=development python run.py`

#### ❌ Problem: "Memory leak / Out of memory"
```
Process memory keeps growing
```

**Solution:**
1. Check for loops in recording handling
2. Implement session cleanup:
   ```python
   # In app/telephony/session.py
   MAX_SESSIONS = 1000
   if SessionManager.get_session_count() > MAX_SESSIONS:
       # Clean old sessions
   ```
3. Monitor with: `python -m memory_profiler run.py`

#### ❌ Problem: "High CPU usage"
```
CPU usage 100% with just a few calls
```

**Solution:**
1. Profile code: `python -m cProfile -s cumulative run.py`
2. Check Whisper model is appropriate
3. Reduce polling frequency if any
4. Check for busy-wait loops

---

### API & Integration Issues

#### ❌ Problem: "Health endpoint returns error"
```
GET /health → 500 Internal Server Error
```

**Solution:**
1. Check Flask server is running
2. Verify endpoint in `app/routes.py`
3. Check logs: `tail logs/dialtutor_*.log`
4. Test with curl: `curl http://localhost:5000/health`

#### ❌ Problem: "Session endpoint returns 404"
```
GET /call/session/CA1234 → 404 Not Found
```

**Solution:**
1. Verify call_sid exists: `GET /call/status`
2. Check session file exists: `ls data/session_CA1234.json`
3. Verify endpoint parameters are correct
4. Check if session was completed/removed

---

### Testing Issues

#### ❌ Problem: "Tests fail to run"
```
pytest: command not found
```

**Solution:**
```bash
pip install pytest pytest-cov
pytest tests/test_app.py -v
```

#### ❌ Problem: "Test database conflicts"
```
Error: Cannot create multiple test instances
```

**Solution:**
1. Use separate test database in config
2. Cleanup after tests: `@pytest.fixture`
3. Reset sessions: `SessionManager._sessions = {}`

#### ❌ Problem: "Mock objects not working"
```
AttributeError: Mock object has no attribute...
```

**Solution:**
1. Check mock setup in `tests/test_app.py`
2. Import mocks correctly
3. Ensure patching is at right scope
4. Use `@patch` decorator correctly

---

## Debugging Tips

### Enable Verbose Logging
```python
# In run.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Add Debug Statements
```python
# In any module
from app.utils.logger import setup_logger
logger = setup_logger(__name__)
logger.debug(f"User input: {user_text}")
```

### Test Endpoints Manually
```bash
# Health check
curl http://localhost:5000/health

# Check status
curl http://localhost:5000/call/status

# Check info
curl http://localhost:5000/info

# Simulate incoming call
curl -X POST -d "CallSid=CA1234&From=%2B1234567890&To=%2B0987654321" \
  http://localhost:5000/call/incoming
```

### Check Twilio Logs
1. Go to Twilio Console
2. Monitor → Logs
3. Search by call SID
4. Check response codes

### Use ngrok Inspector
- Open: http://localhost:4040
- View all webhook requests/responses
- Replay requests
- Check request/response bodies

---

## Performance Optimization

### Reduce Response Time
1. Use smaller Whisper model (`tiny`)
2. Implement response caching
3. Use gTTS for faster TTS
4. Reduce text length

### Reduce Memory Usage
1. Load Whisper model once (singleton)
2. Cleanup sessions periodically
3. Stream audio instead of loading entirely
4. Use tier-appropriate models

### Reduce CPU Usage
1. Use appropriate model sizes
2. Implement request queuing
3. Run on multi-core machine
4. Consider GPU support

---

## Getting Help

### Check Documentation
- **QUICKSTART.md** - Fast setup
- **SETUP.md** - Deployment
- **API.md** - Endpoints
- **ARCHITECTURE.md** - System design

### Check Logs
```bash
# Recent errors
tail -50 logs/dialtutor_*.log

# Specific error type
grep ERROR logs/dialtutor_*.log

# Full debug info
tail -f logs/dialtutor_*.log
```

### Enable Debug Mode
```bash
# In .env
DEBUG=true
LOG_LEVEL=DEBUG
FLASK_ENV=development

# Restart server
python run.py
```

---

## Still Having Issues?

1. **Check logs first**: `logs/dialtutor_*.log`
2. **Enable debug mode**: Set `DEBUG=true` in `.env`
3. **Test specific component**: Run tests: `pytest tests/test_app.py -v`
4. **Review code**: Check relevant files in `app/`
5. **Search documentation**: All .md files in project
6. **Test with curl**: Verify API endpoints work

---

**Remember**: Most issues have clear log messages. Always check `logs/` first!
