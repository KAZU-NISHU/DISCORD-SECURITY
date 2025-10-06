import discord
from discord.ext import commands
import asyncio
import re
import json
import os

# ---------------- SETTINGS ----------------
TOKEN = "MTQyMzQ2MDI5MDQ0MzYxMjIxMA.GPXi30.OVhucVWB6XiNGWeHRS8rlkKN8GVVeSUNAchQ5M"   # 👉 ekhane nijer bot token boshao
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)  # Prefix ? , custom help use

# ---------------- DATA STORE ----------------
bad_words = ["badword1", "badword2"]
warn_count = {}
muted_users = {}
raid_protection = True
spam_limit = 3
log_channel_name = "security-logs"

# ---------------- EVENTS ----------------
@bot.event
async def on_ready():
    print(f"✅ Bot logged in as {bot.user}")
    for guild in bot.guilds:
        log_channel = discord.utils.get(guild.text_channels, name=log_channel_name)
        if not log_channel:
            await guild.create_text_channel(log_channel_name)

# Filter messages
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # Bad word filter
    for word in bad_words:
        if word in message.content.lower():
            await message.delete()
            await message.channel.send(f"⚠️ {message.author.mention}, warning! Bad word detected.", delete_after=5)
            await log_action(message.guild, f"❌ {message.author} used bad word: {word}")
            await warn_user(message.author, message.guild)
            return

    # Spam protection
    user = str(message.author.id)
    if user not in warn_count:
        warn_count[user] = 1
    else:
        warn_count[user] += 1

    if warn_count[user] >= spam_limit:
        await mute_user(message.author, message.guild)
        warn_count[user] = 0

    # Link block (ignore if it's a bot command like ?play)
    if re.search(r"http[s]?://", message.content) and not message.content.startswith(f"{bot.command_prefix}play"):
        await message.delete()
        await message.channel.send(f"🚫 {message.author.mention}, links are not allowed!", delete_after=5)
        await log_action(message.guild, f"🔗 Link blocked from {message.author}")

    await bot.process_commands(message)

# Raid protection
@bot.event
async def on_member_join(member):
    if raid_protection:
        await member.kick(reason="Raid protection enabled")
        await log_action(member.guild, f"⚔️ Raid protection: Kicked {member}")

# ---------------- HELPER FUNCTIONS ----------------
async def log_action(guild, text):
    log_channel = discord.utils.get(guild.text_channels, name=log_channel_name)
    if log_channel:
        await log_channel.send(text)

async def mute_user(member, guild):
    role = discord.utils.get(guild.roles, name="Muted")
    if not role:
        role = await guild.create_role(name="Muted")
        for channel in guild.channels:
            await channel.set_permissions(role, send_messages=False, speak=False)
    await member.add_roles(role)
    muted_users[member.id] = True
    await log_action(guild, f"🔇 Muted {member}")

async def warn_user(member, guild):
    await log_action(guild, f"⚠️ Warning issued to {member}")

# ---------------- COMMANDS ----------------
@bot.command()
async def add_badword(ctx, word):
    bad_words.append(word.lower())
    await ctx.send(f"✅ Added bad word: {word}")

@bot.command()
async def remove_badword(ctx, word):
    if word.lower() in bad_words:
        bad_words.remove(word.lower())
        await ctx.send(f"❌ Removed bad word: {word}")

@bot.command()
async def unmute(ctx, member: discord.Member):
    role = discord.utils.get(ctx.guild.roles, name="Muted")
    if role in member.roles:
        await member.remove_roles(role)
        await ctx.send(f"🔊 Unmuted {member}")

# Music
@bot.command()
async def join(ctx):
    if ctx.author.voice:
        channel = ctx.author.voice.channel
        await channel.connect()
        await ctx.send("✅ Joined voice channel")
    else:
        await ctx.send("❌ You are not in a voice channel")

@bot.command()
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("👋 Left voice channel")

@bot.command()
async def play(ctx, url):
    if not ctx.voice_client:
        await ctx.author.voice.channel.connect()
    vc = ctx.voice_client
    FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}
    YDL_OPTIONS = {'format': 'bestaudio'}
    import youtube_dl
    with youtube_dl.YoutubeDL(YDL_OPTIONS) as ydl:
        info = ydl.extract_info(url, download=False)
        url2 = info['url']
        vc.play(discord.FFmpegPCMAudio(url2, **FFMPEG_OPTIONS))
    await ctx.send(f"🎶 Playing: {url}")

@bot.command()
async def skip(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.stop()
        await ctx.send("⏭️ Skipped song")

# Custom Help (new)
@bot.command(name="help")
async def custom_help(ctx):
    help_text = f"""
**🤖 Discord Security Bot Commands & Features**

**🔐 Security**
- `{bot.command_prefix}add_badword <word>` → Add bad word to filter
- `{bot.command_prefix}remove_badword <word>` → Remove bad word from filter
- Auto warn + delete if user uses bad words
- Auto mute if user spams 3 times
- Links not allowed → auto delete + log
- Raid protection (mass join = kick)

**🎵 Music**
- `{bot.command_prefix}join` → Join voice channel
- `{bot.command_prefix}play <YouTube URL>` → Play music
- `{bot.command_prefix}skip` → Skip current song
- `{bot.command_prefix}leave` → Leave voice channel

**👮 Admin**
- `{bot.command_prefix}unmute @user` → Unmute user
- All actions logged in #security-logs
"""
    await ctx.send(help_text)

# ---------------- RUN BOT ----------------
bot.run(TOKEN)
