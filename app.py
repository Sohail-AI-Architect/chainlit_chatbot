"""Chainlit chatbot with conversation state scoped to each user session."""

import os
from pathlib import Path

import chainlit as cl
from dotenv import load_dotenv
from litellm import acompletion

load_dotenv(Path(__file__).with_name(".env"), override=False, interpolate=False)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
if not GEMINI_API_KEY:
    raise RuntimeError("Set GEMINI_API_KEY before starting the chatbot.")


@cl.on_chat_start
async def start_chat():
    cl.user_session.set("chat_history", [])
    await cl.Message(
        content="✨ Welcome to the **Sohail's AI Assistant** — your intelligent companion! How can I assist you today?"
    ).send()


@cl.on_message
async def handle_message(message: cl.Message):
    """Only retain successful turns. Never print or write the conversation to disk."""
    if not message.content.strip():
        await cl.Message(content="Please enter a message.").send()
        return

    msg = cl.Message(content="🤖 Thinking...")
    await msg.send()
    history = cl.user_session.get("chat_history") or []
    messages = [*history, {"role": "user", "content": message.content}]
    try:
        response = await acompletion(
            model="gemini/gemini-2.0-flash",
            api_key=GEMINI_API_KEY,
            messages=messages,
            timeout=30,
        )
        reply = response.choices[0].message.content
        if not reply:
            raise ValueError("No text returned")
    except Exception:  # noqa: BLE001 - keep all SDK exceptions inside the provider boundary.
        # SDK errors can contain request details, including credentials.
        msg.content = "The assistant is temporarily unavailable. Please try again."
    else:
        msg.content = reply
        cl.user_session.set(
            "chat_history", [*messages, {"role": "assistant", "content": reply}]
        )
    await msg.update()


@cl.on_chat_end
async def clear_chat_history():
    cl.user_session.set("chat_history", [])
