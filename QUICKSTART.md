# Quick Start Guide - DialTutor

Get DialTutor running in 5 minutes!

## 🚀 Fast Setup

### Step 1: Install Python & Dependencies
```bash
cd c:\Users\saisr\OneDrive\Desktop\callGPT\dialtutor

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Configure Twilio
```bash
# Copy environment template
copy .env.example .env

# Edit .env with your Twilio credentials:
# - TWILIO_ACCOUNT_SID
# - TWILIO_AUTH_TOKEN
# - TWILIO_PHONE_NUMBER
```

### Step 3: Run Server
```bash
python run.py
```

Expected output:
```
INFO - app - Flask app created with config: development
INFO - app.utils.logger - Starting DialTutor on port 5000
```

### Step 4: Setup Twilio Webhook
```bash
# In another terminal, run ngrok:
ngrok http 5000

# Copy the ngrok URL (e.g., https://abc123.ngrok.io)

# Update Twilio Console:
# Phone Numbers > Your number
# Voice URL: https://abc123.ngrok.io/call/incoming
```

### Step 5: Test
```bash
# Health check
curl http://localhost:5000/health

# Make a test call from your phone
# Call your Twilio number
```

## 📁 Key Files to Know

| File | Purpose |
|------|---------|
| `run.py` | Start development server |
| `app/__init__.py` | Flask app factory |
| `app/ai_engine/engine.py` | Core AI tutor |
| `app/telephony/routes.py` | Call webhooks |
| `config/config.py` | Settings |
| `.env` | Your credentials |

## 🧪 Test Without Twilio

Run tests without Twilio credentials:

```bash
# Unit tests
pytest tests/test_app.py -v

# Specific test
pytest tests/test_app.py::TestHealthCheck::test_health_endpoint -v
```

## 📊 Monitor Sessions

Check active calls:
```bash
curl http://localhost:5000/call/status
```

Get session details:
```bash
curl http://localhost:5000/call/session/{call_sid}
```

## 🔍 Troubleshooting

**Issue**: "ModuleNotFoundError: No module named 'twilio'"
```bash
pip install twilio
```

**Issue**: "ngrok URL keeps changing"
- Upgrade to ngrok pro
- Or update Twilio webhook after each ngrok restart

**Issue**: "Whisper model too large"
- Edit `.env`: `AI_ASR_MODEL=tiny` (faster)

**Issue**: Can't hear response audio**
- Check gTTS installed: `pip install gtts`
- Or use mock mode by not installing optional packages

## 📚 Next Steps

1. Read `README.md` for full documentation
2. Check `SETUP.md` for production deployment
3. Review `API.md` for endpoint details
4. See `ARCHITECTURE.md` for technical details

## 🆘 Need Help?

- Check logs: `logs/dialtutor_*.log`
- Enable debug: `.env` → `DEBUG=true`
- Test endpoint: `curl -v http://localhost:5000/health`

## 🎉 You're Ready!

DialTutor is running. Call your Twilio number to test!

**For detailed docs, see README.md**
