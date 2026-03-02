#!/bin/bash

# StatTrack Launcher

echo "🚀 Starting StatTrack..."

# Check for .env
if [ ! -f .env ]; then
    echo "⚠️  No .env found, copying from .env.example"
    cp .env.example .env
    echo "📝 Please edit .env and add your DISCORD_TOKEN"
    exit 1
fi

# Install dependencies if needed
if [ ! -d "venv" ] && [ ! -node_modules ]; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

# Start both bot and web server
echo "🤖 Starting Discord bot..."
python bot/main.py &

echo "🌐 Starting web dashboard..."
python api/main.py &

echo "✅ StatTrack is running!"
echo "   Bot: Running in background"
echo "   Dashboard: http://localhost:8000"
