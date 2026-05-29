"""Discord bot entry point."""
from __future__ import annotations

import discord
from discord.ext import commands

from config import logger, settings
from workflows.graph import AssistantWorkflow

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    logger.info("Discord bot online as {}", bot.user)


@bot.command(name="ask")
async def ask(ctx: commands.Context, *, message: str):
    user_key = f"discord:{ctx.author.id}"
    wf = await AssistantWorkflow.instance()
    try:
        reply = await wf.run(user_key=user_key, user_input=message)
    except Exception as exc:
        reply = f"Error: {type(exc).__name__}"
    await ctx.reply(reply[:2000])


def run_bot():
    if not settings.DISCORD_TOKEN:
        logger.warning("DISCORD_TOKEN not set; skipping Discord bot.")
        return
    bot.run(settings.DISCORD_TOKEN, log_handler=None)
