# 🔌 Grok & DeepSeek API Integration Guide

## Overview

This bot uses two AI APIs for different purposes:

- **Grok API** (x.ai): Creative, viral content generation
- **DeepSeek API**: Technical, analytical content (fallback)

---

## Grok API Setup

### Get Grok API Key

1. Visit [console.x.ai](https://console.x.ai/)
2. Sign in with X (Twitter) account
3. Click "Create API key"
4. Copy the key (format: `xai-xxxxxxxxxxxx...`)
5. Save in `.env`:

```env
GROK_API_KEY=xai-W5Lns0rFO3gJQ6aReoMY6wIFz2FHiclPecx4PgH8SiyX1eTDbfm1XwUt0fXiXkmOc4lc8qQN5dj2hUm9
GROK_BASE_URL=https://api.x.ai/v1
```

### Grok Models Available

As of May 2026:
- `grok-2`: Latest and recommended (what this bot uses)
- `grok-1`: Previous version

### Grok Pricing

Check current pricing at [x.ai/pricing](https://x.ai/pricing/)

### Rate Limits

- Requests per minute: Check your plan
- Token limits: Usually 128K context

---

## DeepSeek API Setup

### Get DeepSeek API Key

1. Visit [deepseek.com](https://www.deepseek.com/)
2. Create account / Sign in
3. Go to API section
4. Create API key
5. Copy key (format: `sk-xxxxxxxxxxxxx...`)
6. Save in `.env`:

```env
DEEPSEEK_API_KEY=sk-02d7b2ca4f43478785af120c55517a3f
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

### DeepSeek Models Available

- `deepseek-chat`: General purpose (this bot uses it)
- `deepseek-coder`: Code generation

### DeepSeek Pricing

Generally cheaper than Grok, good for fallback use.

---

## How the Bot Chooses Models

### Smart Model Selection

The `decide_model()` function automatically picks the best model:

```python
def decide_model(mode: str) -> str:
    """Use Grok for memes/viral/emotional, else DeepSeek."""
    if mode in ["meme", "viral", "roast", "emotional"] and grok_client:
        return "grok"
    return "deepseek"
```

### Model Usage by Command

| Command | Mode | Model | Purpose |
|---------|------|-------|---------|
| `/generate viral` | viral | Grok | Viral tweets |
| `/generate meme` | meme | Grok | Meme creation |
| `/thread` | viral | Grok | Thread creation |
| `/batch` | viral | Grok | Multiple variations |
| `/reply` | varies | Grok | Witty replies |
| `/hashtags` | - | Grok | Trending hashtags |
| `/generate professional` | professional | DeepSeek | Formal content |
| `/generate technical` | technical | DeepSeek | Technical analysis |

---

## API Costs Per 1M Tokens

### Grok API
- Input: ~$0.05/M tokens
- Output: ~$0.15/M tokens

### DeepSeek API
- Input: ~$0.014/M tokens
- Output: ~$0.28/M tokens

**Cost Estimation:**
- 1 tweet = ~50-100 input tokens, ~100-200 output tokens
- 1 thread = ~150 input tokens, ~300-400 output tokens
- Cost per tweet: ~$0.01-0.03

---

## Testing APIs

### Test Grok API

```python
from openai import OpenAI

client = OpenAI(
    api_key="xai-your-key-here",
    base_url="https://api.x.ai/v1"
)

response = client.chat.completions.create(
    model="grok-2",
    messages=[
        {"role": "user", "content": "Say 'Hello Grok'"}
    ]
)

print(response.choices[0].message.content)
```

### Test DeepSeek API

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-your-key-here",
    base_url="https://api.deepseek.com/v1"
)

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "user", "content": "Say 'Hello DeepSeek'"}
    ]
)

print(response.choices[0].message.content)
```

---

## Understanding Parameters

### Temperature (Creativity)

```python
temperature=0.8  # High = more creative
temperature=0.5  # Low = more focused
```

**Bot Usage:**
- Meme/Viral: 0.85 (very creative)
- General: 0.7 (balanced)
- Technical: 0.5 (focused)

### Max Tokens (Response Length)

```python
max_tokens=300  # Twitter tweet
max_tokens=500  # Thread
max_tokens=800  # Batch
```

### Top P (Diversity)

Not used in this bot, defaults to 1.0

---

## Troubleshooting APIs

### "Invalid API Key" Error

```
Solution:
1. Check key is correct in .env
2. Verify key still has access
3. Check API service status
4. Regenerate key if needed
```

### "Rate Limited" Error

```
Solution:
1. Wait and retry
2. Reduce requests
3. Upgrade API plan
4. Implement request queuing
```

### "Connection Timeout" Error

```
Solution:
1. Check internet connection
2. Verify base URLs are correct
3. Check API service status
4. Add retry logic
```

### Grok Not Available

```
Solution:
1. Check grok_client is initialized
2. Verify GROK_API_KEY is set
3. Falls back to DeepSeek automatically
```

---

## Monitoring API Usage

### Check Token Usage

Both Grok and DeepSeek return usage info:

```python
response = client.chat.completions.create(...)

print(f"Input tokens: {response.usage.prompt_tokens}")
print(f"Output tokens: {response.usage.completion_tokens}")
print(f"Total: {response.usage.total_tokens}")
```

### Track Monthly Costs

```bash
# Monitor .log files for API calls
grep "generation error\|success" bot.log | wc -l
```

### API Dashboard

- **Grok**: [console.x.ai](https://console.x.ai/) - Usage tab
- **DeepSeek**: [deepseek.com](https://www.deepseek.com/) - API usage

---

## Best Practices

### 1. Use Right Model for Task
- Creative/Viral → Grok
- Technical/Formal → DeepSeek

### 2. Optimize Prompts
- Clear instructions
- Examples if needed
- Specify output format
- Keep prompts concise

### 3. Cache Responses
```python
# Store generated tweets in database
db.add(GeneratedContent(user_id, content, mode))
```

### 4. Implement Fallbacks
```python
try:
    response = grok_client.chat.completions.create(...)
except:
    response = deepseek_client.chat.completions.create(...)
```

### 5. Monitor Costs
- Set monthly budget limits
- Track usage per user
- Implement usage quotas

### 6. Rate Limiting
```python
# Add cooldown between requests
import time
time.sleep(0.5)  # Prevent rate limits
```

---

## Advanced Configurations

### Fine-tuning for Your Use Case

Edit `ai_engine.py` to customize:

```python
def generate_crypto_content(
    prompt: str,
    user_id: int = None,
    mode: str = "professional",
    language: str = "English",
    temperature: float = 0.7,  # CUSTOMIZE HERE
    max_tokens: int = 300      # CUSTOMIZE HERE
) -> str:
```

### Custom System Prompts

Edit the `SYSTEM_PROMPT` variable in `ai_engine.py` to modify:
- Bot personality
- Writing style
- Content guidelines
- Language preferences

---

## API Comparison

| Feature | Grok | DeepSeek |
|---------|------|----------|
| **Speed** | Fast | Very Fast |
| **Creativity** | Excellent | Good |
| **Cost** | Higher | Lower |
| **Context** | 128K | 128K |
| **Best For** | Viral/Creative | Technical/Formal |
| **Availability** | Reliable | Reliable |

---

## Security Best Practices

### Never commit keys:
```bash
# .gitignore
.env
*.db
__pycache__/
venv/
```

### Rotate keys regularly:
- Change API keys monthly
- Regenerate if exposed
- Monitor for suspicious usage

### Rate limit by user:
```python
# Track API usage per user
user_api_calls = {}
```

---

## Future Enhancements

- [ ] Custom fine-tuned models
- [ ] Multi-turn conversations
- [ ] Vision API integration
- [ ] Real-time trending data
- [ ] A/B testing variants

---

## Support & Resources

- **Grok API Docs**: [api.x.ai/docs](https://api.x.ai/)
- **DeepSeek Docs**: [deepseek.com/docs](https://www.deepseek.com/docs)
- **OpenAI SDK**: [github.com/openai/openai-python](https://github.com/openai/openai-python)

---

**Keep your keys secure and monitor your API usage!**
