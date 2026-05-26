# 🤖 Crypto KOL Twitter Writer Bot

An advanced Telegram bot for generating viral Twitter/X content using **Grok AI** and **DeepSeek APIs**. Perfect for crypto KOLs, influencers, and content creators.

## ✨ Features

### 🐦 Twitter Content Generation
- **Single Tweets**: Generate viral, professional, meme, or alpha tweets
- **Twitter Threads**: Create multi-tweet threads (3+ tweets)
- **Batch Generation**: Generate 5 different tweet variations
- **Smart Replies**: Write witty, engaging replies to any tweet
- **Hashtag Generator**: Get trending crypto hashtags
- **Tweet Analysis**: Analyze engagement potential and get recommendations

### 🎨 AI Writing Modes
- **Professional**: Corporate, serious crypto news
- **Viral**: Engagement-optimized, meme-friendly
- **Meme**: Humorous, laugh-inducing posts
- **Alpha**: Trading insights, exclusive takes
- **Emotional**: Motivational, story-driven content
- **Educational**: Learning-focused posts
- **Technical**: Deep technical analysis
- **News**: Breaking news reactions
- **Luxury**: High-end, premium positioning
- **Minimal**: Minimal, concise posts

### 🧠 Style Learning System
- **Personal Style Training**: Teach the bot your unique writing style
- **Style Samples**: Upload tweets/captions for analysis
- **Personalized Generation**: All future content adapts to your style

### 💎 Premium Features
- All content generation features
- Unlimited tweet generation
- Advanced API usage (Grok for creative content)
- Style training and customization
- Priority processing

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Telegram Bot Token
- Grok API Key (x.ai)
- DeepSeek API Key (optional, for fallback)
- Admin Telegram ID

### Installation

1. **Clone & Setup**
```bash
cd KOL-main
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure Environment**
Create `.env` file:
```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=your_admin_id
GROK_API_KEY=your_grok_api_key
GROK_BASE_URL=https://api.x.ai/v1
DEEPSEEK_API_KEY=your_deepseek_key
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

3. **Run Bot**
```bash
python bot.py
```

## 📱 Commands

### Content Generation
| Command | Usage | Example |
|---------|-------|---------|
| `/generate` | `<mode> <topic>` | `/generate viral Bitcoin bull run` |
| `/thread` | `<topic>` | `/thread Ethereum scaling solutions` |
| `/batch` | `<topic>` | `/batch Solana ecosystem news` |
| `/reply` | `<tweet>` | `/reply Bitcoin is digital gold` |
| `/hashtags` | `<topic>` | `/hashtags Solana NFTs` |
| `/analyze` | `<tweet>` | `/analyze Your tweet here` |

### Style & Training
| Command | Usage | Example |
|---------|-------|---------|
| `/train` | Start training mode | Send your tweets |
| `/done_training` | Finish training | Save your style |

### Account Management
| Command | Usage |
|---------|-------|
| `/status` | Check premium status |
| `/upgrade` | View upgrade options |
| `/help` | View all commands |
| `/start` | Start the bot |

### Admin Commands
| Command | Usage | Example |
|---------|-------|---------|
| `/setprice` | `<amount>` | `/setprice 49` |
| `/setaddress` | `<wallet>` | `/setaddress 0xAbc...` |
| `/verify` | `<user_id>` | `/verify 123456789` |

## 💡 Usage Examples

### Generate a Viral Tweet
```
/generate viral Bitcoin pumping
```
Returns: A short, punchy Bitcoin tweet optimized for engagement

### Create a Twitter Thread
```
/thread Ethereum's Layer 2 scaling
```
Returns: 3 connected tweets about Ethereum L2s

### Get 5 Tweet Variations
```
/batch Solana ecosystem updates
```
Returns: 5 different angles on Solana news

### Write a Reply
```
/reply Bitcoin is the most important invention since electricity
```
Returns: A witty, engaging reply to the tweet

### Generate Hashtags
```
/hashtags DeFi protocols
```
Returns: Trending hashtags like #DeFi #Blockchain #Ethereum

### Analyze Tweet Quality
```
/analyze GM ser, Bitcoin is up 5% today. What are your moves?
```
Returns: Character count, engagement score, and recommendations

## 🎯 Premium System

### Pricing
Default: **$49 USDT** (configurable by admin)

### How to Upgrade
1. Send payment to wallet address
2. Message admin with transaction hash
3. Admin verifies and activates premium
4. All features unlocked immediately

### Admin Verification
```
/verify 123456789
```

## 🤖 How It Works

### AI Models
- **Grok API** (x.ai): Used for creative, viral content (memes, viral, emotional modes)
- **DeepSeek API**: Fallback for technical content and analysis

### Architecture
```
Telegram Bot (aiogram)
    ↓
Premium Gate Middleware
    ↓
AI Engine (Grok/DeepSeek)
    ↓
SQLite Database
```

### Database Schema
- **Users**: Telegram ID, premium status, username
- **StyleSamples**: User tweet samples for style learning
- **SystemSettings**: Bot configuration (price, wallet)

## 🔧 Configuration

### Change Premium Price
```
/setprice 99
```

### Change Payment Wallet
```
/setaddress 0x1234567890abcdef
```

### Verify Premium User
```
/verify 987654321
```

## 📊 Tweet Analysis Metrics

The `/analyze` command provides:
- **Character Count**: How many characters (280 max for Twitter)
- **Word Count**: Number of words
- **Engagement Score**: 0-100 rating
- **Recommendations**:
  - ✅ Has CTA (Call To Action)
  - ✅ Optimal length
  - 💡 Add hashtags
  - 💡 Add emojis
  - ⚠️ Exceeds character limit

## 🌍 Supported Languages

The bot supports content generation in:
- English
- Bangla
- Hindi
- Arabic
- Turkish
- Spanish
- Indonesian

## 🚀 Advanced Features

### Style Learning
1. Send `/train`
2. Send tweets/captions one by one
3. Send `/done_training`
4. Bot learns your unique style
5. All future /generate commands use your style

### Batch Generation
Get 5 different approaches to the same topic:
```
/batch Your topic here
```

### Thread Creation
Create engaging multi-tweet threads:
```
/thread Your topic here
```

Returns 3 numbered tweets that flow together.

## 🛡️ Security

- **Admin-only commands**: Set price, verify users
- **Premium gating**: Features require premium status
- **Environment variables**: Keep API keys in .env
- **Database**: Local SQLite with user tracking

## 📝 Troubleshooting

### Bot doesn't respond
- Check bot token in .env
- Verify admin ID is correct
- Check internet connection

### API errors
- Verify Grok API key is valid
- Check API rate limits
- Ensure DeepSeek fallback is configured

### Premium features locked
- Send `/status` to check status
- Contact admin with transaction hash
- Admin must run `/verify <user_id>`

## 🔄 Deployment

### Local Development
```bash
python bot.py
```

### Production (Linux)
```bash
nohup python bot.py > bot.log 2>&1 &
```

### Docker (Optional)
```dockerfile
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "bot.py"]
```

## 📞 Support

- **Telegram Bot**: @your_bot_handle
- **Admin Contact**: Set in /upgrade response
- **Issues**: Check troubleshooting section

## 📄 License

This project is proprietary. Use for authorized purposes only.

## 🎉 Features Roadmap

- [ ] Image generation integration (DALL-E, Midjourney)
- [ ] Copy trending tweets from X API
- [ ] Multi-language thread generation
- [ ] Twitter analytics integration
- [ ] Scheduling posts to Twitter
- [ ] A/B testing variations
- [ ] Webhook for post notifications

---

**Made with ❤️ for Crypto KOLs**
