# cogs/music.py — ULTIMATE MUSIC PLAYER
# ═══════════════════════════════════════════════════════════════════════════════
# 12 Commands • YouTube Source • 192kbps • Unlimited Queue
# Join, Leave, Play, Skip, Pause, Resume, Queue, Volume
# NowPlaying, Shuffle, Loop, Lyrics
# ═══════════════════════════════════════════════════════════════════════════════

import discord
from discord.ext import commands
import asyncio
import random
import aiohttp
import yt_dlp
import logging

logger = logging.getLogger("MimarBot.Music")

# ═══════════════════════════════════════════════════════════════════════════════
# FFMPEG & YDL OPTIONS
# ═══════════════════════════════════════════════════════════════════════════════
FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn -b:a 192k'
}

YDL_OPTIONS = {
    'format': 'bestaudio/best',
    'quiet': True,
    'no_warnings': True,
    'extract_flat': False
}

class Music(commands.Cog):
    """🎵 Ultimate voice channel music player with 12 commands."""

    def __init__(self, bot):
        self.bot = bot
        self.queue = {}              # guild_id: [song_dict, ...]
        self.now_playing = {}        # guild_id: song_dict
        self.voice_clients = {}      # guild_id: VoiceClient
        self.loop_mode = {}          # guild_id: "off" | "track" | "queue"
        self.playback_position = {}  # guild_id: seconds played

    # ═══════════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═══════════════════════════════════════════════════════════════════
    def get_queue(self, guild_id: int) -> list:
        """Returns the queue for a guild."""
        if guild_id not in self.queue:
            self.queue[guild_id] = []
        return self.queue[guild_id]

    def get_loop_mode(self, guild_id: int) -> str:
        """Returns loop mode for a guild."""
        return self.loop_mode.get(guild_id, "off")

    async def search_youtube(self, query: str) -> dict:
        """Searches YouTube and returns the first result."""
        loop = asyncio.get_event_loop()
        with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
            try:
                if query.startswith("http"):
                    info = await loop.run_in_executor(None, lambda: ydl.extract_info(query, download=False))
                else:
                    info = await loop.run_in_executor(None, lambda: ydl.extract_info(f"ytsearch:{query}", download=False))
                    if 'entries' in info:
                        info = info['entries'][0]

                return {
                    'title': info.get('title', 'Unknown'),
                    'url': info.get('webpage_url', query),
                    'stream_url': info.get('url'),
                    'duration': info.get('duration', 0),
                    'uploader': info.get('uploader', 'Unknown'),
                    'thumbnail': info.get('thumbnail', ''),
                }
            except Exception as e:
                logger.error(f"YouTube search error: {e}")
                return None

    async def play_next(self, ctx):
        """Plays the next song in the queue."""
        guild_id = ctx.guild.id
        queue = self.get_queue(guild_id)
        loop_mode = self.get_loop_mode(guild_id)

        voice_client = self.voice_clients.get(guild_id)
        if not voice_client:
            return

        # Loop track mode: replay current song
        if loop_mode == "track" and guild_id in self.now_playing:
            song = self.now_playing[guild_id]
        else:
            if not queue:
                self.now_playing.pop(guild_id, None)
                if guild_id in self.voice_clients:
                    await self.voice_clients[guild_id].disconnect()
                    del self.voice_clients[guild_id]
                return

            song = queue.pop(0)

            # Loop queue mode: re-add song to the end
            if loop_mode == "queue":
                queue.append(song)

        self.now_playing[guild_id] = song

        try:
            source = discord.FFmpegPCMAudio(song['stream_url'], **FFMPEG_OPTIONS)

            def after_playing(error):
                if error:
                    logger.error(f"Playback error: {error}")
                asyncio.run_coroutine_threadsafe(self.play_next(ctx), self.bot.loop)

            voice_client.play(source, after=after_playing)

            embed = discord.Embed(
                title="🎵 Now Playing",
                description=f"**[{song['title']}]({song['url']})**\n"
                            f"👤 Uploader: `{song['uploader']}`\n"
                            f"⏱️ Duration: `{song['duration'] // 60}:{song['duration'] % 60:02d}`",
                color=discord.Color.green()
            )
            if song.get('thumbnail'):
                embed.set_thumbnail(url=song['thumbnail'])
            await ctx.send(embed=embed)

        except Exception as e:
            logger.error(f"Playback error: {e}")
            await ctx.send(f"❌ Playback error: {str(e)}")
            await self.play_next(ctx)

    # ═══════════════════════════════════════════════════════════════════
    # 1. JOIN
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="join", aliases=["connect", "enter"])
    async def join_voice(self, ctx):
        """📥 Bot joins your voice channel."""
        if not ctx.author.voice:
            await ctx.send("❌ You need to be in a voice channel first!")
            return

        channel = ctx.author.voice.channel
        voice_client = ctx.voice_client

        if voice_client:
            if voice_client.channel == channel:
                await ctx.send("👋 Already here!")
                return
            await voice_client.move_to(channel)
        else:
            voice_client = await channel.connect()
            self.voice_clients[ctx.guild.id] = voice_client

        await ctx.send(f"✅ Joined **{channel.name}**!")

    # ═══════════════════════════════════════════════════════════════════
    # 2. LEAVE
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="leave", aliases=["disconnect", "quit"])
    async def leave_voice(self, ctx):
        """📤 Bot leaves the voice channel."""
        voice_client = ctx.voice_client
        if voice_client:
            self.queue.pop(ctx.guild.id, None)
            self.now_playing.pop(ctx.guild.id, None)
            self.loop_mode.pop(ctx.guild.id, None)
            await voice_client.disconnect()
            self.voice_clients.pop(ctx.guild.id, None)
            await ctx.send("👋 Goodbye!")
        else:
            await ctx.send("❌ I'm not in a voice channel!")

    # ═══════════════════════════════════════════════════════════════════
    # 3. PLAY
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="play", aliases=["p", "sing"])
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def play_music(self, ctx, *, query: str):
        """▶️ Play a song or add to queue. Supports YouTube URLs and search terms."""
        if not ctx.voice_client:
            if not ctx.author.voice:
                await ctx.send("❌ You need to be in a voice channel first!")
                return
            await ctx.author.voice.channel.connect()
            self.voice_clients[ctx.guild.id] = ctx.voice_client

        async with ctx.typing():
            await ctx.send(f"🔍 Searching: **{query}**")
            song = await self.search_youtube(query)

            if not song:
                await ctx.send("❌ Song not found.")
                return

            queue = self.get_queue(ctx.guild.id)
            queue.append(song)

            if ctx.voice_client.is_playing() or ctx.voice_client.is_paused():
                embed = discord.Embed(
                    title="📋 Added to Queue",
                    description=f"**[{song['title']}]({song['url']})**\n"
                                f"⏱️ `{song['duration'] // 60}:{song['duration'] % 60:02d}`",
                    color=discord.Color.blue()
                )
                embed.set_footer(text=f"Position in queue: {len(queue)}")
                await ctx.send(embed=embed)
            else:
                await self.play_next(ctx)

    @play_music.error
    async def play_music_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in {error.retry_after:.1f}s")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ What should I play? `!play <song name or YouTube URL>`")

    # ═══════════════════════════════════════════════════════════════════
    # 4. SKIP
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="skip", aliases=["s", "next"])
    async def skip_music(self, ctx):
        """⏭️ Skip the current song."""
        voice_client = ctx.voice_client
        if voice_client and voice_client.is_playing():
            voice_client.stop()
            await ctx.send("⏭️ Skipped!")
        else:
            await ctx.send("❌ Nothing is playing!")

    # ═══════════════════════════════════════════════════════════════════
    # 5. PAUSE
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="pause", aliases=["hold"])
    async def pause_music(self, ctx):
        """⏸️ Pause the current song."""
        voice_client = ctx.voice_client
        if voice_client and voice_client.is_playing():
            voice_client.pause()
            await ctx.send("⏸️ Paused.")
        else:
            await ctx.send("❌ Nothing is playing!")

    # ═══════════════════════════════════════════════════════════════════
    # 6. RESUME
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="resume", aliases=["continue", "r", "unpause"])
    async def resume_music(self, ctx):
        """▶️ Resume paused playback."""
        voice_client = ctx.voice_client
        if voice_client and voice_client.is_paused():
            voice_client.resume()
            await ctx.send("▶️ Resumed.")
        else:
            await ctx.send("❌ Nothing is paused!")

    # ═══════════════════════════════════════════════════════════════════
    # 7. QUEUE
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="queue", aliases=["q", "list"])
    async def show_queue(self, ctx):
        """📋 Show the music queue with durations."""
        queue = self.get_queue(ctx.guild.id)
        now = self.now_playing.get(ctx.guild.id)
        loop_mode = self.get_loop_mode(ctx.guild.id)

        embed = discord.Embed(
            title="🎵 Music Queue",
            color=discord.Color.blue()
        )

        if now:
            duration = now.get('duration', 0)
            duration_str = f"{duration // 60}:{duration % 60:02d}" if duration else "?"
            embed.add_field(
                name="▶️ Now Playing",
                value=f"**[{now['title']}]({now['url']})** • `{duration_str}`",
                inline=False
            )

        if queue:
            queue_list = []
            total_duration = 0
            for i, song in enumerate(queue[:15]):
                duration = song.get('duration', 0)
                total_duration += duration
                duration_str = f"{duration // 60}:{duration % 60:02d}" if duration else "?"
                queue_list.append(f"**{i+1}.** [{song['title']}]({song['url']}) • `{duration_str}`")
            queue_text = "\n".join(queue_list)

            if len(queue) > 15:
                queue_text += f"\n\n... and **{len(queue) - 15}** more songs"

            queue_text += f"\n\n**Total Queue Duration:** `{total_duration // 3600}h {(total_duration % 3600) // 60}m`"

            embed.add_field(name=f"📋 Up Next ({len(queue)} songs)", value=queue_text, inline=False)

        if loop_mode != "off":
            embed.add_field(name="🔁 Loop Mode", value=f"`{loop_mode.upper()}`", inline=False)

        if not now and not queue:
            embed.description = "📭 Queue is empty.\nUse `!play <song>` to add something!"

        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # 8. VOLUME
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="volume", aliases=["vol", "v"])
    async def set_volume(self, ctx, volume: int = 50):
        """🔊 Set volume level (0-100). Default: 50"""
        voice_client = ctx.voice_client
        if not voice_client:
            await ctx.send("❌ I'm not in a voice channel!")
            return

        if 0 <= volume <= 100:
            if voice_client.source:
                voice_client.source.volume = volume / 100
            await ctx.send(f"🔊 Volume: **{volume}%**")
        else:
            await ctx.send("❌ Enter a value between 0 and 100!")

    # ═══════════════════════════════════════════════════════════════════
    # 9. NOW PLAYING
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="nowplaying", aliases=["np", "playing"])
    async def now_playing(self, ctx):
        """🎵 Show what's currently playing with details."""
        song = self.now_playing.get(ctx.guild.id)

        if not song:
            await ctx.send("❌ Nothing is playing right now!")
            return

        embed = discord.Embed(
            title="🎵 Now Playing",
            description=f"**[{song['title']}]({song['url']})**\n\n"
                        f"👤 **Uploader:** `{song['uploader']}`\n"
                        f"⏱️ **Duration:** `{song['duration'] // 60}:{song['duration'] % 60:02d}`\n"
                        f"🔁 **Loop:** `{self.get_loop_mode(ctx.guild.id).upper()}`",
            color=discord.Color.green()
        )
        if song.get('thumbnail'):
            embed.set_thumbnail(url=song['thumbnail'])

        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # 10. SHUFFLE
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="shuffle", aliases=["mix"])
    async def shuffle_queue(self, ctx):
        """🔀 Shuffle the music queue."""
        queue = self.get_queue(ctx.guild.id)

        if len(queue) < 2:
            await ctx.send("❌ Queue needs at least 2 songs to shuffle!")
            return

        random.shuffle(queue)
        await ctx.send(f"🔀 Queue shuffled! ({len(queue)} songs)")

    # ═══════════════════════════════════════════════════════════════════
    # 11. LOOP
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="loop", aliases=["repeat"])
    async def set_loop(self, ctx, mode: str = None):
        """
        🔁 Set loop mode.

        Usage: !loop <off|track|queue>
        """
        guild_id = ctx.guild.id
        current = self.get_loop_mode(guild_id)

        if not mode:
            # Toggle through modes
            modes = ["off", "track", "queue"]
            next_mode = modes[(modes.index(current) + 1) % len(modes)]
            self.loop_mode[guild_id] = next_mode
            await ctx.send(f"🔁 Loop mode: **{next_mode.upper()}**")
            return

        mode = mode.lower()
        if mode not in ["off", "track", "queue"]:
            await ctx.send("❌ Invalid mode. Use: `off`, `track`, or `queue`")
            return

        self.loop_mode[guild_id] = mode

        if mode == "off":
            await ctx.send("🔁 Loop disabled.")
        elif mode == "track":
            await ctx.send("🔁 Loop mode: **TRACK** — Current song will repeat.")
        elif mode == "queue":
            await ctx.send("🔁 Loop mode: **QUEUE** — Entire queue will repeat.")

    # ═══════════════════════════════════════════════════════════════════
    # 12. LYRICS
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="lyrics", aliases=["lyric"])
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def get_lyrics(self, ctx, *, song_name: str = None):
        """📝 Get song lyrics. Uses currently playing song if no name given."""
        if not song_name:
            current = self.now_playing.get(ctx.guild.id)
            if current:
                song_name = current['title']
            else:
                await ctx.send("❌ Please provide a song name or play a song first.\nUsage: `!lyrics <song name>`")
                return

        async with ctx.typing():
            try:
                async with aiohttp.ClientSession() as session:
                    # Try to extract artist and title
                    if " - " in song_name:
                        artist, title = song_name.split(" - ", 1)
                    else:
                        artist, title = "", song_name

                    url = f"https://api.lyrics.ovh/v1/{artist}/{title}"
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            lyrics = data.get("lyrics", "")

                            if lyrics:
                                chunks = [lyrics[i:i+2000] for i in range(0, len(lyrics), 2000)]

                                embed = discord.Embed(
                                    title=f"📝 Lyrics: {song_name}",
                                    description=chunks[0] if chunks else "No lyrics found.",
                                    color=discord.Color.purple()
                                )
                                await ctx.send(embed=embed)

                                for chunk in chunks[1:]:
                                    await ctx.send(chunk)
                            else:
                                await ctx.send("❌ No lyrics found for this song.")
                        else:
                            await ctx.send("❌ Lyrics not found. Try a different search term.")
            except Exception as e:
                logger.error(f"Lyrics error: {e}")
                await ctx.send(f"❌ Failed to fetch lyrics: {str(e)}")

    @get_lyrics.error
    async def lyrics_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in {error.retry_after:.1f}s")

    # ═══════════════════════════════════════════════════════════════════
    # MUSIC HELP
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="musichelp", aliases=["music"])
    async def music_help(self, ctx):
        """🎵 Shows all music commands."""
        embed = discord.Embed(
            title="🎵 Music Player Commands",
            description=(
                "*Full voice channel music player with 12 commands.*\n\n"
                f"**Source:** YouTube\n"
                f"**Quality:** `192kbps`\n"
                f"**Queue:** `Unlimited`\n"
                f"**Volume:** `0-100%`\n"
                f"**Loop:** `off/track/queue`\n\n"
                f"{'─' * 40}\n"
            ),
            color=discord.Color.green()
        )

        embed.add_field(name="📥 `!join`", value="Join voice channel\n`connect` `enter`", inline=True)
        embed.add_field(name="📤 `!leave`", value="Leave voice channel\n`disconnect` `quit`", inline=True)
        embed.add_field(name="▶️ `!play <song>`", value="Play/queue song\n`p` `sing`", inline=True)
        embed.add_field(name="⏭️ `!skip`", value="Skip current song\n`s` `next`", inline=True)
        embed.add_field(name="⏸️ `!pause`", value="Pause playback\n`hold`", inline=True)
        embed.add_field(name="▶️ `!resume`", value="Resume playback\n`continue` `r` `unpause`", inline=True)
        embed.add_field(name="📋 `!queue`", value="Show queue\n`q` `list`", inline=True)
        embed.add_field(name="🔊 `!volume <0-100>`", value="Set volume\n`vol` `v`", inline=True)
        embed.add_field(name="🎵 `!nowplaying`", value="Show current song\n`np` `playing`", inline=True)
        embed.add_field(name="🔀 `!shuffle`", value="Shuffle queue\n`mix`", inline=True)
        embed.add_field(name="🔁 `!loop [mode]`", value="Set loop mode\n`repeat`", inline=True)
        embed.add_field(name="📝 `!lyrics [song]`", value="Get song lyrics\n`lyric`", inline=True)

        embed.set_footer(text="MimarBot Music • 12 commands • YouTube source")
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Music(bot))