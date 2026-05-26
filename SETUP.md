# 🚀 Setup Guide - Crypto KOL Twitter Writer Bot

## Step-by-Step Setup Instructions

### Prerequisites
- Python 3.10 or higher
- Telegram account
- Grok API key from [x.ai](https://api.x.ai/)
- (Optional) DeepSeek API key from [deepseek.com](https://www.deepseek.com/)

---

## Step 1: Get Your Telegram Bot Token

1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Follow the instructions:
   - Choose a name (e.g., "Crypto KOL Writer")
   - Choose a username (e.g., "kol_writer_bot")
4. Copy the **API token** (looks like: `123456789:ABCdefGHIjklmnoPQRstuvWxyz`)
5. Save it for the `.env` file

---

## Step 2: Get Your Admin ID

1. Open Telegram and search for **@userinfobot**
2. Send any message
3. It will reply with your **User ID**
4. Save it for the `.env` file

---

## Step 3: Get Grok API Key

1. Visit [console.x.ai](https://console.x.ai/)
2. Sign in with your X (Twitter) account
3. Create a new API key
4. Copy the key (starts with `xai-`)
5. Save it for the `.env` file

---

## Step 4: Clone and Setup Project

```bash
# Navigate to your KOL-main folder
cd KOL-main

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Step 5: Create .env File

Create a file named `.env` in the `KOL-main` folder:

```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=your_admin_id_here
GROK_API_KEY=xai_your_grok_key_here
GROK_BASE_URL=https://api.x.ai/v1
DEEPSEEK_API_KEY=sk_your_deepseek_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

**Example .env:**
```env
BOT_TOKEN=123456789:ABCdefGHIjklmnoPQRstuvWxyz
ADMIN_IDS=987654321
GROK_API_KEY=xai-W5Lns0rFO3gJQ6aReoMY6wIFz2FHiclPecx4PgH8SiyX1eTDbfm1XwUt0fXiXkmOc4lc8qQN5dj2hUm9
GROK_BASE_URL=https://api.x.ai/v1
DEEPSEEK_API_KEY=sk-02d7b2ca4f43478785af120c55517a3f
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

---

## Step 6: Run the Bot

```bash
python bot.py
```

You should see:
```
Bot started successfully!
```

---

## Step 7: Test the Bot

1. Open Telegram
2. Search for your bot username (e.g., @kol_writer_bot)
3. Send `/start`
4. Bot should respond with welcome message

---

## Step 8: Set Up Premium Pricing (Optional)

As admin, send these commands to the bot:

```
/setprice 49
/setaddress 0x1234567890abcdef1234567890abcdef12345678
```

---

## Step 9: Activate Users

When users pay and send you the transaction hash:

```
/verify <user_id>
```

This grants them premium access.

---

## 🎯 First Commands to Try

Once bot is running, send:

```
/help          # See all commands
/generate viral Bitcoin pumping   # Generate a tweet
/thread Ethereum scaling          # Create a thread
/status        # Check premium status
```

---

## 🔧 Troubleshooting

### Bot doesn't start
- Check `.env` file exists
- Verify BOT_TOKEN is correct
- Check Python version: `python --version`

### "Missing environment variable" error
- Make sure `.env` file is in the same folder as `bot.py`
- Check spelling of variable names
- Restart bot after editing `.env`

### API errors
- Verify Grok API key is valid
- Check you're using correct base URLs
- Ensure API account has sufficient credits

### Bot doesn't respond
- Make sure bot is running (no errors in terminal)
- Check you have premium status with `/status`
- Try `/help` to see if bot is alive

---

## 📊 Project Structure

```
KOL-main/
├── bot.py              # Main bot file
├── ai_engine.py        # AI content generation
├── config.py           # Configuration loader
├── database.py         # Database models
├── requirements.txt    # Python dependencies
├── bot.db              # SQLite database (created on first run)
├── .env                # Environment variables (YOU CREATE THIS)
└── venv/               # Virtual environment
```

---

## 🚀 Production Deployment

### Option 1: Linux Server (Recommended)

```bash
# SSH into your server
ssh user@your-server.com

# Clone project
git clone your-repo
cd KOL-main

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env with your keys
nano .env

# Run in background
nohup python bot.py > bot.log 2>&1 &

# View logs
tail -f bot.log
```

### Option 2: Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "bot.py"]
```

```bash
docker build -t kol-bot .
docker run -d --env-file .env kol-bot
```

### Option 3: Railway/Render/Heroku

1. Push project to GitHub
2. Connect to Railway/Render/Heroku
3. Add environment variables
4. Deploy

---

## 💾 Backup & Maintenance

### Backup Database
```bash
cp bot.db bot.db.backup
```

### View Database
```bash
sqlite3 bot.db
```

### Keep Logs
```bash
python bot.py >> bot.log 2>&1 &
```

---

## 📞 Support

- **Grok API Docs**: [x.ai/api](https://x.ai/)
- **aiogram Docs**: [aiogram.dev](https://aiogram.dev/)
- **Telegram Bot API**: [core.telegram.org/bots/api](https://core.telegram.org/bots/api)

---

## ✅ Checklist

- [ ] Python 3.10+ installed
- [ ] Telegram bot token obtained
- [ ] Admin ID obtained
- [ ] Grok API key obtained
- [ ] `.env` file created with all keys
- [ ] `pip install -r requirements.txt` completed
- [ ] `python bot.py` running without errors
- [ ] `/start` command works in Telegram
- [ ] Premium pricing configured
- [ ] Users can generate content

---

**You're all set! 🎉 Start generating viral tweets!**
