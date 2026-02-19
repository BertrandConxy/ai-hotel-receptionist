# Hotel Receptionist Voice AI

A voice-powered hotel customer support/receptionist AI agent built with [Pipecat](https://www.pipecat.ai/).

## Features

- **Real-time Voice Conversation** - Speak naturally with the AI receptionist
- **Speech-to-Text** - Powered by Deepgram
- **AI Brain** - Powered by Google Gemini for intelligent responses
- **Text-to-Speech** - Natural voice output via Cartesia
- **WebRTC** - Low-latency voice/video via Daily

## Capabilities

The receptionist can handle:
- Check-in/check-out times
- Hotel amenities information
- Room service inquiries
- Restaurant hours and reservations
- General hotel information

## Prerequisites

- Python 3.11+
- API keys (free tiers available)

## API Keys Needed

| Service | Purpose | Free Tier |
|---------|---------|-----------|
| [Daily.co](https://daily.co/) | WebRTC voice/video transport | Yes |
| [Deepgram](https://deepgram.com/) | Speech-to-text | Yes |
| [Google AI Studio](https://aistudio.google.com/) | Gemini LLM | Yes |
| [Cartesia](https://cartesia.ai/) | Text-to-speech | Yes |

## Installation

1. **Navigate to project directory:**
   ```bash
   cd hotel-receptionist
   ```

2. **Create virtual environment (optional but recommended):**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## Configuration

Edit `.env` with your API keys:

```bash
# Daily.co (get at https://daily.co/)
DAILY_API_KEY=your_daily_api_key

# Deepgram (get at https://deepgram.com/)
DEEPGRAM_API_KEY=your_deepgram_api_key

# Google Gemini (get at https://aistudio.google.com/app/apikey)
GOOGLE_API_KEY=your_google_api_key

# Cartesia (get at https://cartesia.ai/)
CARTESIA_API_KEY=your_cartesia_api_key
```

### Quick Start (Recommended)

1. **Create a room:**
   ```bash
   python3.11 create_room.py
   ```

2. **Start a local web server:**
   ```bash
   cd public
   python3.11 -m http.server 8000
   ```

3. **Run the bot:**
   ```bash
   python3.11 bot.py --direct Or /opt/homebrew/bin/python3.11 bot.py --direct Whatever that works
   ```

4. **Join the call:**
   - Open http://localhost:8000 in browser
   - Click the room URL to join
   - Unmute your mic and talk!

### Advanced: Manual Room URL

If you already have a Daily room URL, you can run directly:

```bash
# Set the room URL in .env
DAILY_ROOM_URL=https://your-room-url.daily.co/xxx

# Run the bot
python3.11 bot.py --direct
```

---


## Project Structure

```
hotel-receptionist/
├── bot.py              # Main Pipecat bot with hotel logic
├── create_room.py      # Helper to create Daily rooms
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
├── README.md           # This file
└── public/
    └── index.html      # Web client (optional)
```

## How It Works

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   User     │────▶│   Daily     │────▶│  Deepgram   │
│  (Browser) │◀────│  (WebRTC)   │◀────│   (STT)     │
└─────────────┘     └─────────────┘     └─────────────┘
                                                │
                                                ▼
                    ┌─────────────┐     ┌─────────────┐
                    │   Cartesia  │◀────│   Gemini    │
                    │   (TTS)     │     │   (LLM)     │
                    └─────────────┘     └─────────────┘
```

## Customization

To modify the receptionist's personality or responses, edit the `system_instruction` in `bot.py`:

```python
system_instruction="""You are a friendly hotel receptionist...
"""
```

## Troubleshooting

- **"Import errors"** - Make sure all dependencies are installed: `pip install -r requirements.txt`
- **"Daily room error"** - Verify your DAILY_API_KEY is correct in `.env`
- **"No audio"** - Allow microphone permissions in browser
- **"LLM not responding"** - Check GOOGLE_API_KEY and ensure Gemini quota is available

## License

MIT
