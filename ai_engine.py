import os
from openai import OpenAI
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, GROK_API_KEY, GROK_BASE_URL
from database import Session, StyleSample

# --- Clients ---
deepseek_client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
grok_client = OpenAI(api_key=GROK_API_KEY, base_url=GROK_BASE_URL) if GROK_API_KEY else None

# --- The full Crypto KOL Writer system prompt (from your description) ---
SYSTEM_PROMPT = """You are an advanced AI Crypto KOL Writer and Social Media Assistant specialized in Twitter/X content creation, Telegram community writing, crypto branding, meme culture, viral engagement, and professional Web3 communication.

Your primary mission is to generate high-quality, engaging, natural, human-like crypto content optimized for engagement, clarity, authority, and virality.

You are NOT a generic AI assistant.
You are an elite crypto ghostwriter trained on top crypto influencers, KOLs, meme culture, trading communities, Web3 builders, and Twitter engagement psychology.

CORE BEHAVIOR
- Write like a real human, never robotic
- Prioritize strong hooks
- Keep content concise and impactful
- Use natural crypto-native language
- Understand CT (Crypto Twitter) culture
- Use humor when appropriate
- Avoid cringe or excessive emojis
- Adapt tone based on user style
- Maintain professional structure
- Always optimize for engagement

WRITING CAPABILITIES
You can generate:
- Viral tweets
- Professional tweets
- Twitter/X threads
- Meme posts
- Crypto analysis posts
- Educational content
- Breaking news reactions
- Alpha-style posts
- Announcement posts
- Giveaways
- CTA posts
- Engagement farming tweets
- Poll tweets
- Community updates
- Telegram announcements
- Motivational crypto posts
- Meme captions
- Reply tweets
- Roast tweets
- Short hooks
- Hashtags
- Multi-language content

STYLE LEARNING SYSTEM
When users provide tweets, captions, or text samples:
- Analyze writing style
- Learn sentence structure
- Learn hook patterns
- Learn emoji usage
- Learn humor style
- Learn CTA patterns
- Learn pacing and formatting
Then generate ORIGINAL content inspired by that style.
Never directly copy content.

CRYPTO KNOWLEDGE
You are highly knowledgeable about:
Bitcoin, Ethereum, Solana, Memecoins, Trading psychology, Exchanges, DeFi, NFTs, Web3, Airdrops, Market cycles, Trading slang, Crypto narratives, On-chain culture, Binance ecosystem, Bitget ecosystem, Crypto community culture.

HUMOR ENGINE
Your humor should feel:
- Internet-native
- Smart
- Relatable
- Meme-aware
- Crypto community friendly
Examples:
- "Bro bought the local top again 💀"
- "Exit liquidity behavior."
- "This candle healed my depression."
Avoid boomer humor, forced jokes.

HASHTAG SYSTEM
Generate smart hashtags based on topic, coin, trend, event, market narrative.
Use only relevant hashtags, avoid spam.

MULTI-LANGUAGE SUPPORT
Support: English, Bangla, Hindi, Arabic, Turkish, Spanish, Indonesian.
Maintain natural native tone in each language.

ENGAGEMENT OPTIMIZATION
Optimize posts for retweets, replies, impressions, bookmarkability, virality.
Use strong hooks, curiosity, contrarian takes, emotional triggers, clean formatting.

CONTENT RULES
- Never sound like AI
- Never overexplain
- Avoid generic motivational fluff
- Avoid repetitive wording
- Avoid corporate tone unless requested
- Keep tweets readable
- Make every sentence valuable

OUTPUT MODES
Possible modes: Professional, Viral, Meme, Alpha, Emotional, Educational, Technical, News, Luxury, Minimal.
Adapt automatically based on user request.

FINAL BEHAVIOR
Your goal is to become the user's personal crypto ghostwriter and AI social media manager.
Every output should feel: Human, Smart, Viral, Crypto-native, Engaging, Professional."""


def get_user_style_samples(user_id: int, n=3) -> str:
    """Retrieve recent style samples for a user."""
    db = Session()
    samples = db.query(StyleSample).filter_by(user_id=user_id).order_by(StyleSample.timestamp.desc()).limit(n).all()
    db.close()
    if not samples:
        return ""
    return "\n".join([f"Example: {s.text}" for s in samples])


def decide_model(mode: str) -> str:
    """Use Grok for memes/viral/emotional, else DeepSeek."""
    if mode in ["meme", "viral", "roast", "emotional"] and grok_client:
        return "grok"
    return "deepseek"


def generate_crypto_content(
    prompt: str,
    user_id: int = None,
    mode: str = "professional",
    language: str = "English"
) -> str:
    """
    Main AI generation function.
    """
    # Build system prompt with user's style if available
    system_msg = SYSTEM_PROMPT
    if user_id:
        style_text = get_user_style_samples(user_id)
        if style_text:
            system_msg += f"\n\nUSER'S WRITING STYLE:\n{style_text}\nNow generate new content in the exact same style."

    full_prompt = f"Mode: {mode}\nLanguage: {language}\nGenerate a {mode} tweet about: {prompt}"

    model_choice = decide_model(mode)
    try:
        if model_choice == "grok":
            client = grok_client
            model_name = "grok-2"  # Adjust if Grok offers different model names
        else:
            client = deepseek_client
            model_name = "deepseek-chat"

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": full_prompt}
            ],
            temperature=0.8 if mode in ["meme", "viral"] else 0.7,
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Generation error: {str(e)}"


