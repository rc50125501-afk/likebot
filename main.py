import discord
from discord import app_commands
from discord.ext import commands
import requests
import os
import datetime

TOKEN = os.getenv("TOKEN")

API_URL = "http://like.thug4ff.com/like"
API_KEY = "thug4ff"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

user_last_used = {}

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"✅ Logged in as {bot.user}")

@bot.tree.command(name="like", description="Send Free Fire likes (1 time per day)")
@app_commands.describe(uid="Your Free Fire UID", region="Select your region")
@app_commands.choices(region=[
    app_commands.Choice(name="India (IND)", value="IND"),
    app_commands.Choice(name="Middle East (ME)", value="ME"),
    app_commands.Choice(name="Singapore (SG)", value="SG"),
    app_commands.Choice(name="Brazil (BR)", value="BR")
])
async def like(interaction: discord.Interaction, uid: str, region: app_commands.Choice[str]):
    user_id = interaction.user.id
    today = datetime.date.today()

    if user_id in user_last_used and user_last_used[user_id] == today:
        embed = discord.Embed(
            title="🚫 Daily Limit Reached",
            description="You can use this command only once per day.\nCome back tomorrow!",
            color=0xff0000
        )
        embed.set_footer(text="👨‍💻 Developed by Kazu")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    await interaction.response.send_message("🚀 Processing your request...", ephemeral=True)

    params = {
        "uid": uid,
        "region": region.value,
        "key": API_KEY
    }

    try:
        r = requests.get(API_URL, params=params, timeout=10)
        data = r.json()

        if data.get("status") == "error":
            embed = discord.Embed(
                title="❌ Error",
                description=data.get("message"),
                color=0xff0000
            )
            embed.set_footer(text="👨‍💻 Developed by Kazu")
            await interaction.followup.send(embed=embed)
        else:
            before = data["likes"]["before"]
            after = data["likes"]["after"]

            embed = discord.Embed(
                title="💎 Free Fire Like Bot",
                description="Likes successfully sent!",
                color=0x00ff99
            )
            embed.add_field(name="👤 UID", value=uid, inline=False)
            embed.add_field(name="🌍 Region", value=region.name, inline=True)
            embed.add_field(name="👍 Before", value=before, inline=True)
            embed.add_field(name="🔥 After", value=after, inline=True)
            embed.set_footer(text="👨‍💻 Developed by Kazu")

            await interaction.followup.send(embed=embed)
            user_last_used[user_id] = today

    except Exception:
        embed = discord.Embed(
            title="⚠️ API Error",
            description="Failed to connect API.",
            color=0xff0000
        )
        embed.set_footer(text="👨‍💻 Developed by Kazu")
        await interaction.followup.send(embed=embed)

bot.run(TOKEN)