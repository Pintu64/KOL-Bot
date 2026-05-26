import os
from dotenv import load_dotenv, dotenv_values

# Ensure values from the local .env override any existing system env vars
load_dotenv(override=True)

# Force-read .env and set any missing/overridden values into os.environ
# This guarantees the BOT_TOKEN from the .env file is used even if a system
# environment variable exists with a different value.
_vals = dotenv_values()
if isinstance(_vals, dict):
    bot_from_env = _vals.get('BOT_TOKEN')
    if bot_from_env:
        os.environ['BOT_TOKEN'] = bot_from_env


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def parse_admin_ids(raw_admin_ids: str | None) -> list[int]:
    if not raw_admin_ids:
        raise RuntimeError("ADMIN_IDS is not set")

    admin_ids: list[int] = []
    for raw_id in raw_admin_ids.split(","):
        token = raw_id.strip()
        if not token:
            continue
        try:
            admin_ids.append(int(token))
        except ValueError as exc:
            raise RuntimeError(f"Invalid ADMIN_IDS entry: {token}") from exc

    if not admin_ids:
        raise RuntimeError("ADMIN_IDS is not set")

    return admin_ids


BOT_TOKEN = require_env("BOT_TOKEN")
ADMIN_IDS = parse_admin_ids(os.getenv("ADMIN_IDS"))

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL")
GROK_API_KEY = os.getenv("GROK_API_KEY")
GROK_BASE_URL = os.getenv("GROK_BASE_URL")
