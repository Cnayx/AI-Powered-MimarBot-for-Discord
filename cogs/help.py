# cogs/help.py — MIMARBOT ULTIMATE COMMAND CENTER
# ═══════════════════════════════════════════════════════════════════════════════
# 95 Commands • 150+ Aliases • 7 Categories • Premium Design
# Every line carefully crafted — Discord's finest help menu.
# ═══════════════════════════════════════════════════════════════════════════════

import discord
from discord.ext import commands
from datetime import datetime
import logging

logger = logging.getLogger("MimarBot.Help")

# ═══════════════════════════════════════════════════════════════════════════════
# COLOR PALETTE — Custom color for each category
# ═══════════════════════════════════════════════════════════════════════════════
BLURPLE        = 0x5865F2
SAPPHIRE       = 0x3B82F6
AMBER          = 0xF59E0B
AMETHYST       = 0x8B5CF6
EMERALD        = 0x10B981
MIDNIGHT       = 0x1E293B
STEEL          = 0x6B7280
CRIMSON        = 0xDC143C
GOLD           = 0xF0C040
ORANGE_MOD     = 0xFF6B35
TEAL_ARCH      = 0x2DD4BF

# ═══════════════════════════════════════════════════════════════════════════════
# EMOJI CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════════
E_AI           = "💬"
E_CODE         = "💻"
E_CLEAR        = "🧹"
E_AIHELP       = "📚"
E_SEARCH       = "🔍"
E_SUMMARIZE    = "🎬"
E_DOCUMENT     = "📄"
E_FILE         = "📎"
E_IMAGINE      = "🎨"
E_QUICKDRAW    = "⚡"
E_STYLES       = "🎭"
E_VARIATIONS   = "🔄"
E_COMPARE      = "⚖️"
E_RATIOS       = "📐"
E_IMGHELP      = "🖼️"
E_IMGSTATS     = "📊"
E_JOIN         = "📥"
E_LEAVE        = "📤"
E_PLAY         = "▶️"
E_SKIP         = "⏭️"
E_PAUSE        = "⏸️"
E_RESUME       = "▶️"
E_QUEUE        = "📋"
E_VOLUME       = "🔊"
E_NOWPLAYING   = "🎵"
E_SHUFFLE      = "🔀"
E_LOOP         = "🔁"
E_LYRICS       = "📝"
E_IP           = "🌐"
E_DOMAIN       = "🔍"
E_EMAIL        = "📧"
E_PHONE        = "📱"
E_URLSCAN      = "🔗"
E_USERNAME     = "👤"
E_HASH         = "🔐"
E_PASSWORD     = "🔑"
E_DNS          = "🌐"
E_OSINT        = "📚"
E_HELP         = "📋"
E_PING         = "🏓"
E_STATS        = "📊"
E_INFO         = "ℹ️"
E_INVITE       = "🔗"
E_LINK         = "🔗"
E_AITEST       = "🧪"
E_SERVER       = "🌐"
E_USERS        = "👥"
E_LATENCY      = "🏓"
E_PREFIX       = "⌨️"
E_COMMANDS     = "📜"
E_MODULES      = "🧩"
E_STAR         = "⭐"
E_WARN         = "⚠️"
E_CHECK        = "✅"
E_CROSS        = "❌"
E_LOCK         = "🔒"
E_KEY          = "🔐"
E_FREE         = "🆓"
E_ROCKET       = "🚀"
E_CROWN        = "🏆"
E_FIRE         = "🔥"
E_SPARKLES     = "✨"
E_HEART        = "❤️"
E_BOT          = "🤖"
E_WORLD        = "🌍"
E_CLOCK        = "🕐"
E_MAP          = "🗺️"
E_SHIELD       = "🛡️"
E_GLOBE        = "🌐"
E_HOURGLASS    = "⏳"
E_BOOK         = "📖"
E_PENCIL       = "✏️"
E_GEAR         = "⚙️"
E_PACKAGE      = "📦"
E_BRAIN        = "🧠"
E_EYES         = "👀"
E_MEGAPHONE    = "📣"
E_BULB         = "💡"
E_HAMMER       = "🔨"
E_WRENCH       = "🔧"
E_MICROSCOPE   = "🔬"
E_TOOLBOX      = "🧰"
E_DIVIDER      = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
E_MOD           = "🛡️"
E_ARCH          = "🏗️"
E_ROLE          = "🎭"
E_CHANNEL       = "📝"
E_CATEGORY      = "📁"
E_EMOJI         = "😀"
E_BACKUP        = "💾"
E_MUTE          = "🔇"
E_UNMUTE        = "🔊"
E_KICK          = "👢"
E_BAN           = "🔨"
E_AUTOROLE      = "🎭"
E_WELCOME       = "👋"
E_AUDIT         = "📋"
E_MASSROLE      = "👥"
E_PERM          = "🛡️"
E_CLEARALL      = "🚨"
E_SETRULES      = "📚"
E_SETMODLOG     = "📋"
E_MODCONFIG     = "⚙️"
E_WARNS         = "📋"
E_MODHELP       = "🛡️"
E_ARCHHELP      = "🏗️"
E_CUSTOMTEMP    = "🎨"
E_ADDROLE       = "➕"
E_DELROLE       = "🗑️"
E_RENAMEROLE    = "✏️"
E_COLORROLE     = "🎨"
E_CREATECH      = "📝"
E_DELCH         = "🗑️"
E_RENAMECH      = "✏️"
E_TOPIC         = "📌"
E_LOCK_CH       = "🔒"
E_UNLOCK_CH     = "🔓"
E_SLOWMODE      = "⏱️"
E_NSFW          = "🔞"
E_CLONE         = "📋"
E_MOVE          = "📦"
E_CREATECAT     = "📁"
E_DELCAT        = "🗑️"
E_RENAMECAT     = "✏️"
E_SERVERNAME    = "🏷️"
E_SERVERINFO    = "📊"
E_ADDEMOJI      = "😀"
E_LISTEMOJI     = "😀"
E_DELEMOJI      = "🗑️"
E_INVITECREATE  = "🔗"
E_AUTO_ROLE     = "🎭"
E_WELCOME_MSG   = "👋"
E_PERM_TEMPLATE = "🛡️"
E_CLEAR_ALL     = "🚨"
E_BACKUP_DB     = "💾"
E_AUDIT_LOG     = "📋"
E_PURGE         = "🧹"
E_LOCKDOWN      = "🔒"
E_UNLOCKALL     = "🔓"
E_SLOWMODEALL   = "⏱️"
E_CHANNELINFO   = "📝"
E_ROLEINFO      = "🎭"
E_DUPLICATE     = "📋"
E_DELALLCH      = "🗑️"
E_DELALLROLES   = "🗑️"


