"""
Script to create a Daily.co room for testing the hotel receptionist bot.
Run this first, then copy the room URL to the bot.
"""

import os
import asyncio
import time
import re
from dotenv import load_dotenv

load_dotenv()

DAILY_API_KEY = os.getenv("DAILY_API_KEY")
if not DAILY_API_KEY:
    print("Error: DAILY_API_KEY not found in .env")
    print("Get one at https://daily.co/")
    exit(1)

import aiohttp


async def create_room(update_html: bool = True):
    url = "https://api.daily.co/v1/rooms"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DAILY_API_KEY}",
    }

    # Create a temporary room that expires in 1 hour
    data = {
        "properties": {
            "exp": int(time.time()) + 3600,  # 1 hour from now
            "enable_chat": False,
            "enable_screenshare": False,
            "start_video_off": True,
            "start_audio_off": False,
        }
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=data, headers=headers) as resp:
            if resp.status == 200:
                room = await resp.json()
                room_url = room["url"]

                print(f"\n✅ Room created!")
                print(f"Room URL: {room_url}")
                print(f"\nCopy this URL and paste it into the bot terminal.\n")

                # Update index.html with the new room URL
                if update_html:
                    update_index_html(room_url)

                # Update .env file
                update_env_file(room_url)

                return room_url
            else:
                print(f"Error creating room: {resp.status}")
                print(await resp.text())
                return None


def update_index_html(room_url: str):
    """Update the index.html with the new room URL."""
    html_path = os.path.join(os.path.dirname(__file__), "public", "index.html")

    try:
        with open(html_path, "r") as f:
            content = f.read()

        # Replace the ROOM_URL in the JavaScript
        old_url_match = re.search(r"const ROOM_URL = '([^']+)';", content)
        if old_url_match:
            content = content.replace(old_url_match.group(1), room_url)
            with open(html_path, "w") as f:
                f.write(content)
            print(f"✅ Updated index.html with new room URL")
    except Exception as e:
        print(f"Warning: Could not update index.html: {e}")


def update_env_file(room_url: str):
    """Update the .env file with the new room URL."""
    env_path = os.path.join(os.path.dirname(__file__), ".env")

    try:
        with open(env_path, "r") as f:
            content = f.read()

        # Replace DAILY_ROOM_URL
        if "DAILY_ROOM_URL=" in content:
            content = re.sub(
                r"DAILY_ROOM_URL=.*", f"DAILY_ROOM_URL={room_url}", content
            )
        else:
            content += f"\nDAILY_ROOM_URL={room_url}\n"

        with open(env_path, "w") as f:
            f.write(content)
        print(f"✅ Updated .env with new room URL")
    except Exception as e:
        print(f"Warning: Could not update .env: {e}")


if __name__ == "__main__":
    asyncio.run(create_room())
