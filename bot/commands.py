from discord import app_commands
import discord
from discord.ext import commands

from db.models import User, MessageStat, VoiceStat, async_session
from sqlalchemy import func, desc

class BotCommands(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @app_commands.command(name="stats", description="Show your message stats")
    async def stats(self, interaction: discord.Interaction):
        await interaction.response.defer()
        
        async with async_session() as session:
            # Get total message count
            result = await session.execute(
                func.sum(MessageStat.message_count).where(
                    MessageStat.user_id == interaction.user.id,
                    MessageStat.guild_id == interaction.guild.id
                )
            )
            total_messages = result.scalar() or 0
            
            # Get channel breakdown
            result = await session.execute(
                MessageStat.__table__.select().where(
                    MessageStat.user_id == interaction.user.id,
                    MessageStat.guild_id == interaction.guild.id
                ).order_by(desc(MessageStat.message_count)).limit(5)
            )
            channels = result.all()
            
            embed = discord.Embed(
                title=f"📊 {interaction.user.display_name}'s Stats",
                color=discord.Color.blue()
            )
            embed.add_field(name="Total Messages", value=f"**{total_messages}**", inline=True)
            
            if channels:
                channel_text = ""
                for ch in channels:
                    channel = interaction.guild.get_channel(ch[3])
                    if channel:
                        channel_text += f"#{channel.name}: {ch[4]}\n"
                embed.add_field(name="Top Channels", value=channel_text or "N/A", inline=True)
            
            await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="leaderboard", description="Show top active users")
    @app_commands.describe(limit="Number of users to show (default: 10)")
    async def leaderboard(self, interaction: discord.Interaction, limit: int = 10):
        await interaction.response.defer()
        
        limit = min(limit, 25)  # Max 25
        
        async with async_session() as session:
            result = await session.execute(
                MessageStat.__table__.select().where(
                    MessageStat.guild_id == interaction.guild.id
                ).order_by(desc(MessageStat.message_count)).limit(limit)
            )
            stats = result.all()
            
            # Group by user
            user_totals = {}
            for stat in stats:
                uid = stat[1]
                count = stat[4]
                user_totals[uid] = user_totals.get(uid, 0) + count
            
            # Sort and get top users
            sorted_users = sorted(user_totals.items(), key=lambda x: x[1], reverse=True)[:limit]
            
            embed = discord.Embed(
                title="🏆 Leaderboard",
                description="Top active users in this server",
                color=discord.Color.gold()
            )
            
            for i, (uid, count) in enumerate(sorted_users, 1):
                user = interaction.guild.get_member(uid)
                name = user.display_name if user else f"User {uid}"
                embed.add_field(
                    name=f"{i}. {name}",
                    value=f"💬 {count} messages",
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="serverstats", description="Show server activity stats")
    async def serverstats(self, interaction: discord.Interaction):
        await interaction.response.defer()
        
        async with async_session() as session:
            # Total messages
            result = await session.execute(
                func.sum(MessageStat.message_count).where(
                    MessageStat.guild_id == interaction.guild.id
                )
            )
            total_messages = result.scalar() or 0
            
            # Total voice time
            result = await session.execute(
                func.sum(VoiceStat.total_seconds).where(
                    VoiceStat.guild_id == interaction.guild.id
                )
            )
            total_voice_seconds = result.scalar() or 0
            voice_hours = total_voice_seconds / 3600
            
            # Member count
            member_count = interaction.guild.member_count
            
            embed = discord.Embed(
                title=f"📈 {interaction.guild.name} Stats",
                color=discord.Color.green()
            )
            embed.add_field(name="Members", value=f"**{member_count}**", inline=True)
            embed.add_field(name="Total Messages", value=f"**{total_messages:,}**", inline=True)
            embed.add_field(name="Voice Time", value=f"**{voice_hours:.1f} hours**", inline=True)
            
            await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="channelstats", description="Show channel activity")
    async def channelstats(self, interaction: discord.Interaction):
        await interaction.response.defer()
        
        async with async_session() as session:
            result = await session.execute(
                MessageStat.__table__.select().where(
                    MessageStat.guild_id == interaction.guild.id
                )
            )
            stats = result.all()
            
            # Group by channel
            channel_totals = {}
            for stat in stats:
                cid = stat[3]
                count = stat[4]
                channel_totals[cid] = channel_totals.get(cid, 0) + count
            
            sorted_channels = sorted(channel_totals.items(), key=lambda x: x[1], reverse=True)[:10]
            
            embed = discord.Embed(
                title="📢 Channel Activity",
                description="Most active channels",
                color=discord.Color.purple()
            )
            
            for cid, count in sorted_channels:
                channel = interaction.guild.get_channel(cid)
                if channel:
                    embed.add_field(
                        name=f"#{channel.name}",
                        value=f"💬 {count:,} messages",
                        inline=True
                    )
            
            await interaction.followup.send(embed=embed)

async def setup(bot: commands.Bot):
    await bot.add_cog(BotCommands(bot))
