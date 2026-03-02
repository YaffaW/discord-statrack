import os
from dotenv import load_dotenv

load_dotenv()

# Discord
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")

# Bot
BOT_PREFIX = "/"
INTENTS = {
    "message_content": True,
    "guilds": True,
    "guild_messages": True,
    "guild_voice_states": True,
    "guild_members": True,
}

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///statrack.db")

# Web
WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0")
WEB_PORT = int(os.getenv("WEB_PORT", "8000"))

# Dashboard
DASHBOARD_SECRET_KEY = os.getenv("DASHBOARD_SECRET_KEY", "dev-secret-change-in-prod")
