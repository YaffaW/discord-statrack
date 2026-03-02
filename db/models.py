from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, BigInteger, ForeignKey, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from config import DATABASE_URL

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(BigInteger, primary_key=True)
    username = Column(String(255), nullable=False)
    avatar_url = Column(Text)
    joined_at = Column(DateTime, default=datetime.utcnow)
    
    messages = relationship("MessageStat", back_populates="user")
    voice_sessions = relationship("VoiceStat", back_populates="user")
    reactions = relationship("ReactionStat", back_populates="user")

class Guild(Base):
    __tablename__ = "guilds"
    
    id = Column(BigInteger, primary_key=True)
    name = Column(String(255), nullable=False)
    icon_url = Column(Text)
    joined_at = Column(DateTime, default=datetime.utcnow)

class MessageStat(Base):
    __tablename__ = "message_stats"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    guild_id = Column(BigInteger, ForeignKey("guilds.id"))
    channel_id = Column(BigInteger)
    message_count = Column(Integer, default=0)
    last_message_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="messages")

class VoiceStat(Base):
    __tablename__ = "voice_stats"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    guild_id = Column(BigInteger, ForeignKey("guilds.id"))
    channel_id = Column(BigInteger)
    total_seconds = Column(Integer, default=0)
    session_start = Column(DateTime)
    
    user = relationship("User", back_populates="voice_sessions")

class ReactionStat(Base):
    __tablename__ = "reaction_stats"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    guild_id = Column(BigInteger, ForeignKey("guilds.id"))
    emoji = Column(String(255))
    count = Column(Integer, default=0)
    
    user = relationship("User", back_populates="reactions")

# Database setup
engine = create_async_engine(DATABASE_URL, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
