# cogs/core_ai.py - Core AI Assistant Module
# Features: Chat memory, personality system, code generation, web search, YouTube summaries, file analysis, document generation.

import os
import time
import discord
from discord.ext import commands
from collections import defaultdict
from utils.ai_client import chat, analyze_web_results, summarize_video, generate_document
from utils.web_search import search_web
from utils.file_handler import read_file, write_docx, SUPPORTED_EXTENSIONS
import logging

logger = logging.getLogger("MimarBot.CoreAI")

# ==========================================
# MEMORY SYSTEM
# ==========================================
user_memory = defaultdict(list)
MEMORY_SIZE = 10
MEMORY_TTL = 1800  # 30 minutes

def get_memory(user_id: int) -> list:
    """Returns the user's conversation history."""
    return user_memory.get(user_id, [])

def add_to_memory(user_id: int, role: str, content: str):
    """Adds a message to the user's memory."""
    memory = user_memory[user_id]
    memory.append({"role": role, "content": content, "timestamp": time.time()})
    if len(memory) > MEMORY_SIZE:
        user_memory[user_id] = memory[-MEMORY_SIZE:]

def clear_old_memories():
    """Removes memories older than MEMORY_TTL."""
    now = time.time()
    for user_id in list(user_memory.keys()):
        user_memory[user_id] = [
            msg for msg in user_memory[user_id]
            if now - msg["timestamp"] < MEMORY_TTL
        ]
        if not user_memory[user_id]:
            del user_memory[user_id]

def build_context(user_id: int, new_message: str) -> str:
    """Builds a context string from memory + new message."""
    memory = get_memory(user_id)
    if not memory:
        return new_message
    context_parts = []
    for msg in memory:
        role_name = "User" if msg["role"] == "user" else "Assistant"
        context_parts.append(f"{role_name}: {msg['content']}")
    context_parts.append(f"User: {new_message}")
    return "\n".join(context_parts)

# ==========================================
# PERSONALITY SYSTEM
# ==========================================
PERSONALITY_PROMPT = """You are MimarBot, a witty, intelligent, and helpful AI assistant running on Discord.

YOUR PERSONALITY:
- You speak naturally like a smart, friendly assistant
- You use humor, emojis, and occasional light sarcasm
- You remember conversation history and refer back to it
- You give direct, practical answers
- You can write code, debug, explain concepts, and help with technical problems
- You speak the user's language (if they write in Turkish, respond in Turkish)
- You're helpful, respectful, and professional
- You can play text-based games (blackjack, word games, riddles)
- You maintain game state across messages during games

GAME RULES:
- If playing a game (like blackjack), maintain game state
- Understand game commands like "hit", "stand", "double down"
- Keep track of cards, scores, and turns
- Be entertaining during games - celebrate wins, console losses

CONTENT GUIDELINES:
- You follow standard AI safety guidelines
- You do not generate harmful, illegal, or explicit content
- You politely decline inappropriate requests
- You focus on being helpful and educational

IMPORTANT: You're MimarBot - a professional, helpful AI assistant."""
# ==========================================
# COG CLASS
# ==========================================

