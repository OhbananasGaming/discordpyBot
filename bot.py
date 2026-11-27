import os
import asyncio
from pathlib import Path
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

# Explicitly load the .env file in the same folder as bot.py
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

TOKEN = os.getenv("DISCORD_TOKEN")

# User-only bots don't need privileged server intents
intents = discord.Intents.default()

class UserUtilityBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Syncs your user-installed slash commands globally
        await self.tree.sync()
        print("User commands synced!")

bot = UserUtilityBot()

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (User-Install Mode)")

# Example 1: Private Note / Reminder (/note)
# ephemeral=True makes the bot's reply visible ONLY to you, even if used in a public chat!
@bot.tree.command(name="note", description="Save a quick private note visible only to you")
@app_commands.allowed_installs(guilds=False, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.describe(text="The note you want to save")
async def note(interaction: discord.Interaction, text: str):
    await interaction.response.send_message(f"📝 **Saved Note:** {text}", ephemeral=True)

# Example 2: Quick Utility Command (/calc)
@bot.tree.command(name="calc", description="Quickly calculate a math expression")
@app_commands.allowed_installs(guilds=False, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.describe(expression="Math expression (e.g., 25 * 4)")
async def calc(interaction: discord.Interaction, expression: str):
    try:
        # Basic safe evaluation for math
        allowed_chars = set("0123456789+-*/(). ")
        if not set(expression).issubset(allowed_chars):
            raise ValueError("Invalid characters")
        result = eval(expression)
        await interaction.response.send_message(f"`{expression}` = **{result}**", ephemeral=True)
    except Exception:
        await interaction.response.send_message("❌ Invalid math expression.", ephemeral=True)

@bot.tree.command(name="timer", description="Set a timer.")
@app_commands.allowed_installs(guilds=False, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.describe(length="Set a timer length (e.g., 10 s, 5 m).")
@app_commands.describe(name="Set a name for the timer.")
async def timer(interaction: discord.Interaction, length: str, name: str):
    try:
        timeparsed = length.strip().split()
        if len(timeparsed) < 2:
            raise ValueError("Please include a space between the number and unit (e.g., 10 s)")

        number_set = set("0123456789")
        letter_set = set("smhd")

        if not set(timeparsed[0]).issubset(number_set):
            raise ValueError("Number must come first")
        elif not set(timeparsed[1].lower()).issubset(letter_set):
            raise ValueError("Letters must come second")

        amount = int(timeparsed[0])
        unit = timeparsed[1].lower()

        if unit == "s":
            countdowntime = amount
        elif unit == "m":
            countdowntime = amount * 60
        elif unit == "h":
            countdowntime = amount * 3600
        elif unit == "d":
            countdowntime = amount * 86400
        else:
            raise ValueError("Invalid time unit")

        # Send initial response
        await interaction.response.send_message(content=f"{name} set for {length}", ephemeral=False)
        await asyncio.sleep(1)

        # Run countdown loop safely
        for irange in range(countdowntime):
            remaining = countdowntime - irange
            await asyncio.sleep(1)

        # Finished
        await interaction.edit_original_response(content=f"{name}: Timer completed.")
        await interaction.followup.send(content=f"{interaction.user.mention}, your timer for **{name}** is finished!")

    except Exception as e:
        print(f"Error in timer command: {e}")
        # Use followup if response was already sent
        if interaction.response.is_done():
            await interaction.followup.send("An error occurred while running the timer.", ephemeral=True)
        else:
            await interaction.response.send_message("An error occurred while running the timer.", ephemeral=True)


bot.run(TOKEN)
