# StatTrack - Discord Analytics Bot

## Project Overview
- **Name**: StatTrack
- **Type**: Discord Bot + Web Dashboard
- **Core Functionality**: Track user activity (messages, voice, reactions) and display analytics
- **Target Users**: Discord server owners who want engagement insights

## Monetization
- **Free**: 7-day history, basic leaderboards
- **Pro** ($5/mo): Unlimited history, custom reports, exports
- **Enterprise**: Multi-server, API access, white-label

## Tech Stack
- **Backend**: Python + FastAPI
- **Discord**: discord.py (async)
- **Database**: SQLite (MVP) / PostgreSQL (production)
- **Dashboard**: HTML + Chart.js
- **Hosting**: Ready for Railway/Render

## Database Schema

### users
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Discord user ID |
| username | TEXT | Display name |
| avatar_url | TEXT | User avatar |
| joined_at | DATETIME | First seen |

### message_stats
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | |
| user_id | INTEGER FK | |
| guild_id | INTEGER FK | |
| channel_id | INTEGER | |
| message_count | INTEGER | |
| last_message_at | DATETIME | |

### voice_stats
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | |
| user_id | INTEGER FK | |
| guild_id | INTEGER FK | |
| channel_id | INTEGER | |
| total_seconds | INTEGER | Voice time in seconds |
| session_start | DATETIME | |

### reaction_stats
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | |
| user_id | INTEGER FK | |
| guild_id | INTEGER FK | |
| emoji | TEXT | |
| count | INTEGER | |

## Core Features (MVP)

### Bot Commands
- `/stats` - Show user's personal stats
- `/leaderboard` - Top active users
- `/serverstats` - Overall server activity
- `/channelstats` - Per-channel activity

### Events Tracked
- `on_message` - Message count + channel
- `on_voice_state_update` - Voice time
- `on_reaction_add` - Reaction counts
- `on_member_join/leave` - Join tracking

### Dashboard (Web)
- `/` - Home with server overview
- `/leaderboard` - User rankings
- `/channels` - Channel activity
- `/users/<user_id>` - Individual user stats

## API Endpoints
- `GET /api/guild/<guild_id>` - Server stats
- `GET /api/guild/<guild_id>/leaderboard` - Top users
- `GET /api/guild/<guild_id>/channels` - Channel stats
- `GET /api/user/<user_id>` - User details

## File Structure
```
discord-statrack/
├── bot/
│   ├── __init__.py
│   ├── main.py          # Bot entry point
│   ├── events.py       # Event handlers
│   └── commands.py     # Slash commands
├── api/
│   ├── __init__.py
│   └── main.py         # FastAPI app
├── db/
│   ├── __init__.py
│   └── models.py       # SQLAlchemy models
├── dashboard/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   └── templates/
│       └── index.html
├── config.py           # Configuration
├── requirements.txt
└── README.md
```

## Progress Tracking
- [ ] Day 1: Project setup, bot skeleton, basic events
- [ ] Day 2: Database integration, command handlers
- [ ] Day 3: Web dashboard, API endpoints
- [ ] Day 4: Testing, deployment prep