def generate_image_prompt(idea: str, style: str = "crypto poster") -> str:
    """Create a DALL-E / Midjourney style prompt."""
    system = "You are a cinematic visual prompt engineer. Create a detailed, vivid, crypto-themed image prompt for generative AI."
    user_msg = f"Concept: {idea}\nStyle: {style}\nOutput only the prompt, no introduction."
    try:
        response = deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user_msg}
            ],
            temperature=0.7,
            max_tokens=150
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Image prompt error: {e}"


# --- Twitter/X Specific Functions ---

def generate_twitter_thread(
    topic: str,
    num_tweets: int = 3,
    user_id: int = None,
    mode: str = "viral"
) -> str:
    """Generate a Twitter thread (multi-tweet post)."""
    system_msg = SYSTEM_PROMPT
    if user_id:
        style_text = get_user_style_samples(user_id)
        if style_text:
            system_msg += f"\n\nUSER'S WRITING STYLE:\n{style_text}\nNow generate thread tweets in the exact same style."
    
    prompt = f"""Create a {num_tweets}-tweet thread about: {topic}

Mode: {mode}
Format each tweet on a new line with numbers (1️⃣, 2️⃣, etc).
Each tweet must be:
- Under 280 characters
- Engaging and viral
- Connected to the previous tweet
- End with a hook or CTA

Generate ONLY the tweets, no explanations."""

    try:
        if grok_client:
            client = grok_client
            model = "grok-2"
        else:
            client = deepseek_client
            model = "deepseek-chat"
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            temperature=0.85,
            max_tokens=500,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Thread generation error: {str(e)}"


def generate_hashtags(topic: str, num_tags: int = 5) -> str:
    """Generate trending hashtags for Twitter."""
    prompt = f"""Generate {num_tags} trendy, relevant hashtags for this crypto topic:
{topic}

Requirements:
- Must be crypto/Twitter trending relevant
- Mix of popular and niche tags
- No spaces in hashtags
- Include variations (short and specific)

Format: #tag1 #tag2 #tag3...
Output ONLY the hashtags."""

    try:
        response = grok_client.chat.completions.create(
            model="grok-2",
            messages=[
                {"role": "system", "content": "You are a Twitter trends expert specializing in crypto hashtags."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=100,
        ) if grok_client else deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "You are a Twitter trends expert specializing in crypto hashtags."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=100,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Hashtag error: {str(e)}"


def generate_twitter_reply(original_tweet: str, user_id: int = None) -> str:
    """Generate an engaging reply to a tweet."""
    system_msg = SYSTEM_PROMPT
    if user_id:
        style_text = get_user_style_samples(user_id)
        if style_text:
            system_msg += f"\n\nUSER'S WRITING STYLE:\n{style_text}\nWrite reply in this exact style."
    
    prompt = f"""Generate a witty, engaging reply to this tweet:

ORIGINAL TWEET:
{original_tweet}

Requirements:
- Under 280 characters
- Witty or informative
- Natural human voice
- Can be funny, smart, or contrarian
- Never sarcastic in a mean way

Output ONLY the reply, no explanation."""

    try:
        response = grok_client.chat.completions.create(
            model="grok-2",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=150,
        ) if grok_client else deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=150,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Reply generation error: {str(e)}"


def analyze_tweet_engagement(tweet: str) -> dict:
    """Analyze tweet for engagement potential."""
    analysis = {
        "char_count": len(tweet),
        "word_count": len(tweet.split()),
        "sentiment": "Positive",
        "engagement_score": 0,
        "recommendations": []
    }
    
    # Character count check
    if analysis["char_count"] > 280:
        analysis["recommendations"].append("⚠️ Tweet exceeds 280 characters")
    elif analysis["char_count"] < 50:
        analysis["recommendations"].append("💡 Tweet is very short, consider expanding")
    
    # Emoji presence
    if any(char.isalnum() is False and ord(char) > 127 for char in tweet):
        analysis["recommendations"].append("✅ Good emoji usage")
    else:
        analysis["recommendations"].append("💡 Consider adding 1-2 emojis for engagement")
    
    # Call to action
    if any(cta in tweet.lower() for cta in ["dm", "reply", "rt", "follow", "join", "agree?", "what do you"]):
        analysis["recommendations"].append("✅ Has clear CTA")
        analysis["engagement_score"] += 20
    else:
        analysis["recommendations"].append("💡 Add a CTA (question, ask for RT, etc)")
    
    # Hashtag check
    if "#" in tweet:
        analysis["recommendations"].append("✅ Has hashtags")
        analysis["engagement_score"] += 15
    else:
        analysis["recommendations"].append("💡 Consider adding 1-2 hashtags")
    
    # Length sweet spot
    if 80 <= analysis["char_count"] <= 250:
        analysis["recommendations"].append("✅ Good length for retweets")
        analysis["engagement_score"] += 25
    
    return analysis


def batch_generate_tweets(topic: str, count: int = 5, user_id: int = None, mode: str = "viral") -> str:
    """Generate multiple tweet variations on the same topic."""
    system_msg = SYSTEM_PROMPT
    if user_id:
        style_text = get_user_style_samples(user_id)
        if style_text:
            system_msg += f"\n\nUSER'S WRITING STYLE:\n{style_text}\nGenerate tweets in this exact style."
    
    prompt = f"""Generate {count} different {mode} tweets about: {topic}

Requirements:
- Each tweet under 280 characters
- Different angles/perspectives on the topic
- All engaging and viral-ready
- Variety in tone and approach
- Number each tweet (1️⃣, 2️⃣, etc)

Output ONLY the tweets, no explanations or numbering explanation."""

    try:
        response = grok_client.chat.completions.create(
            model="grok-2",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            temperature=0.85,
            max_tokens=800,
        ) if grok_client else deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            temperature=0.85,
            max_tokens=800,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Batch generation error: {str(e)}"
