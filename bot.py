import asyncio
from functools import wraps
from contextlib import suppress

from aiogram import Bot, Dispatcher, types, F, BaseMiddleware
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from database import Session, User, SystemSettings, StyleSample
from config import BOT_TOKEN, ADMIN_IDS
from ai_engine import (
    generate_crypto_content, 
    generate_image_prompt,
    generate_twitter_thread,
    generate_hashtags,
    generate_twitter_reply,
    analyze_tweet_engagement,
    batch_generate_tweets
)

# Debug: Check token
print(f"🔍 DEBUG - Token loaded: {BOT_TOKEN[:20]}..." if len(BOT_TOKEN) > 20 else f"🔍 DEBUG - Token: {BOT_TOKEN}")

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# ---------- Helpers ----------

def get_db():
    return Session()

def get_user(telegram_id: int):
    db = get_db()
    user = db.query(User).filter_by(telegram_id=telegram_id).first()
    db.close()
    return user

def get_settings():
    db = get_db()
    settings = db.query(SystemSettings).first()
    if not settings:
        settings = SystemSettings()
        db.add(settings)
        db.commit()
    db.close()
    return settings

def is_admin(telegram_id: int) -> bool:
    return telegram_id in ADMIN_IDS

# FIX: Added @wraps so aiogram can see the real function name
def require_admin(func):
    @wraps(func)
    async def wrapper(message: types.Message, *args, **kwargs):
        if not is_admin(message.from_user.id):
            await message.answer("⛔ Admin only.")
            return
        return await func(message, *args, **kwargs)
    return wrapper


# ---------- FSM for style training ----------

class Training(StatesGroup):
    collecting = State()


# ---------- FIX: Auto-register as proper middleware (passes through to next handler) ----------

class AutoRegisterMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: types.Message, data: dict):
        db = get_db()
        existing = db.query(User).filter_by(telegram_id=event.from_user.id).first()
        if not existing:
            new_user = User(
                telegram_id=event.from_user.id,
                username=event.from_user.username
            )
            db.add(new_user)
            db.commit()
        db.close()
        return await handler(event, data)  # <-- critical: pass to next handler


# ---------- Premium gate middleware ----------

class PremiumGateMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: types.Message, data: dict):
        premium_commands = ['/generate', '/image', '/train', '/thread', '/batch', '/reply', '/hashtags', '/analyze']
        text = event.text or ''
        if any(text.startswith(cmd) for cmd in premium_commands):
            user = get_user(event.from_user.id)
            if not user or not user.is_premium:
                await event.answer("❌ This is a premium feature.\nUse /upgrade to unlock.")
                return
        return await handler(event, data)


# FIX: Register middlewares BEFORE handlers
dp.message.middleware(AutoRegisterMiddleware())
dp.message.middleware(PremiumGateMiddleware())


# ---------- /start ----------

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🤖 <b>Crypto KOL Twitter Writer</b>\n"
        "Your AI ghostwriter for viral tweets and crypto content\n\n"
        "✨ <b>Features:</b>\n"
        "• Generate viral tweets with Grok AI\n"
        "• Create Twitter threads\n"
        "• Batch tweet generation (5 variations)\n"
        "• Write witty replies\n"
        "• Get trending hashtags\n"
        "• Analyze tweet engagement\n"
        "• Learn your writing style\n\n"
        "<b>Quick Start:</b>\n"
        "/help - See all commands\n"
        "/generate viral Bitcoin pumping - Generate a tweet\n"
        "/thread Ethereum scaling - Create a thread\n"
        "/upgrade - Unlock premium features"
    )


# ---------- /help ----------

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "<b>📱 TWITTER/X CONTENT GENERATION</b>\n"
        "/generate &lt;mode&gt; &lt;topic&gt; - Create single tweet\n"
        "/thread &lt;topic&gt; - Generate Twitter thread (3+ tweets)\n"
        "/batch &lt;topic&gt; - Generate 5 tweet variations\n"
        "/reply &lt;tweet&gt; - Create witty reply\n"
        "/hashtags &lt;topic&gt; - Get trending hashtags\n"
        "/analyze &lt;tweet&gt; - Analyze tweet engagement\n\n"
        "<b>🎨 CONTENT & TRAINING</b>\n"
        "/train - Learn your writing style\n"
        "/image &lt;idea&gt; - AI image prompt generator\n"
        "/done_training - Finish style training\n\n"
        "<b>💎 ACCOUNT</b>\n"
        "/upgrade - Unlock premium features\n"
        "/status - Check premium status\n\n"
        "<b>MODES:</b> professional, viral, meme, alpha, emotional, educational, technical, news\n\n"
        "<b>EXAMPLES:</b>\n"
        "/generate viral Bitcoin bull run\n"
        "/thread Ethereum Layer 2 solutions\n"
        "/batch Solana ecosystem news"
    )