class HelpMenu(commands.Cog):
    """🏆 MimarBot Premium Command Center — 95 commands, 7 categories."""

    def __init__(self, bot):
        self.bot = bot

    # ═══════════════════════════════════════════════════════════════════
    # !help — MAIN MENU
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(
        name="help",
        aliases=["h", "commands", "yardim", "yardım", "cmd", "menu", "komutlar", "komut", "yardımm", "helpp", "cmds", "yardm"]
    )
    async def help_menu(self, ctx, category: str = None):
        """🏆 MimarBot Ultimate Command Center"""
        prefix = "!"
        BOT = self.bot.user
        avatar = BOT.avatar.url if BOT.avatar else None
        servers = len(self.bot.guilds)
        users = sum(g.member_count for g in self.bot.guilds)
        ping = round(self.bot.latency * 1000)
        cmds = len(self.bot.commands)
        cogs_count = len(self.bot.cogs)

        # ── MAIN MENU ──
        if not category:
            embed = discord.Embed(
                title="",
                description=(
                    f"# {E_CROWN} {BOT.name}\n"
                    f"### {E_SPARKLES} *The Ultimate All-in-One AI Assistant for Discord* {E_SPARKLES}\n"
                    f"{E_DIVIDER}\n\n"
                    f"{E_SERVER} **Servers:** `{servers}`  •  "
                    f"{E_USERS} **Users:** `{users}`  •  "
                    f"{E_LATENCY} **Latency:** `{ping}ms`\n"
                    f"{E_PREFIX} **Prefix:** `{prefix}`  •  "
                    f"{E_COMMANDS} **Commands:** `{cmds}`  •  "
                    f"{E_MODULES} **Modules:** `{cogs_count}`\n\n"
                    f"{E_DIVIDER}\n"
                    f"### {E_BOOK} Categories\n"
                    f"*Type `{prefix}help <category>` for detailed commands.*\n"
                    f"*See everything: `{prefix}help all`*\n"
                ),
                color=BLURPLE,
                timestamp=datetime.utcnow()
            )
            if avatar:
                embed.set_thumbnail(url=avatar)

            # AI & Chat
            embed.add_field(
                name=f"{E_AI} **AI & Chat** · `{prefix}help ai`",
                value=f"```yaml\nCommands: ai | code | clear | aihelp | search | summarize | document\n```\n"
                      f"*{E_BRAIN} Chat with memory, code generation, web search, YouTube summaries, documents.*",
                inline=False
            )

            # Media & Creation
            embed.add_field(
                name=f"{E_IMAGINE} **Media & Creation** · `{prefix}help media`",
                value=f"```yaml\nCommands: imagine | i | styles | variations | compare | ratios | imghelp | imgstats\n```\n"
                      f"*{E_FIRE} AI image generation with 10 styles and 5 ratios.*",
                inline=False
            )

            # Music
            embed.add_field(
                name=f"{E_PLAY} **Music Player** · `{prefix}help music`",
                value=f"```yaml\nCommands: join | leave | play | skip | pause | resume | queue | volume | nowplaying | shuffle | loop | lyrics\n```\n"
                      f"*{E_MEGAPHONE} Full voice channel music player. YouTube source, unlimited queue.*",
                inline=False
            )

            # Moderation
            embed.add_field(
                name=f"{E_MOD} **Moderation** · `{prefix}help moderation`",
                value=f"```yaml\nCommands: setrules | setmodlog | modconfig | warn | mute | unmute | kick | ban | warns | purge | lockdown | unlockall | slowmodeall | modhelp\n```\n"
                      f"*{E_SHIELD} AI-powered moderation with 20+ protection features.*",
                inline=False
            )

            # Server Architect
            embed.add_field(
                name=f"{E_ARCH} **Server Architect** · `{prefix}help architect`",
                value=f"```yaml\nCommands: architect | customtemplate | createrole | createchannel | createcategory | emoji | backup | clearall | 30+ more\n```\n"
                      f"*{E_HAMMER} Build your entire server with one command. 38+ management tools.*",
                inline=False
            )

            # OSINT
            embed.add_field(
                name=f"{E_LOCK} **OSINT Tools** · `{prefix}help osint`",
                value=f"```yaml\nCommands: ip | domain | email | phone | urlscan | username | hash | password | dns | osint\n```\n"
                      f"*{E_MICROSCOPE} Intelligence gathering tools. DM only for privacy.*",
                inline=False
            )

            # Utility
            embed.add_field(
                name=f"{E_GEAR} **Utility** · `{prefix}help utility`",
                value=f"```yaml\nCommands: help | ping | stats | info | invite | aitest\n```\n"
                      f"*{E_WRENCH} System utilities. Statistics, info, invite link.*",
                inline=False
            )

            # Quick Start
            embed.add_field(
                name=f"{E_DIVIDER}",
                value=(
                    f"### {E_ROCKET} Quick Start\n"
                    f"> {E_AI} `{prefix}ai Hello, how are you?`\n"
                    f"> {E_CODE} `{prefix}code Python binary search algorithm`\n"
                    f"> {E_SEARCH} `{prefix}search latest tech news 2026`\n"
                    f"> {E_IMAGINE} `{prefix}imagine style:cyberpunk neon city at night`\n"
                    f"> {E_PLAY} `{prefix}play Duman - Senden Daha Güzel`\n"
                    f"> {E_ARCH} `{prefix}architect yazilim`\n"
                    f"> {E_IP} `{prefix}ip 8.8.8.8` *(DM only)*\n\n"
                    f"{E_BOOK} *Full command reference: `{prefix}help all`*\n"
                    f"{E_BULB} *Detailed category: `{prefix}help <category>`*"
                ),
                inline=False
            )

            embed.set_footer(
                text=f"{E_CROWN} {BOT.name} v2.0 • {prefix}help <category>",
                icon_url=avatar
            )
            await ctx.send(embed=embed)
            return

        # ── ALL COMMANDS ──
        if category == "all":
            embed = discord.Embed(
                title=f"{E_BOOK} Command Encyclopedia — All {cmds} Commands",
                description=(
                    f"*Complete reference of every command.*\n\n"
                    f"{E_PREFIX} **Prefix:** `{prefix}`\n"
                    f"{E_COMMANDS} **Total Commands:** `{cmds}`\n"
                    f"{E_MODULES} **Active Modules:** `{cogs_count}`\n\n"
                    f"{E_DIVIDER}\n"
                ),
                color=BLURPLE,
                timestamp=datetime.utcnow()
            )
            if avatar:
                embed.set_thumbnail(url=avatar)

            embed.add_field(
                name=f"{E_AI} AI & Chat `(7)`",
                value=f"`{prefix}ai` `{prefix}code` `{prefix}clear` `{prefix}aihelp` `{prefix}search` `{prefix}summarize` `{prefix}document`\n📎 File Analysis",
                inline=False
            )
            embed.add_field(
                name=f"{E_IMAGINE} Media & Creation `(8)`",
                value=f"`{prefix}imagine` `{prefix}i` `{prefix}styles` `{prefix}variations` `{prefix}compare` `{prefix}ratios` `{prefix}imghelp` `{prefix}imgstats`",
                inline=False
            )
            embed.add_field(
                name=f"{E_PLAY} Music Player `(12)`",
                value=f"`{prefix}join` `{prefix}leave` `{prefix}play` `{prefix}skip` `{prefix}pause` `{prefix}resume` `{prefix}queue` `{prefix}volume` `{prefix}nowplaying` `{prefix}shuffle` `{prefix}loop` `{prefix}lyrics`",
                inline=False
            )
            embed.add_field(
                name=f"{E_MOD} Moderation `(14)`",
                value=f"`{prefix}setrules` `{prefix}setmodlog` `{prefix}modconfig` `{prefix}warn` `{prefix}mute` `{prefix}unmute` `{prefix}kick` `{prefix}ban` `{prefix}warns` `{prefix}purge` `{prefix}lockdown` `{prefix}unlockall` `{prefix}slowmodeall` `{prefix}modhelp`",
                inline=False
            )
            embed.add_field(
                name=f"{E_ARCH} Server Architect `(38)`",
                value=f"`{prefix}architect` `{prefix}customtemplate` `{prefix}createrole` `{prefix}deleterole` `{prefix}renamerole` `{prefix}colorrole` `{prefix}massrole` `{prefix}roleinfo` `{prefix}createchannel` `{prefix}deletechannel` `{prefix}renamechannel` `{prefix}topic` `{prefix}lock` `{prefix}unlock` `{prefix}slowmode` `{prefix}nsfw` `{prefix}clone` `{prefix}move` `{prefix}channelinfo` `{prefix}createcategory` `{prefix}deletecategory` `{prefix}renamecategory` `{prefix}servername` `{prefix}serverinfo` `{prefix}addemoji` `{prefix}listemoji` `{prefix}deleteemoji` `{prefix}invitecreate` `{prefix}autorole` `{prefix}welcome` `{prefix}permtemplate` `{prefix}clearall` `{prefix}backup` `{prefix}auditlog` `{prefix}deleteallchannels` `{prefix}deleteallroles` `{prefix}duplicate` `{prefix}archhelp`",
                inline=False
            )
            embed.add_field(
                name=f"{E_LOCK} OSINT Tools `(10)`",
                value=f"`{prefix}ip` `{prefix}domain` `{prefix}email` `{prefix}phone` `{prefix}urlscan` `{prefix}username` `{prefix}hash` `{prefix}password` `{prefix}dns` `{prefix}osint`",
                inline=False
            )
            embed.add_field(
                name=f"{E_GEAR} Utility `(6)`",
                value=f"`{prefix}help` `{prefix}ping` `{prefix}stats` `{prefix}info` `{prefix}invite` `{prefix}aitest`",
                inline=False
            )

            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help <category> for details", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ═══════════════════════════════════════════
        # 💬 AI & CHAT
        # ═══════════════════════════════════════════
        if category == "ai":
            embed = discord.Embed(
                title=f"{E_AI} AI & Chat Commands",
                description=(
                    f"*Intelligent conversation with memory. Code generation. Web search. YouTube summaries. Documents.*\n\n"
                    f"{E_BRAIN} **Memory:** Last `10 messages` • `30-minute` TTL\n"
                    f"{E_MEGAPHONE} **Personality:** Intelligent, witty, helpful\n"
                    f"{E_WORLD} **Languages:** Auto-detects Turkish & English\n"
                    f"{E_FIRE} **Games:** Blackjack, word games, RPGs\n\n"
                    f"{E_DIVIDER}\n"
                ),
                color=SAPPHIRE,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="AI & Chat Module — 7 Commands", icon_url=avatar)

            embed.add_field(name=f"{E_AI} `{prefix}ai <message>`", value=f"> *Chat with AI. Has memory, understands context.*\n**Aliases:** `ask` `chat` `sor`\n**Cooldown:** `3s`\n**Example:** `{prefix}ai What is quantum computing?`", inline=False)
            embed.add_field(name=f"{E_CODE} `{prefix}code <description>`", value=f"> *Generate production-ready code.*\n**Aliases:** `kod` `generate`\n**Cooldown:** `5s`", inline=False)
            embed.add_field(name=f"{E_CLEAR} `{prefix}clear`", value=f"> *Clear your conversation memory.*\n**Aliases:** `forget` `temizle` `unuttum`", inline=False)
            embed.add_field(name=f"{E_AIHELP} `{prefix}aihelp`", value=f"> *Show AI-specific help.*\n**Aliases:** `aiyardım` `aiyardim`", inline=False)
            embed.add_field(name=f"{E_SEARCH} `{prefix}search <query>`", value=f"> *Web search with AI synthesis.*\n**Aliases:** `ara` `araştır` `web`\n**Cooldown:** `10s`", inline=False)
            embed.add_field(name=f"{E_SUMMARIZE} `{prefix}summarize <url>`", value=f"> *Summarize YouTube video.*\n**Aliases:** `ozetle` `özet` `summary`\n**Cooldown:** `15s`", inline=False)
            embed.add_field(name=f"{E_DOCUMENT} `{prefix}document <type> <topic>`", value=f"> *Generate professional DOCX.*\n**Types:** `report` `guide` `summary` `tutorial`\n**Cooldown:** `20s`", inline=False)
            embed.add_field(name=f"{E_FILE} File Analysis", value=f"> *Send PDF/DOCX/TXT in DM or mention the bot.*\n**Supported:** `.pdf` `.docx` `.txt`", inline=False)

            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ═══════════════════════════════════════════
        # 🎨 MEDIA
        # ═══════════════════════════════════════════
        if category == "media":
            embed = discord.Embed(
                title=f"{E_IMAGINE} Media & Creation Commands",
                description=(
                    f"*AI image generation with ZERO restrictions.*\n\n"
                    f"{E_FIRE} **Primary:** Stable Diffusion XL *(NVIDIA)*\n"
                    f"{E_FREE} **Fallback:** Pollinations.ai *(free, unfiltered)*\n"
                    f"{E_STYLES} **Styles:** `10` presets\n"
                    f"{E_GEAR} **Ratios:** `5` options\n\n"
                    f"{E_DIVIDER}\n"
                ),
                color=AMETHYST,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="Media Module — 8 Commands", icon_url=avatar)

            embed.add_field(name=f"{E_IMAGINE} `{prefix}imagine <args>`", value=f"> *Generate AI images from text descriptions.*\n**Styles:** realistic, anime, cyberpunk, fantasy, painting, dark, cinematic, 3d, minimalist\n**Ratios:** square, wide, portrait, hd, fullhd\n**Cooldown:** `10s`", inline=False)
            embed.add_field(name=f"{E_QUICKDRAW} `{prefix}i <prompt>`", value=f"> *Quick image with default style.*\n**Cooldown:** `5s`", inline=False)
            embed.add_field(name=f"{E_STYLES} `{prefix}styles`", value=f"> *List all 10 styles.*", inline=False)
            embed.add_field(name=f"{E_VARIATIONS} `{prefix}variations <prompt>`", value=f"> *Generate 4 variations of the same prompt.*", inline=False)
            embed.add_field(name=f"{E_COMPARE} `{prefix}compare <style1> <style2> <prompt>`", value=f"> *Compare two styles side by side.*", inline=False)
            embed.add_field(name=f"{E_RATIOS} `{prefix}ratios`", value=f"> *List all aspect ratios.*", inline=False)
            embed.add_field(name=f"{E_IMGHELP} `{prefix}imghelp`", value=f"> *Show image generation help.*", inline=False)
            embed.add_field(name=f"{E_IMGSTATS} `{prefix}imgstats`", value=f"> *Show image generation statistics.*", inline=False)

            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ═══════════════════════════════════════════
        # 🎵 MUSIC
        # ═══════════════════════════════════════════
        if category == "music":
            embed = discord.Embed(
                title=f"{E_PLAY} Music Player Commands",
                description=(
                    f"*Full voice channel music player.*\n\n"
                    f"{E_GLOBE} **Source:** YouTube\n"
                    f"{E_CHECK} **Quality:** `192kbps`\n"
                    f"{E_QUEUE} **Queue:** `Unlimited`\n"
                    f"{E_VOLUME} **Volume:** `0-100%`\n"
                    f"{E_LOOP} **Loop:** `off/track/queue`\n\n"
                    f"{E_DIVIDER}\n"
                ),
                color=EMERALD,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="Music Module — 12 Commands", icon_url=avatar)

            embed.add_field(name=f"{E_JOIN} `{prefix}join`", value="Join voice channel\n`connect` `enter`", inline=True)
            embed.add_field(name=f"{E_LEAVE} `{prefix}leave`", value="Leave voice channel\n`disconnect` `quit`", inline=True)
            embed.add_field(name=f"{E_PLAY} `{prefix}play <song>`", value="Play/queue song\n`p` `sing` **3s cooldown**", inline=True)
            embed.add_field(name=f"{E_SKIP} `{prefix}skip`", value="Skip current song\n`s` `next`", inline=True)
            embed.add_field(name=f"{E_PAUSE} `{prefix}pause`", value="Pause playback\n`hold`", inline=True)
            embed.add_field(name=f"{E_RESUME} `{prefix}resume`", value="Resume playback\n`continue` `r` `unpause`", inline=True)
            embed.add_field(name=f"{E_QUEUE} `{prefix}queue`", value="Show queue with durations\n`q` `list`", inline=True)
            embed.add_field(name=f"{E_VOLUME} `{prefix}volume <0-100>`", value="Set volume level\n`vol` `v`", inline=True)
            embed.add_field(name=f"{E_NOWPLAYING} `{prefix}nowplaying`", value="Show current song\n`np` `playing`", inline=True)
            embed.add_field(name=f"{E_SHUFFLE} `{prefix}shuffle`", value="Shuffle the queue\n`mix`", inline=True)
            embed.add_field(name=f"{E_LOOP} `{prefix}loop [mode]`", value="Set loop mode\n`repeat`", inline=True)
            embed.add_field(name=f"{E_LYRICS} `{prefix}lyrics [song]`", value="Get song lyrics\n`lyric`", inline=True)

            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ═══════════════════════════════════════════
        # 🛡️ MODERATION
        # ═══════════════════════════════════════════
        if category == "moderation":
            embed = discord.Embed(
                title=f"{E_MOD} Moderation Commands",
                description=(
                    f"*AI-powered, context-aware moderation with 20+ protection features.*\n\n"
                    f"{E_BRAIN} **AI Detection:** Context analysis\n"
                    f"{E_SHIELD} **Protections:** Spam, raid, caps, emoji, mention, link\n"
                    f"{E_KEY} **Auto-actions:** Warn, mute, kick, ban\n\n"
                    f"{E_DIVIDER}\n"
                ),
                color=ORANGE_MOD,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="Moderation Module — 14 Commands", icon_url=avatar)

            embed.add_field(name=f"{E_SETRULES} `{prefix}setrules`", value="Learn rules from #rules channel\n**Perm:** Admin", inline=False)
            embed.add_field(name=f"{E_SETMODLOG} `{prefix}setmodlog [#channel]`", value="Set modlog channel\n**Perm:** Admin", inline=False)
            embed.add_field(name=f"{E_MODCONFIG} `{prefix}modconfig`", value="View moderation settings", inline=False)
            embed.add_field(name=f"{E_WARN} `{prefix}warn @user [reason]`", value="Warn a user\n**Perm:** Manage Msgs", inline=False)
            embed.add_field(name=f"{E_MUTE} `{prefix}mute @user [mins] [reason]`", value="Mute a user\n**Perm:** Manage Msgs", inline=False)
            embed.add_field(name=f"{E_UNMUTE} `{prefix}unmute @user`", value="Unmute a user", inline=False)
            embed.add_field(name=f"{E_KICK} `{prefix}kick @user [reason]`", value="Kick a user\n**Perm:** Kick", inline=False)
            embed.add_field(name=f"{E_BAN} `{prefix}ban @user [reason]`", value="Ban a user\n**Perm:** Ban", inline=False)
            embed.add_field(name=f"{E_WARNS} `{prefix}warns [@user]`", value="List warnings", inline=False)
            embed.add_field(name=f"{E_PURGE} `{prefix}purge <amount>`", value="Bulk delete messages\n**Perm:** Manage Msgs", inline=False)
            embed.add_field(name=f"{E_LOCKDOWN} `{prefix}lockdown`", value="Lock ALL channels\n**Perm:** Admin", inline=False)
            embed.add_field(name=f"{E_UNLOCKALL} `{prefix}unlockall`", value="Unlock ALL channels\n**Perm:** Admin", inline=False)
            embed.add_field(name=f"{E_SLOWMODEALL} `{prefix}slowmodeall <sec>`", value="Slowmode on ALL channels\n**Perm:** Admin", inline=False)
            embed.add_field(name=f"{E_MODHELP} `{prefix}modhelp`", value="Show moderation help", inline=False)

            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ═══════════════════════════════════════════
        # 🏗️ SERVER ARCHITECT
        # ═══════════════════════════════════════════
        if category == "architect":
            embed = discord.Embed(
                title=f"{E_ARCH} Server Architect & Manager",
                description=(
                    f"*Complete server management with 38+ commands.*\n\n"
                    f"{E_HAMMER} **Build:** 5 themes + custom templates\n"
                    f"{E_ROLE} **Roles:** Create, delete, rename, recolor, mass assign\n"
                    f"{E_CHANNEL} **Channels:** Create, delete, lock, slowmode, NSFW\n"
                    f"{E_CATEGORY} **Categories:** Create, delete, rename\n"
                    f"{E_EMOJI} **Emojis:** Add, list, delete\n"
                    f"{E_BACKUP} **Backup:** JSON structure backup\n\n"
                    f"{E_DIVIDER}\n"
                ),
                color=TEAL_ARCH,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="Server Architect — 38 Commands", icon_url=avatar)

            embed.add_field(name=f"{E_ARCH} `{prefix}architect <theme>`", value="Build server: yazilim, oyun, topluluk, music, sanat\n**Perm:** Admin • **5 min cooldown**", inline=False)
            embed.add_field(name=f"{E_CUSTOMTEMP} `{prefix}customtemplate`", value="Create custom template via DM (JSON)\n**Perm:** Admin", inline=False)

            embed.add_field(name="── Role Management ──", value="\u200b", inline=False)
            embed.add_field(name=f"{E_ADDROLE} `{prefix}createrole <name> [color]`", value="Create role", inline=False)
            embed.add_field(name=f"{E_DELROLE} `{prefix}deleterole @role`", value="Delete role", inline=False)
            embed.add_field(name=f"{E_RENAMEROLE} `{prefix}renamerole @role <new>`", value="Rename role", inline=False)
            embed.add_field(name=f"{E_COLORROLE} `{prefix}colorrole @role <color>`", value="Change role color", inline=False)
            embed.add_field(name=f"{E_MASSROLE} `{prefix}massrole @role`", value="Assign role to ALL members", inline=False)
            embed.add_field(name=f"{E_ROLEINFO} `{prefix}roleinfo @role`", value="Role information", inline=False)

            embed.add_field(name="── Channel Management ──", value="\u200b", inline=False)
            embed.add_field(name=f"{E_CREATECH} `{prefix}createchannel <type> <name>`", value="Create channel (text/voice)", inline=False)
            embed.add_field(name=f"{E_DELCH} `{prefix}deletechannel #channel`", value="Delete channel", inline=False)
            embed.add_field(name=f"{E_RENAMECH} `{prefix}renamechannel #channel <new>`", value="Rename channel", inline=False)
            embed.add_field(name=f"{E_TOPIC} `{prefix}topic #channel <topic>`", value="Set channel topic", inline=False)
            embed.add_field(name=f"{E_LOCK_CH} `{prefix}lock [#channel]`", value="Lock channel", inline=False)
            embed.add_field(name=f"{E_UNLOCK_CH} `{prefix}unlock [#channel]`", value="Unlock channel", inline=False)
            embed.add_field(name=f"{E_SLOWMODE} `{prefix}slowmode <sec> [#channel]`", value="Set slowmode", inline=False)
            embed.add_field(name=f"{E_NSFW} `{prefix}nsfw [#channel]`", value="Toggle NSFW", inline=False)
            embed.add_field(name=f"{E_CLONE} `{prefix}clone #channel [new]`", value="Clone channel", inline=False)
            embed.add_field(name=f"{E_MOVE} `{prefix}move #channel <category>`", value="Move channel", inline=False)
            embed.add_field(name=f"{E_CHANNELINFO} `{prefix}channelinfo #channel`", value="Channel information", inline=False)
            embed.add_field(name=f"{E_DUPLICATE} `{prefix}duplicate #channel`", value="Duplicate channel", inline=False)

            embed.add_field(name="── Category Management ──", value="\u200b", inline=False)
            embed.add_field(name=f"{E_CREATECAT} `{prefix}createcategory <name>`", value="Create category", inline=False)
            embed.add_field(name=f"{E_DELCAT} `{prefix}deletecategory <cat>`", value="Delete category", inline=False)
            embed.add_field(name=f"{E_RENAMECAT} `{prefix}renamecategory <cat> <new>`", value="Rename category", inline=False)

            embed.add_field(name="── Server Management ──", value="\u200b", inline=False)
            embed.add_field(name=f"{E_SERVERNAME} `{prefix}servername <name>`", value="Rename server", inline=False)
            embed.add_field(name=f"{E_SERVERINFO} `{prefix}serverinfo`", value="Server information", inline=False)

            embed.add_field(name="── Emoji Management ──", value="\u200b", inline=False)
            embed.add_field(name=f"{E_ADDEMOJI} `{prefix}addemoji <name> <url>`", value="Add emoji", inline=False)
            embed.add_field(name=f"{E_LISTEMOJI} `{prefix}listemoji`", value="List emojis", inline=False)
            embed.add_field(name=f"{E_DELEMOJI} `{prefix}deleteemoji :emoji:`", value="Delete emoji", inline=False)

            embed.add_field(name="── Automation ──", value="\u200b", inline=False)
            embed.add_field(name=f"{E_INVITECREATE} `{prefix}invitecreate [uses] [hours]`", value="Create invite link", inline=False)
            embed.add_field(name=f"{E_AUTO_ROLE} `{prefix}autorole @role`", value="Auto-role for new members", inline=False)
            embed.add_field(name=f"{E_WELCOME_MSG} `{prefix}welcome #channel [msg]`", value="Welcome message", inline=False)

            embed.add_field(name="── Advanced ──", value="\u200b", inline=False)
            embed.add_field(name=f"{E_PERM_TEMPLATE} `{prefix}permtemplate <template>`", value="Apply permission template", inline=False)
            embed.add_field(name=f"{E_CLEAR_ALL} `{prefix}clearall`", value="Delete ALL channels and roles", inline=False)
            embed.add_field(name=f"{E_DELALLCH} `{prefix}deleteallchannels`", value="Delete ALL channels", inline=False)
            embed.add_field(name=f"{E_DELALLROLES} `{prefix}deleteallroles`", value="Delete ALL roles", inline=False)
            embed.add_field(name=f"{E_BACKUP_DB} `{prefix}backup`", value="Backup server to DM (JSON)", inline=False)
            embed.add_field(name=f"{E_AUDIT_LOG} `{prefix}auditlog`", value="View recent actions", inline=False)
            embed.add_field(name=f"{E_ARCHHELP} `{prefix}archhelp`", value="Show architect help", inline=False)

            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ═══════════════════════════════════════════
        # 🔒 OSINT
        # ═══════════════════════════════════════════
        if category == "osint":
            embed = discord.Embed(
                title=f"{E_LOCK} OSINT Tools (DM Only)",
                description=(
                    f"*Intelligence gathering tools for security research.*\n\n"
                    f"{E_LOCK} **Privacy:** All queries private\n"
                    f"{E_FREE} **APIs:** Free, no keys required\n"
                    f"{E_WARN} **Access:** DM only\n\n"
                    f"{E_DIVIDER}\n"
                ),
                color=MIDNIGHT,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="OSINT Module — 10 Commands", icon_url=avatar)

            embed.add_field(name=f"{E_IP} `{prefix}ip <address>`", value="IP lookup: country, ISP, VPN detection\n`iplookup` `ipara` `iptrace` `ipcheck`", inline=False)
            embed.add_field(name=f"{E_DOMAIN} `{prefix}domain <domain>`", value="WHOIS + DNS A/MX records\n`alanadi` `whois` `domaininfo`", inline=False)
            embed.add_field(name=f"{E_EMAIL} `{prefix}email <email>`", value="Breach check (k-anonymity)\n`mail` `breach` `pwned` `emailcheck`", inline=False)
            embed.add_field(name=f"{E_PHONE} `{prefix}phone <number>`", value="Phone lookup\n`tel` `phonecheck` `numara` `telefon`", inline=False)
            embed.add_field(name=f"{E_URLSCAN} `{prefix}urlscan <url>`", value="URL security scan\n`urlcheck` `scanurl` `linkcheck`", inline=False)
            embed.add_field(name=f"{E_USERNAME} `{prefix}username <name>`", value="Username search across platforms\n`user` `kullanici` `social`", inline=False)
            embed.add_field(name=f"{E_HASH} `{prefix}hash <hash>`", value="Hash type detection\n`hashtype` `hashcheck`", inline=False)
            embed.add_field(name=f"{E_PASSWORD} `{prefix}password <password>`", value="Password strength analysis\n`sifre` `passcheck`", inline=False)
            embed.add_field(name=f"{E_DNS} `{prefix}dns <domain>`", value="DNS records lookup\n`dnslookup` `dnsrecords`", inline=False)
            embed.add_field(name=f"{E_OSINT} `{prefix}osint`", value="OSINT help menu\n`osinthelp` `stalk` `investigate`", inline=False)

            embed.set_footer(text=f"{E_CROWN} {BOT.name} OSINT • DM only • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ═══════════════════════════════════════════
        # ⚙️ UTILITY
        # ═══════════════════════════════════════════
        if category == "utility":
            embed = discord.Embed(
                title=f"{E_GEAR} Utility Commands",
                description=f"*System utilities.*\n\n{E_DIVIDER}",
                color=STEEL,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="Utility Module — 6 Commands", icon_url=avatar)

            embed.add_field(name=f"{E_HELP} `{prefix}help [category]`", value="Show this menu\n`h` `commands` `yardim` `yardım` `cmd` `menu`", inline=False)
            embed.add_field(name=f"{E_PING} `{prefix}ping`", value="Bot latency", inline=False)
            embed.add_field(name=f"{E_STATS} `{prefix}stats`", value="Servers, users, commands\n`istatistik` `botinfo` `status`", inline=False)
            embed.add_field(name=f"{E_INFO} `{prefix}info`", value="Bot info and credits\n`about` `bilgi`", inline=False)
            embed.add_field(name=f"{E_INVITE} `{prefix}invite`", value="Invite link\n`davet` `add`", inline=False)
            embed.add_field(name=f"{E_AITEST} `{prefix}aitest`", value="Test AI connection", inline=False)

            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ── SEARCH (backward compat) ──
        if category == "search":
            embed = discord.Embed(
                title=f"{E_SEARCH} Research Commands",
                description=f"*Web search, YouTube summaries, documents.*\n\n{E_DIVIDER}",
                color=AMBER,
                timestamp=datetime.utcnow()
            )
            embed.set_author(name="Research Module — 3 Commands", icon_url=avatar)
            embed.add_field(name=f"{E_SEARCH} `{prefix}search <query>`", value="Web search with AI synthesis", inline=False)
            embed.add_field(name=f"{E_SUMMARIZE} `{prefix}summarize <url>`", value="YouTube summary", inline=False)
            embed.add_field(name=f"{E_DOCUMENT} `{prefix}document <type> <topic>`", value="Generate DOCX", inline=False)
            embed.add_field(name=f"{E_FILE} File Analysis", value="Send PDF/DOCX/TXT in DM or mention", inline=False)
            embed.set_footer(text=f"{E_CROWN} {BOT.name} • {prefix}help for all categories", icon_url=avatar)
            await ctx.send(embed=embed)
            return

        # ── INVALID ──
        embed = discord.Embed(
            title=f"{E_CROSS} Unknown Category",
            description=(
                f"`{category}` is not a valid category.\n\n"
                f"**Available categories:**\n"
                f"`ai` • `search` • `media` • `music` • `moderation` • `architect` • `osint` • `utility` • `all`\n\n"
                f"Use `{prefix}help` for the main menu."
            ),
            color=CRIMSON
        )
        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # STATS COMMAND
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="stats", aliases=["istatistik", "botinfo", "status"])
    async def show_stats(self, ctx):
        """📊 Detailed bot statistics."""
        servers = len(self.bot.guilds)
        users = sum(g.member_count for g in self.bot.guilds)
        ping = round(self.bot.latency * 1000)
        cmds = len(self.bot.commands)
        cogs_count = len(self.bot.cogs)

        embed = discord.Embed(
            title=f"{E_STATS} System Statistics",
            description=f"*Real-time performance metrics.*\n\n{E_DIVIDER}",
            color=BLURPLE,
            timestamp=datetime.utcnow()
        )
        if self.bot.user.avatar:
            embed.set_thumbnail(url=self.bot.user.avatar.url)

        embed.add_field(name=f"{E_SERVER} Servers", value=f"```{servers}```", inline=True)
        embed.add_field(name=f"{E_USERS} Users", value=f"```{users:,}```", inline=True)
        embed.add_field(name=f"{E_LATENCY} Latency", value=f"```{ping}ms```", inline=True)
        embed.add_field(name=f"{E_PREFIX} Prefix", value="```!```", inline=True)
        embed.add_field(name=f"{E_COMMANDS} Commands", value=f"```{cmds}```", inline=True)
        embed.add_field(name=f"{E_MODULES} Modules", value=f"```{cogs_count}```", inline=True)

        cog_list = "\n".join([f"{E_CHECK} **{cog}**" for cog in self.bot.cogs.keys()])
        embed.add_field(name=f"{E_PACKAGE} Active Modules", value=cog_list, inline=False)

        embed.set_footer(text=f"{E_CROWN} {self.bot.user.name} v2.0 • Groq + NVIDIA", icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # INFO COMMAND
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="info", aliases=["about", "bilgi"])
    async def show_info(self, ctx):
        """ℹ️ About MimarBot."""
        embed = discord.Embed(
            title=f"{E_INFO} About MimarBot",
            description=(
                f"### {E_CROWN} The Ultimate AI Assistant for Discord\n"
                f"*Built for those who demand the absolute best.*\n\n"
                f"{E_DIVIDER}\n"
                f"### {E_STAR} Core Features\n\n"
                f"{E_AI} **AI Chat** — Memory, games, intelligent personality\n"
                f"{E_CODE} **Code Gen** — Any language, production-ready\n"
                f"{E_SEARCH} **Web Search** — DuckDuckGo + AI synthesis\n"
                f"{E_SUMMARIZE} **YouTube** — Video transcript summaries\n"
                f"{E_IMAGINE} **Images** — SDXL + Pollinations (uncensored)\n"
                f"{E_PLAY} **Music** — Voice channel player (12 commands)\n"
                f"{E_MOD} **Moderation** — AI context-aware (14 commands)\n"
                f"{E_ARCH} **Architect** — Server management (38 commands)\n"
                f"{E_LOCK} **OSINT** — IP, domain, email, phone (10 commands)\n"
                f"{E_DOCUMENT} **Documents** — Professional DOCX generation\n"
                f"{E_FILE} **Files** — PDF, DOCX, TXT analysis\n\n"
                f"{E_DIVIDER}\n"
                f"### {E_GEAR} Tech Stack\n\n"
                f"🐍 Python 3.11+ • 🔌 discord.py 2.3\n"
                f"🧠 Groq (Llama 3.1) • 🎨 NVIDIA (SDXL)\n"
                f"🔍 DuckDuckGo • 📄 python-docx\n"
                f"🎵 yt-dlp + FFmpeg\n\n"
                f"**Version:** `2.0`\n"
                f"**License:** Open Source"
            ),
            color=BLURPLE,
            timestamp=datetime.utcnow()
        )
        if self.bot.user.avatar:
            embed.set_thumbnail(url=self.bot.user.avatar.url)
        embed.set_footer(text=f"{E_CROWN} {self.bot.user.name} • The Digital Force of Nature", icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # INVITE COMMAND
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="invite", aliases=["davet", "add"])
    async def invite_bot(self, ctx):
        """🔗 Get the bot invite link."""
        invite_url = discord.utils.oauth_url(
            self.bot.user.id,
            permissions=discord.Permissions(administrator=True),
            scopes=["bot", "applications.commands"]
        )

        embed = discord.Embed(
            title=f"{E_INVITE} Invite MimarBot",
            description=(
                f"### {E_ROCKET} Bring the power to your community!\n\n"
                f"**[{E_LINK} Click Here to Invite]({invite_url})**\n\n"
                f"{E_DIVIDER}\n"
                f"**Required:** `Administrator`\n"
                f"*Full access needed for all {len(self.bot.commands)} commands.*\n\n"
                f"Once added, type `!help` to get started! {E_ROCKET}"
            ),
            color=BLURPLE
        )
        if self.bot.user.avatar:
            embed.set_thumbnail(url=self.bot.user.avatar.url)
        embed.set_footer(text=f"{E_CROWN} {self.bot.user.name} • Join {len(self.bot.guilds)} servers!", icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        await ctx.send(embed=embed)


# ═══════════════════════════════════════════════════════════════════════
# COG SETUP
# ═══════════════════════════════════════════════════════════════════════
async def setup(bot):
    """Sets up the HelpMenu cog."""
    bot.remove_command("help")
    await bot.add_cog(HelpMenu(bot))