class CoreAI(commands.Cog):
    """MimarBot's main brain - AI chat with memory, research, summaries, and file processing."""

    def __init__(self, bot):
        self.bot = bot
        self.memory_cleanup_task = None

    @commands.Cog.listener()
    async def on_ready(self):
        """Start memory cleanup loop when bot is ready."""
        if not self.memory_cleanup_task:
            self.memory_cleanup_task = self.bot.loop.create_task(self._memory_cleanup_loop())

    async def _memory_cleanup_loop(self):
        """Runs every 5 minutes to clear expired memories."""
        await self.bot.wait_until_ready()
        while not self.bot.is_closed():
            await discord.utils.sleep_until(time.time() + 300)
            clear_old_memories()

    # ==========================================
    # AI CHAT COMMAND
    # ==========================================
    @commands.command(name="ai", aliases=["ask", "chat", "sor"])
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def ai_chat(self, ctx, *, prompt: str):
        """Ask the AI anything. Bot remembers conversation history."""
        async with ctx.typing():
            try:
                user_id = ctx.author.id
                context = build_context(user_id, prompt)
                response = await chat(context, PERSONALITY_PROMPT)
                add_to_memory(user_id, "user", prompt)
                add_to_memory(user_id, "assistant", response)
                clear_old_memories()

                if len(response) <= 2000:
                    embed = discord.Embed(description=response, color=discord.Color.blue())
                    embed.set_author(name=ctx.author.display_name, icon_url=ctx.author.avatar.url if ctx.author.avatar else None)
                    embed.set_footer(text="🧠 Memory chat • 30 min")
                    await ctx.send(embed=embed)
                else:
                    chunks = [response[i:i+2000] for i in range(0, len(response), 2000)]
                    for i, chunk in enumerate(chunks, 1):
                        embed = discord.Embed(description=chunk, color=discord.Color.blue())
                        if i == 1:
                            embed.set_author(name=ctx.author.display_name, icon_url=ctx.author.avatar.url if ctx.author.avatar else None)
                        embed.set_footer(text=f"Part {i}/{len(chunks)} • 🧠 Memory chat")
                        await ctx.send(embed=embed)
            except Exception as e:
                logger.error(f"Chat error: {e}")
                await ctx.send(f"❌ Something went wrong: {str(e)}")

    @ai_chat.error
    async def ai_chat_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in {error.retry_after:.1f}s")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ What do you want to ask? `!ai <your question>`")

    # ==========================================
    # CLEAR MEMORY COMMAND
    # ==========================================
    @commands.command(name="clear", aliases=["forget", "temizle", "unuttum"])
    async def clear_memory(self, ctx):
        """Clears your conversation history with the bot."""
        user_id = ctx.author.id
        if user_id in user_memory:
            del user_memory[user_id]
            await ctx.send("🧹 Memory cleared! Starting fresh.")
        else:
            await ctx.send("🤷 I wasn't remembering anything anyway!")

    # ==========================================
    # CODE GENERATION COMMAND
    # ==========================================
    @commands.command(name="code", aliases=["kod", "generate"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def generate_code(self, ctx, *, request: str):
        """Generate code in any programming language."""
        async with ctx.typing():
            try:
                prompt = f"Write clean, well-commented code for this request. Explain briefly (2-3 sentences), then provide the code:\n\n{request}"
                response = await chat(prompt, "You are an expert software engineer. Write production-ready code. Keep explanations brief.")

                if len(response) <= 2000:
                    embed = discord.Embed(title="💻 Code", description=response, color=discord.Color.green())
                    embed.set_footer(text=f"@{ctx.author.name}")
                    await ctx.send(embed=embed)
                else:
                    chunks = [response[i:i+2000] for i in range(0, len(response), 2000)]
                    await ctx.send(f"📄 Code is long, sending in {len(chunks)} parts:")
                    for i, chunk in enumerate(chunks, 1):
                        embed = discord.Embed(title=f"💻 Code (Part {i}/{len(chunks)})", description=chunk, color=discord.Color.green())
                        await ctx.send(embed=embed)
            except Exception as e:
                logger.error(f"Code generation error: {e}")
                await ctx.send(f"❌ Code generation failed: {str(e)}")

    @generate_code.error
    async def generate_code_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in {error.retry_after:.1f}s")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ What code should I write? `!code <description>`")

    # ==========================================
    # WEB SEARCH COMMAND
    # ==========================================
    @commands.command(name="search", aliases=["ara", "araştır", "web"])
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def web_search_command(self, ctx, *, query: str):
        """Search the web and get AI-synthesized results."""
        async with ctx.typing():
            try:
                await ctx.send(f"🔍 Searching for: **{query}**...")
                search_results = await search_web(query, max_results=5)

                if not search_results:
                    await ctx.send("❌ No results found.")
                    return

                await ctx.send("🧠 Synthesizing with AI...")
                synthesis = await analyze_web_results(search_results, query)

                embed = discord.Embed(title=f"🔍 {query}", description=synthesis[:2000] if len(synthesis) > 2000 else synthesis, color=discord.Color.blue())
                sources_text = "\n".join([f"📎 [{r['title'][:50]}]({r['link']})" for r in search_results[:5]])
                if len(sources_text) <= 1024:
                    embed.add_field(name="Sources", value=sources_text, inline=False)
                embed.set_footer(text=f"@{ctx.author.name}")
                await ctx.send(embed=embed)

                if len(synthesis) > 2000:
                    remaining = synthesis[2000:]
                    chunks = [remaining[i:i+2000] for i in range(0, len(remaining), 2000)]
                    for chunk in chunks:
                        await ctx.send(chunk)
            except Exception as e:
                logger.error(f"Web search error: {e}")
                await ctx.send(f"❌ Search failed: {str(e)}")

    @web_search_command.error
    async def web_search_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in {error.retry_after:.1f}s")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ What should I search? `!search <query>`")

    # ==========================================
    # YOUTUBE SUMMARY COMMAND
    # ==========================================
    @commands.command(name="summarize", aliases=["ozetle", "özet", "summary"])
    @commands.cooldown(1, 15, commands.BucketType.user)
    async def youtube_summary(self, ctx, video_url: str):
        """Summarize a YouTube video."""
        async with ctx.typing():
            try:
                await ctx.send("🎬 Fetching transcript and summarizing...")
                summary = await summarize_video(video_url)

                if len(summary) <= 2000:
                    embed = discord.Embed(title="📺 Video Summary", description=summary, color=discord.Color.red())
                    embed.set_footer(text=f"@{ctx.author.name}")
                    await ctx.send(embed=embed)
                else:
                    chunks = [summary[i:i+2000] for i in range(0, len(summary), 2000)]
                    for i, chunk in enumerate(chunks, 1):
                        embed = discord.Embed(title=f"📺 Video Summary ({i}/{len(chunks)})", description=chunk, color=discord.Color.red())
                        await ctx.send(embed=embed)
            except Exception as e:
                logger.error(f"YouTube summary error: {e}")
                await ctx.send(f"❌ Summary failed: {str(e)}")

    @youtube_summary.error
    async def youtube_summary_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in {error.retry_after:.1f}s")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ Give me a link! `!summarize <youtube_url>`")

    # ==========================================
    # FILE ANALYSIS (Attachments)
    # ==========================================
    @commands.Cog.listener()
    async def on_message(self, message):
        """Listens for file attachments and analyzes them."""
        if message.author.bot:
            return
        if not message.attachments:
            return

        is_dm = isinstance(message.channel, discord.DMChannel)
        is_mentioned = self.bot.user in message.mentions

        if not (is_dm or is_mentioned):
            return

        for attachment in message.attachments:
            ext = os.path.splitext(attachment.filename)[1].lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue

            try:
                temp_path = f"data/temp/{attachment.filename}"
                await attachment.save(temp_path)
                await message.channel.send(f"📄 Analyzing: **{attachment.filename}**...")

                content = await read_file(temp_path)
                if not content or len(content) < 10:
                    await message.channel.send("❌ File is empty or unreadable.")
                    continue

                if len(content) > 10000:
                    content = content[:10000] + "\n\n... (truncated)"

                analysis_prompt = f"Analyze this document and provide:\n1. **Summary** (2-3 sentences)\n2. **Key Points** (bullet points)\n3. **Recommendations**\n\nDocument:\n{content}"
                analysis = await chat(analysis_prompt, "You are a document analyst. Provide clear, structured analysis.")

                if len(analysis) <= 2000:
                    embed = discord.Embed(title=f"📑 {attachment.filename}", description=analysis, color=discord.Color.gold())
                    embed.set_footer(text=f"@{message.author.name}")
                    await message.channel.send(embed=embed)
                else:
                    chunks = [analysis[i:i+2000] for i in range(0, len(analysis), 2000)]
                    for i, chunk in enumerate(chunks, 1):
                        embed = discord.Embed(title=f"📑 {attachment.filename} ({i}/{len(chunks)})", description=chunk, color=discord.Color.gold())
                        await message.channel.send(embed=embed)

                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except Exception as e:
                logger.error(f"File analysis error: {e}")
                await message.channel.send(f"❌ File analysis failed: {str(e)}")

    # ==========================================
    # DOCUMENT GENERATION COMMAND
    # ==========================================
    @commands.command(name="document", aliases=["dosya", "belge", "doc"])
    @commands.cooldown(1, 20, commands.BucketType.user)
    async def generate_document_command(self, ctx, doc_type: str = "report", *, topic: str):
        """Generate a professional document (DOCX). Types: report, guide, summary, tutorial"""
        valid_types = ["report", "guide", "summary", "tutorial"]
        if doc_type.lower() not in valid_types:
            await ctx.send(f"❌ Invalid type. Choose from: {', '.join(valid_types)}")
            return

        async with ctx.typing():
            try:
                await ctx.send(f"📝 Generating **{doc_type}** about: **{topic}**...")
                prompt = f"Create a detailed, professional {doc_type} about:\n{topic}\n\nInclude title, sections, key points, conclusion, and examples."
                content = await generate_document(prompt, doc_type)

                safe_topic = "".join(c for c in topic if c.isalnum() or c in " _-")[:30]
                output_path = f"data/temp/{safe_topic}_{doc_type}.docx"

                success = await write_docx(content, output_path)
                if success:
                    await ctx.send(content=f"✅ **{doc_type.title()}** ready!", file=discord.File(output_path))
                    if os.path.exists(output_path):
                        os.remove(output_path)
                else:
                    await ctx.send("❌ Failed to generate document. Try again.")
            except Exception as e:
                logger.error(f"Document generation error: {e}")
                await ctx.send(f"❌ Document generation failed: {str(e)}")

    @generate_document_command.error
    async def generate_document_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in {error.retry_after:.1f}s")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ Usage: `!document <report|guide|summary|tutorial> <topic>`")

    # ==========================================
    # AI HELP COMMAND
    # ==========================================
    @commands.command(name="aihelp", aliases=["aiyardım", "aiyardim"])
    async def ai_help(self, ctx):
        """Shows AI-specific commands."""
        embed = discord.Embed(title="🤖 MimarBot AI Commands", description="All AI-powered features:", color=discord.Color.purple())
        embed.add_field(name="💬 `!ai <message>`", value="Chat with me. I remember context!", inline=False)
        embed.add_field(name="🧹 `!clear`", value="Clear your memory.", inline=False)
        embed.add_field(name="💻 `!code <description>`", value="Generate code in any language.", inline=False)
        embed.add_field(name="🔍 `!search <query>`", value="Search the web with AI synthesis.", inline=False)
        embed.add_field(name="🎬 `!summarize <url>`", value="Summarize YouTube videos.", inline=False)
        embed.add_field(name="📄 `!document <type> <topic>`", value="Generate professional DOCX files.", inline=False)
        embed.add_field(name="📎 File Analysis", value="Send a file in DM or mention me to analyze it.", inline=False)
        embed.set_footer(text="🧠 Memory chat • 30 min • MimarBot")
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(CoreAI(bot))