# ---------- /upgrade ----------

@dp.message(Command("upgrade"))
async def cmd_upgrade(message: types.Message):
    settings = get_settings()
    price = settings.premium_price
    address = settings.payment_address
    await message.answer(
        f"💎 <b>Premium Upgrade</b>\n\n"
        f"Price: <b>{price} USDT</b> (BSC/ERC20/TRC20)\n"
        f"Wallet: <code>{address}</code>\n\n"
        f"1️⃣ Send <b>{price} USDT</b> to the wallet above.\n"
        f"2️⃣ Contact admin with transaction hash.\n"
        f"3️⃣ Admin will verify and activate your premium.\n\n"
        f"Admin: @your_admin (change in code)"
    )


# ---------- /status ----------

@dp.message(Command("status"))
async def cmd_status(message: types.Message):
    user = get_user(message.from_user.id)
    if user and user.is_premium:
        await message.answer("✅ <b>Premium active</b>")
    else:
        await message.answer("❌ Free user. Use /upgrade to unlock premium.")


# ---------- /generate (premium) ----------

@dp.message(Command("generate"))
async def cmd_generate(message: types.Message, command: CommandObject):
    args = command.args
    if not args:
        await message.answer("Usage: /generate &lt;mode&gt; &lt;topic&gt;\nExample: /generate meme Solana memecoins")
        return

    parts = args.split(maxsplit=1)
    valid_modes = ["professional", "viral", "meme", "alpha", "emotional", "educational", "technical", "news", "luxury", "minimal"]

    mode = "professional"
    topic = args

    if parts[0].lower() in valid_modes:
        mode = parts[0].lower()
        topic = parts[1] if len(parts) > 1 else "crypto market"

    await message.answer("✍️ Generating...")

    content = generate_crypto_content(
        prompt=topic,
        user_id=message.from_user.id,
        mode=mode,
        language="English"
    )
    await message.answer(content)


# ---------- /image (premium) ----------

