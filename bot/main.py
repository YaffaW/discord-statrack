import asyncio
import os
import sys
import ssl

# Disable SSL verification (workaround for some networks)
import ssl
ssl._create_default_https_context = ssl._create_unverified_context

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import discord
from discord.ext import commands

from config import DISCORD_TOKEN
from bot.events import BotEvents
from bot.commands import setup as setup_commands

# Intents
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.messages = True
intents.voice_states = True
intents.members = True

# Bot
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None, application_id=1477558296268243166)

async def main():
    # Load cogs
    await bot.add_cog(BotEvents(bot))
    await setup_commands(bot)
    
    # Run bot
    if DISCORD_TOKEN:
        await bot.start(DISCORD_TOKEN)
    else:
        print("⚠️  No DISCORD_TOKEN found in .env")
        print("Create a .env file with: DISCORD_TOKEN=your_token_here")

if __name__ == "__main__":
    asyncio.run(main())
