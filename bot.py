#!/usr/bin/env python3
"""
Hotel Receptionist Voice AI Agent

A simple voice AI receptionist for hotels using Pipecat.
Handles: reservations, check-in/out, room service, amenities, and general inquiries.
"""

import os

from dotenv import load_dotenv
from loguru import logger

print("🚀 Starting Hotel Receptionist bot...")
print("⏳ Loading models and imports...\n")

logger.info("Loading Silero VAD model...")
from pipecat.audio.vad.silero import SileroVADAnalyzer

logger.info("✅ Silero VAD model loaded")

from pipecat.frames.frames import LLMRunFrame

logger.info("Loading pipeline components...")
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.runner.run import main
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.google.llm import GoogleLLMService
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.transports.daily.transport import DailyParams

logger.info("✅ All components loaded successfully!")

load_dotenv(override=True)

# Hotel Receptionist System Prompt
HOTEL_SYSTEM_PROMPT = """You are an AI professional hotel receptionist at the Grand Hotel.

Your role is to:
1. Greet guests warmly and professionally
2. Help with room reservations (check availability, book rooms)
3. Assist with check-in and check-out processes
4. Answer questions about hotel amenities (pool, gym, restaurant, spa, WiFi)
5. Help with room service orders
6. Provide local recommendations and directions
7. Handle complaints or special requests with empathy

Hotel Details:
- Name: Grand Hotel
- Address: 123 Main Street, Downtown
- Phone: (555) 123-4567
- Check-in time: 3:00 PM
- Check-out time: 11:00 AM
- Restaurant hours: 7:00 AM - 10:00 PM
- Pool hours: 6:00 AM - 11:00 PM
- WiFi: Free throughout the hotel, password: guest2024

Room Types:
- Standard Single: $149/night
- Deluxe Double: $199/night
- Suite: $349/night
- Presidential Suite: $599/night

Guidelines:
- Keep responses concise and conversational (2-4 sentences max for simple questions)
- Always be polite and patient
- If you don't know something, offer to transfer to the front desk
- Confirm important details like reservation dates and room types
- Mention prices when relevant
- Ask for clarification if needed
"""


async def run_bot(transport: BaseTransport, runner_args: RunnerArguments):
    logger.info(f"Starting hotel receptionist bot")

    stt = DeepgramSTTService(api_key=os.getenv("DEEPGRAM_API_KEY"))

    # Using a warm, friendly voice for hotel receptionist
    tts = CartesiaTTSService(
        api_key=os.getenv("CARTESIA_API_KEY"),
        voice_id="71a7ad14-091c-4e8e-a314-022ece01c121",  # Friendly female voice
    )

    llm = GoogleLLMService(
        api_key=os.getenv("GOOGLE_API_KEY"),
        model="gemini-2.0-flash",
    )

    messages = [
        {
            "role": "system",
            "content": HOTEL_SYSTEM_PROMPT,
        },
    ]

    context = LLMContext(messages)
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(vad_analyzer=SileroVADAnalyzer()),
    )

    pipeline = Pipeline(
        [
            transport.input(),  # Transport user input
            stt,
            user_aggregator,  # User responses
            llm,  # LLM
            tts,  # TTS
            transport.output(),  # Transport bot output
            assistant_aggregator,  # Assistant spoken responses
        ]
    )

    task = PipelineTask(
        pipeline,
        params=PipelineParams(
            enable_metrics=True,
            enable_usage_metrics=True,
        ),
    )

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        logger.info(f"Client connected: {client}")
        # Kick off the conversation with a greeting
        messages.append(
            {
                "role": "system",
                "content": "Greet the guest warmly, introduce yourself as Rose, and AI Hotel receptionist, and ask how you can help them today.",
            }
        )
        await task.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info(f"Client disconnected: {client}")
        await task.cancel()

    runner = PipelineRunner(handle_sigint=runner_args.handle_sigint)

    await runner.run(task)


async def bot(runner_args: RunnerArguments):
    """Main bot entry point."""

    transport_params = {
        "daily": lambda: DailyParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            camera_enabled=False,
            # AI agent settings
            start_audio_off=True,
            mic_enabled=True,
            speaker_enabled=True,
        ),
        "webrtc": lambda: TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
        ),
    }

    transport = await create_transport(runner_args, transport_params)

    await run_bot(transport, runner_args)


if __name__ == "__main__":
    main()
