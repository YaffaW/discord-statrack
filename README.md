# StatTrack 📊

Discord analytics bot with web dashboard. Track user activity, message counts, voice time, and more.

## Features

- **Message Tracking** - Count messages per user/channel
- **Voice Tracking** - Track time spent in voice channels
- **Reaction Stats** - Monitor emoji usage
- **Leaderboards** - Rank users by activity
- **Web Dashboard** - Beautiful analytics UI
- **Slash Commands** - /stats, /leaderboard, /serverstats, /channelstats

## Quick Start

1. **Clone & Setup**
   ```bash
   cd discord-statrack
   cp .env.example .env
   ```

2. **Add Discord Token**
   - Go to https://discord.com/developers/applications
   - Create a new application
   - Bot → Reset Token
   - Add to .env: `DISCORD_TOKEN=your_token_here`

3. **Install & Run**
   ```bash
   pip install -r requirements.txt
   python bot/main.py
   ```

4. **Open Dashboard**
   ```
   http://localhost:8000
   ```

## Commands

| Command | Description |
|---------|-------------|
| `/stats` | Your personal stats |
| `/leaderboard` | Top active users |
| `/serverstats` | Server overview |
| `/channelstats` | Channel activity |

## Project Structure

```
discord-statrack/
├── bot/           # Discord bot
├── api/           # FastAPI web server
├── db/            # Database models
├── dashboard/     # Web UI
├── config.py      # Configuration
└── requirements.txt
```

## Tech Stack

- Python + FastAPI
- discord.py
- SQLAlchemy (async)
- SQLite/PostgreSQL
- Chart.js

## License

MIT
