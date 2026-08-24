# main.py - MimarBot Core Engine
import sys
import os
import asyncio
import logging
from datetime import datetime

import discord
from discord.ext import commands
import colorama
from colorama import Fore, Style

# Config and Utils imports
import config
from utils import ai_client      # AI Router (multi-model support)
from utils import web_search     # DuckDuckGo search engine
from utils import file_handler   # PDF/DOCX/TXT reader & writer

# Initialize colorama for colored terminal output
colorama.init(autoreset=True)

# Logging configuration: write to both terminal and file
log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
logging.basicConfig(
    level=logging.INFO,
    format=log_format,
    handlers=[
        logging.FileHandler("logs/bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("MimarBot")

# Bot intents - required permissions for the bot to function
intents = discord.Intents.default()
intents.message_content = True  # Required for reading messages (moderation)
intents.members = True          # Required for member list access (server architect)
intents.voice_states = True     # Required for voice channel state (music)

# Bot instance
bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None,  # We'll build a custom help menu later
    case_insensitive=True
)

# ---------- BOT EVENTS ----------
@bot.event
async def on_ready():
    """Triggered when the bot successfully connects to Discord."""
    logger.info(f"{Fore.GREEN}[ONLINE] {bot.user.name} is ready for battle!{Style.RESET_ALL}")
    logger.info(f"{Fore.CYAN}ID: {bot.user.id}{Style.RESET_ALL}")
    logger.info(f"{Fore.CYAN}Server Count: {len(bot.guilds)}{Style.RESET_ALL}")

    # Set bot presence
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name=f"{len(bot.guilds)} servers"
        )
    )

@bot.event
async def on_connect():
    """Triggered when the bot establishes a websocket connection."""
    logger.info(f"{Fore.YELLOW}[CONNECTING] Establishing websocket connection to Discord API...{Style.RESET_ALL}")

@bot.event
async def on_disconnect():
    """Triggered when the bot loses connection."""
    logger.warning(f"{Fore.RED}[DISCONNECTED] Connection lost, attempting to reconnect...{Style.RESET_ALL}")

# ---------- BASIC COMMAND (Ping) ----------
@bot.command(name="ping")
async def ping(ctx):
    """Returns the bot's current latency in milliseconds."""
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Latency: **{latency} ms**",
        color=discord.Color.green() if latency < 200 else discord.Color.orange()
    )
    await ctx.send(embed=embed)

# ---------- TEMPORARY AI TEST ----------
@bot.command(name="aitest")
async def aitest(ctx):
    """Force-tests the AI connection and reports back."""
    from utils.ai_client import chat, nvidia_client, groq_client, gemini_client, openai_client
    
    # Report active services
    services = []
    if nvidia_client:
        services.append("NVIDIA (DeepSeek V4 Pro + SD XL)")
    if groq_client:
        services.append("Groq (Llama 3.1 8B - Free)")
    if gemini_client:
        services.append("Gemini (1.5 Flash - Free)")
    if openai_client:
        services.append("OpenAI (GPT-3.5 Turbo)")
    
    if not services:
        await ctx.send("❌ No AI service active! Check .env file.")
        return
    
    await ctx.send(f"✅ **Active AI Services:**\n" + "\n".join(f"• {s}" for s in services))
    await ctx.send("⏳ Testing chat (Groq → NVIDIA → Gemini → OpenAI)...")
    
    try:
        response = await chat("Reply with exactly: 'AI Router is working perfectly!'")
        await ctx.send(f"**Chat Test Result:**\n{response}")
    except Exception as e:
        await ctx.send(f"❌ AI test failed: {str(e)}")

# ---------- COG LOADER ----------
async def load_cogs():
    """Loads all cog modules from the cogs/ directory sequentially."""
    cog_list = [
        "cogs.help",
        "cogs.core_ai",
        "cogs.image_gen",
        "cogs.server_architect",
        "cogs.music",
        "cogs.moderation",
        "cogs.osint_lookup"
    ]
    for cog in cog_list:
        try:
            await bot.load_extension(cog)
            logger.info(f"{Fore.GREEN}[COG] {cog} loaded successfully.{Style.RESET_ALL}")
        except commands.ExtensionNotFound:
            logger.warning(f"{Fore.YELLOW}[COG] {cog} not found (not created yet).{Style.RESET_ALL}")
        except Exception as e:
            logger.error(f"{Fore.RED}[COG ERROR] Failed to load {cog}: {e}{Style.RESET_ALL}")

# ---------- MAIN RUNNER ----------
async def main():
    """Initializes and starts the entire bot system."""
    # Token validation
    if not config.DISCORD_TOKEN:
        logger.critical(f"{Fore.RED}[ERROR] DISCORD_TOKEN not found in .env file!{Style.RESET_ALL}")
        logger.critical("Please fill in your .env file and try again.")
        sys.exit(1)

    # Ensure required directories exist
    os.makedirs("data/temp", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    # Load all cogs
    await load_cogs()

    # Start the bot
    try:
        await bot.start(config.DISCORD_TOKEN)
    except discord.LoginFailure:
        logger.critical(f"{Fore.RED}[ERROR] Invalid token! Make sure you copied the correct token from Discord Developer Portal.{Style.RESET_ALL}")
    except Exception as e:
        logger.critical(f"{Fore.RED}[UNEXPECTED ERROR] {e}{Style.RESET_ALL}")

# Program entry point
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info(f"{Fore.YELLOW}[SHUTDOWN] Bot stopped via CTRL+C. Goodbye!{Style.RESET_ALL}")
        sys.exit(0)