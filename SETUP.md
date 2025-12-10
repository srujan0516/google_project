# DialTutor Setup & Deployment Guide

## Prerequisites

- Python 3.8 or higher
- Twilio account (https://www.twilio.com)
- ngrok for local development (https://ngrok.com)
- pip or conda for package management

## Step 1: Environment Setup

### Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** Some packages may require additional setup:
- **Whisper**: Requires FFmpeg
  ```bash
  # Windows (with chocolatey)
  choco install ffmpeg
  
  # macOS
  brew install ffmpeg
  
  # Linux
  apt-get install ffmpeg
  ```

- **Coqui TTS** (optional): Uncomment in requirements.txt for best quality
  ```bash
  pip install TTS
  ```

## Step 2: Twilio Configuration

1. **Create Twilio Account**
   - Go to https://www.twilio.com/console
   - Sign up for free trial
   - Verify your phone number

2. **Get Credentials**
   - Find Account SID in Console
   - Generate Auth Token
   - Provision a Twilio phone number

3. **Update .env File**
   ```env
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_auth_token_here
   TWILIO_PHONE_NUMBER=+1234567890
   ```

## Step 3: Configure Webhook (Development)

### Using ngrok for Local Development

1. **Install ngrok**
   ```bash
   # Windows
   choco install ngrok
   
   # Or download from https://ngrok.com/download
   ```

2. **Run ngrok**
   ```bash
   ngrok http 5000
   ```

3. **Copy ngrok URL**
   ```
   Forwarding: https://xxxxx.ngrok.io -> http://localhost:5000
   ```

4. **Configure in Twilio Console**
   - Go to Phone Numbers > Your number
   - Set Voice webhook to: `https://xxxxx.ngrok.io/call/incoming`
   - Method: HTTP POST
   - Save

## Step 4: Run Application

### Development Server

```bash
python run.py
```

Server starts at: `http://localhost:5000`

### Test Health Check

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "DialTutor",
  "message": "AI-Powered Spoken English Learning System"
}
```

## Step 5: Make a Test Call

1. Ensure ngrok is running
2. Ensure DialTutor server is running
3. Call your Twilio number from your phone
4. Follow the prompts

## Step 6: Monitor Sessions

### Check Active Calls

```bash
curl http://localhost:5000/call/status
```

### View Session Details

```bash
curl http://localhost:5000/call/session/<call_sid>
```

### Check Logs

```bash
tail -f logs/dialtutor_*.log
```

## Production Deployment

### Preparation

1. **Update Config**
   ```env
   FLASK_ENV=production
   DEBUG=false
   AI_ASR_MODEL=small  # Better accuracy
   AI_TTS_ENGINE=coqui  # Better quality
   ```

2. **Database Setup** (Recommended)
   - PostgreSQL for session storage
   - Redis for caching

3. **SSL Certificate**
   - Use Let's Encrypt (free)
   - Or purchase from CA

### Deploy to Heroku

1. **Install Heroku CLI**
   ```bash
   choco install heroku-cli
   ```

2. **Create Heroku App**
   ```bash
   heroku create dialtutor-app
   ```

3. **Add Buildpacks**
   ```bash
   heroku buildpacks:add heroku/python
   heroku buildpacks:add https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git
   ```

4. **Set Environment Variables**
   ```bash
   heroku config:set TWILIO_ACCOUNT_SID=your_sid
   heroku config:set TWILIO_AUTH_TOKEN=your_token
   heroku config:set TWILIO_PHONE_NUMBER=+1234567890
   ```

5. **Deploy**
   ```bash
   git push heroku main
   ```

6. **Update Twilio Webhook**
   - Set to: `https://dialtutor-app.herokuapp.com/call/incoming`

### Deploy to AWS

1. **Create EC2 Instance**
   - Ubuntu 20.04 LTS
   - t2.micro (free tier eligible)

2. **Install Dependencies**
   ```bash
   sudo apt-get update
   sudo apt-get install python3-pip python3-venv ffmpeg
   ```

3. **Clone Repository**
   ```bash
   git clone <repo_url>
   cd dialtutor
   ```

4. **Setup Application**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Run with Gunicorn**
   ```bash
   gunicorn wsgi:app --workers 4 --bind 0.0.0.0:8000 --daemon
   ```

6. **Setup Nginx Reverse Proxy**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://localhost:8000;
       }
   }
   ```

7. **Setup SSL with Let's Encrypt**
   ```bash
   sudo apt-get install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError: No module named 'twilio'**
   ```bash
   pip install twilio
   ```

2. **No module named 'whisper'**
   ```bash
   pip install openai-whisper
   # Ensure FFmpeg is installed
   ```

3. **"Audio file not found"**
   - Ensure Twilio recordings are accessible
   - Check file paths in configuration

4. **Ngrok URL keeps changing**
   - Upgrade to ngrok pro for fixed URLs
   - Or update Twilio webhook after each ngrok restart

5. **Calls not reaching the webhook**
   - Check ngrok is running
   - Verify Twilio webhook URL is correct
   - Check firewall/network settings

### Enable Debug Mode

```env
DEBUG=true
LOG_LEVEL=DEBUG
FLASK_ENV=development
```

Then check logs:
```bash
tail -f logs/dialtutor_*.log
```

## Performance Tuning

### Local Development

- Use `tiny` Whisper model for speed
- Use `gtts` for TTS (faster)
- Increase session timeout for testing

### Production

- Use `small` or `medium` Whisper model
- Consider `coqui` TTS for better quality
- Enable Redis for session caching
- Use PostgreSQL for persistence
- Enable CDN for audio file distribution

## Monitoring

### Log Rotation

Logs are automatically rotated daily. View current logs:

```bash
# Windows
Get-Content logs/dialtutor_*.log -Tail 50

# Linux/macOS
tail -f logs/dialtutor_*.log
```

### Session Analytics

Sessions are saved as JSON in `/data/`:

```bash
# Count total sessions
ls data/ | wc -l

# View specific session
cat data/session_CA1234567890.json
```

## Maintenance

### Regular Tasks

- Monitor API usage (Twilio Dashboard)
- Review error logs for patterns
- Update dependencies: `pip install --upgrade -r requirements.txt`
- Backup session data regularly
- Test failover procedures

### Scaling Considerations

- **Concurrent Calls**: Currently 2-3 (trial), upgrade plan for 100+
- **Response Latency**: Optimize Whisper model size
- **Storage**: Archive old sessions to cloud storage (S3)
- **Database**: Migrate to PostgreSQL for millions of sessions

## Next Steps

1. ✅ Complete basic setup
2. 🔗 Configure Twilio webhook
3. 📞 Make test calls
4. 📊 Monitor sessions
5. 🚀 Deploy to production
6. 📈 Gather metrics and iterate

For detailed API documentation, see API.md
For architecture details, see ARCHITECTURE.md
