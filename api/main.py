from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, desc
import discord

from db.models import User, Guild, MessageStat, VoiceStat, async_session, init_db
from config import DISCORD_TOKEN

app = FastAPI(title="StatTrack Dashboard")
templates = Jinja2Templates(directory="dashboard/templates")

# Serve static files
app.mount("/static", StaticFiles(directory="dashboard/static"), name="static")

# Intents for bot
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True

# Bot instance for API
class BotAPI:
    def __init__(self):
        self.bot = None
    
    async def get_bot(self):
        if not self.bot:
            self.bot = discord.Client(intents=intents)
            if DISCORD_TOKEN:
                await self.bot.start(DISCORD_TOKEN)
        return self.bot

bot_api = BotAPI()

@app.on_event("startup")
async def startup():
    await init_db()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "title": "StatTrack"})

@app.get("/guild/{guild_id}")
async def guild_stats(guild_id: int):
    async with async_session() as session:
        # Total messages
        result = await session.execute(
            func.sum(MessageStat.message_count).where(
                MessageStat.guild_id == guild_id
            )
        )
        total_messages = result.scalar() or 0
        
        # Total voice time
        result = await session.execute(
            func.sum(VoiceStat.total_seconds).where(
                VoiceStat.guild_id == guild_id
            )
        )
        total_voice = result.scalar() or 0
        
        # Top users
        result = await session.execute(
            MessageStat.__table__.select().where(
                MessageStat.guild_id == guild_id
            ).order_by(desc(MessageStat.message_count)).limit(10)
        )
        stats = result.all()
        
        user_totals = {}
        for stat in stats:
            uid = stat[1]
            count = stat[4]
            user_totals[uid] = user_totals.get(uid, 0) + count
        
        sorted_users = sorted(user_totals.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "total_messages": total_messages,
            "total_voice_seconds": total_voice,
            "top_users": [{"user_id": uid, "messages": count} for uid, count in sorted_users]
        }

@app.get("/leaderboard/{guild_id}")
async def leaderboard(guild_id: int, limit: int = 10):
    async with async_session() as session:
        result = await session.execute(
            MessageStat.__table__.select().where(
                MessageStat.guild_id == guild_id
            ).order_by(desc(MessageStat.message_count)).limit(limit)
        )
        stats = result.all()
        
        user_totals = {}
        for stat in stats:
            uid = stat[1]
            count = stat[4]
            user_totals[uid] = user_totals.get(uid, 0) + count
        
        sorted_users = sorted(user_totals.items(), key=lambda x: x[1], reverse=True)[:limit]
        
        return {"leaderboard": [{"user_id": uid, "messages": count} for uid, count in sorted_users]}

@app.get("/channels/{guild_id}")
async def channel_stats(guild_id: int):
    async with async_session() as session:
        result = await session.execute(
            MessageStat.__table__.select().where(
                MessageStat.guild_id == guild_id
            )
        )
        stats = result.all()
        
        channel_totals = {}
        for stat in stats:
            cid = stat[3]
            count = stat[4]
            channel_totals[cid] = channel_totals.get(cid, 0) + count
        
        sorted_channels = sorted(channel_totals.items(), key=lambda x: x[1], reverse=True)
        
        return {"channels": [{"channel_id": cid, "messages": count} for cid, count in sorted_channels]}

@app.get("/user/{user_id}")
async def user_stats(user_id: int):
    async with async_session() as session:
        # Get user
        user = await session.get(User, user_id)
        if not user:
            return {"error": "User not found"}
        
        # Get message stats
        result = await session.execute(
            func.sum(MessageStat.message_count).where(
                MessageStat.user_id == user_id
            )
        )
        total_messages = result.scalar() or 0
        
        # Get voice stats
        result = await session.execute(
            func.sum(VoiceStat.total_seconds).where(
                VoiceStat.user_id == user_id
            )
        )
        total_voice = result.scalar() or 0
        
        return {
            "user": {
                "id": user.id,
                "username": user.username,
                "avatar_url": user.avatar_url,
                "joined_at": user.joined_at.isoformat() if user.joined_at else None
            },
            "stats": {
                "total_messages": total_messages,
                "total_voice_seconds": total_voice
            }
        }

if __name__ == "__main__":
    import uvicorn
    from config import WEB_HOST, WEB_PORT
    uvicorn.run(app, host=WEB_HOST, port=WEB_PORT)
