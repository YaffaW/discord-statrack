from datetime import datetime
from discord import app_commands
import discord
from discord.ext import commands

from db.models import User, Guild, MessageStat, VoiceStat, async_session, init_db

class BotEvents(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        print(f"Bot logged in as {self.bot.user}")
        await self.bot.tree.sync()
        print("✅ Commands synced!")
        await init_db()
        print("Database initialized!")
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return
        
        async with async_session() as session:
            # Upsert user
            user = await session.get(User, message.author.id)
            if not user:
                user = User(
                    id=message.author.id,
                    username=str(message.author),
                    avatar_url=str(message.author.avatar.url) if message.author.avatar else None
                )
                session.add(user)
            
            # Upsert guild
            guild = await session.get(Guild, message.guild.id)
            if not guild:
                guild = Guild(
                    id=message.guild.id,
                    name=message.guild.name,
                    icon_url=str(message.guild.icon.url) if message.guild.icon else None
                )
                session.add(guild)
            
            await session.commit()
            
            # Update message stats
            stat = await session.execute(
                MessageStat.__table__.select().where(
                    MessageStat.user_id == message.author.id,
                    MessageStat.guild_id == message.guild.id,
                    MessageStat.channel_id == message.channel.id
                )
            )
            stat = stat.first()
            
            if stat:
                await session.execute(
                    MessageStat.__table__.update().where(
                        MessageStat.id == stat[0]
                    ).values(
                        message_count=stat[4] + 1,
                        last_message_at=datetime.utcnow()
                    )
                )
            else:
                new_stat = MessageStat(
                    user_id=message.author.id,
                    guild_id=message.guild.id,
                    channel_id=message.channel.id,
                    message_count=1
                )
                session.add(new_stat)
            
            await session.commit()
    
    @commands.Cog.listener()
    async def on_voice_state_update(
        self, 
        member: discord.Member, 
        before: discord.VoiceState, 
        after: discord.VoiceState
    ):
        if member.bot:
            return
        
        async with async_session() as session:
            # User joined voice
            if before.channel is None and after.channel is not None:
                stat = VoiceStat(
                    user_id=member.id,
                    guild_id=member.guild.id,
                    channel_id=after.channel.id,
                    total_seconds=0,
                    session_start=datetime.utcnow()
                )
                session.add(stat)
                await session.commit()
            
            # User left voice
            elif before.channel is not None and after.channel is None:
                stat = await session.execute(
                    VoiceStat.__table__.select().where(
                        VoiceStat.user_id == member.id,
                        VoiceStat.guild_id == member.guild.id,
                        VoiceStat.channel_id == before.channel.id,
                        VoiceStat.session_start.isnot(None)
                    ).order_by(VoiceStat.session_start.desc())
                )
                stat = stat.first()
                
                if stat:
                    duration = (datetime.utcnow() - stat[6]).total_seconds()
                    await session.execute(
                        VoiceStat.__table__.update().where(
                            VoiceStat.id == stat[0]
                        ).values(
                            total_seconds=int(stat[5] + duration),
                            session_start=None
                        )
                    )
                    await session.commit()
    
    @commands.Cog.listener()
    async def on_reaction_add(self, reaction: discord.Reaction, user: discord.User):
        if user.bot:
            return
        
        async with async_session() as session:
            emoji_str = str(reaction.emoji)
            
            # Check if user exists
            db_user = await session.get(User, user.id)
            if not db_user:
                db_user = User(
                    id=user.id,
                    username=str(user),
                    avatar_url=str(user.avatar.url) if user.avatar else None
                )
                session.add(db_user)
                await session.commit()
            
            # Update reaction stats
            stat = await session.execute(
                ReactionStat.__table__.select().where(
                    ReactionStat.user_id == user.id,
                    ReactionStat.guild_id == reaction.message.guild.id,
                    ReactionStat.emoji == emoji_str
                )
            )
            stat = stat.first()
            
            if stat:
                await session.execute(
                    ReactionStat.__table__.update().where(
                        ReactionStat.id == stat[0]
                    ).values(count=stat[4] + 1)
                )
            else:
                new_stat = ReactionStat(
                    user_id=user.id,
                    guild_id=reaction.message.guild.id,
                    emoji=emoji_str,
                    count=1
                )
                session.add(new_stat)
            
            await session.commit()
    
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        if member.bot:
            return
        
        async with async_session() as session:
            user = User(
                id=member.id,
                username=str(member),
                avatar_url=str(member.avatar.url) if member.avatar else None,
                joined_at=datetime.utcnow()
            )
            session.add(user)
            await session.commit()
    
    @commands.Cog.listener()
    async def on_guild_join(self, guild: discord.Guild):
        async with async_session() as session:
            db_guild = Guild(
                id=guild.id,
                name=guild.name,
                icon_url=str(guild.icon.url) if guild.icon else None
            )
            session.add(db_guild)
            await session.commit()
