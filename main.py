import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
from web_server import keep_alive

# Load environment variables
load_dotenv()

# Create bot with intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
intents.guild_messages = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Get IDs from environment
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", 0))

# Sync commands with Discord
@bot.event
async def on_ready():
    print(f"✓ Bot logged in as {bot.user}")
    try:
        # Load cogs
        await bot.load_extension("cogs.teams")
        await bot.load_extension("cogs.scrims")
        await bot.load_extension("cogs.results")  # NEW: Results tracking cog
        print("✓ Cogs loaded successfully")
    except Exception as e:
        print(f"✗ Error loading cogs: {e}")
    
    try:
        # Sync commands
        synced = await bot.tree.sync()
        print(f"✓ Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"✗ Error syncing commands: {e}")

# Run the bot
if __name__ == "__main__":
    # Start web server for keep-alive (Replit)
    keep_alive()
    
    if not DISCORD_TOKEN:
        print("✗ ERROR: DISCORD_TOKEN not found in .env file")
        exit(1)
    
    bot.run(DISCORD_TOKEN)