@dp.message(Command("image"))
async def cmd_image(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /image &lt;idea&gt;\nExample: /image Bull breaking through resistance")
        return

    prompt = generate_image_prompt(command.args)
    await message.answer(f"<b>Generated Image Prompt:</b>\n<code>{prompt}</code>")


# ---------- /thread - Twitter Thread (premium) ----------

@dp.message(Command("thread"))
async def cmd_thread(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /thread &lt;topic&gt;\nExample: /thread Ethereum scaling solutions")
        return
    
    await message.answer("🧵 Generating Twitter thread...")
    thread = generate_twitter_thread(
        topic=command.args,
        num_tweets=3,
        user_id=message.from_user.id,
        mode="viral"
    )
    await message.answer(f"<b>Twitter Thread:</b>\n\n{thread}")


# ---------- /batch - Batch Tweet Generation (premium) ----------

@dp.message(Command("batch"))
async def cmd_batch(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /batch &lt;topic&gt;\nExample: /batch Bitcoin ETF approval")
        return
    
    await message.answer("📝 Generating 5 tweet variations...")
    tweets = batch_generate_tweets(
        topic=command.args,
        count=5,
        user_id=message.from_user.id,
        mode="viral"
    )
    await message.answer(f"<b>Tweet Variations:</b>\n\n{tweets}")


# ---------- /reply - Generate Twitter Reply (premium) ----------

@dp.message(Command("reply"))
async def cmd_reply(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /reply &lt;tweet text&gt;\nExample: /reply Bitcoin is digital gold")
        return
    
    await message.answer("💬 Generating witty reply...")
    reply = generate_twitter_reply(
        original_tweet=command.args,
        user_id=message.from_user.id
    )
    await message.answer(f"<b>Your Reply:</b>\n\n{reply}")


# ---------- /hashtags - Hashtag Generator (premium) ----------

@dp.message(Command("hashtags"))
async def cmd_hashtags(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /hashtags &lt;topic&gt;\nExample: /hashtags Solana NFTs")
        return
    
    await message.answer("🏷️ Generating hashtags...")
    hashtags = generate_hashtags(topic=command.args, num_tags=6)
    await message.answer(f"<b>Trending Hashtags:</b>\n{hashtags}")


# ---------- /analyze - Tweet Engagement Analysis ----------

@dp.message(Command("analyze"))
async def cmd_analyze(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /analyze &lt;tweet text&gt;\nExample: /analyze Your tweet here")
        return
    
    analysis = analyze_tweet_engagement(command.args)
    recommendations = "\n".join(analysis["recommendations"])
    
    await message.answer(
        f"<b>📊 Tweet Analysis</b>\n\n"
        f"<b>Character Count:</b> {analysis['char_count']}/280\n"
        f"<b>Word Count:</b> {analysis['word_count']}\n"
        f"<b>Engagement Score:</b> {analysis['engagement_score']}/100\n\n"
        f"<b>💡 Recommendations:</b>\n{recommendations}"
    )


# ---------- Style Training (premium, FSM) ----------

@dp.message(Command("train"))
async def train_start(message: types.Message, state: FSMContext):
    await state.set_state(Training.collecting)
    await message.answer(
        "📚 <b>Style Training Mode</b>\n\n"
        "Send me your tweets, captions, or threads one by one.\n"
        "I'll learn your writing style.\n"
        "When finished, send /done_training"
    )

@dp.message(Training.collecting, F.text & ~F.text.startswith('/'))
async def collect_style(message: types.Message, state: FSMContext):
    db = get_db()
    sample = StyleSample(user_id=message.from_user.id, text=message.text, category="tweet")
    db.add(sample)
    db.commit()
    db.close()
    await message.answer("✅ Sample stored. Send more or /done_training")

@dp.message(Training.collecting, Command("done_training"))
async def finish_training(message: types.Message, state: FSMContext):
    await state.clear()
    db = get_db()
    count = db.query(StyleSample).filter_by(user_id=message.from_user.id).count()
    db.close()
    await message.answer(f"✅ Training finished. I learned from {count} samples. Your style will now be used in /generate.")


# ---------- ADMIN COMMANDS ----------

@dp.message(Command("setprice"))
@require_admin
async def cmd_setprice(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /setprice 49")
        return
    try:
        new_price = float(command.args)
    except ValueError:
        await message.answer("❌ Invalid number.")
        return

    db = get_db()
    settings = db.query(SystemSettings).first()
    if not settings:
        settings = SystemSettings()
        db.add(settings)
    settings.premium_price = new_price
    db.commit()
    db.close()
    await message.answer(f"✅ Premium price updated to <b>{new_price} USDT</b>")


@dp.message(Command("setaddress"))
@require_admin
async def cmd_setaddress(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /setaddress 0xAbc...")
        return

    new_addr = command.args.strip()
    db = get_db()
    settings = db.query(SystemSettings).first()
    if not settings:
        settings = SystemSettings()
        db.add(settings)
    settings.payment_address = new_addr
    db.commit()
    db.close()
    await message.answer(f"✅ Payment address updated to:\n<code>{new_addr}</code>")


@dp.message(Command("verify"))
@require_admin
async def cmd_verify(message: types.Message, command: CommandObject):
    if not command.args:
        await message.answer("Usage: /verify &lt;user_id&gt;")
        return
    try:
        uid = int(command.args)
    except ValueError:
        await message.answer("❌ Invalid user ID.")
        return

    db = get_db()
    user = db.query(User).filter_by(telegram_id=uid).first()
    if not user:
        db.close()
        await message.answer("User not found. They must /start the bot first.")
        return
    if user.is_premium:
        db.close()
        await message.answer("User is already premium.")
        return

    user.is_premium = True
    db.commit()
    db.close()
    await message.answer(f"✅ User <b>{uid}</b> upgraded to premium.")

    with suppress(Exception):
        await bot.send_message(uid, "🎉 Your premium has been activated! Enjoy all features.")


# ---------- Error handler ----------

@dp.errors()
async def error_handler(update: types.Update, exception: Exception):
    print(f"Update {update} caused error {exception}")


# ---------- Main ----------

async def main():
    print("🤖 Bot starting...")
    db = get_db()
    if not db.query(SystemSettings).first():
        db.add(SystemSettings())
        db.commit()
    db.close()
    print("✅ Bot is running. Press Ctrl+C to stop.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
