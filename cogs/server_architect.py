# cogs/server_architect.py — ULTIMATE SERVER ARCHITECT & MANAGER
# ═══════════════════════════════════════════════════════════════════════════════
# ENGINEERING MASTERPIECE
# 30+ Commands • 5 Theme Templates • Custom Template Builder
# Role Management • Channel Management • Category Management
# Server Management • Emoji Management • Invite Management
# Auto-Role • Welcome System • Mass Role Assignment
# Bulk Operations • Permission Templates • Audit Logging
# Backup & Restore • DOCX Report Generation • Bot Recommendations
# ═══════════════════════════════════════════════════════════════════════════════

import discord
from discord.ext import commands
from utils.file_handler import write_docx
from datetime import datetime
from collections import defaultdict
import asyncio
import json
import os
import logging
import aiohttp

logger = logging.getLogger("MimarBot.Architect")

class ServerArchitect(commands.Cog):
    """🏗️ Enterprise-grade server architect & manager. Controls EVERYTHING."""

    def __init__(self, bot):
        self.bot = bot
        self.custom_templates = {}      # guild_id: {template_name: template_data}
        self.autorole_settings = {}     # guild_id: role_id
        self.welcome_settings = {}      # guild_id: {channel_id, message_template}
        self.audit_logs = defaultdict(list)  # guild_id: [(timestamp, action, details)]
        self.permission_templates = {}  # guild_id: {template_name: permission_overwrites}

    # ═══════════════════════════════════════════════════════════════════
    # THEME TEMPLATES — 5 HAZIR TEMA
    # ═══════════════════════════════════════════════════════════════════

    THEMES = {
        "yazilim": {
            "name": "💻 Software & Technology",
            "description": "Software development, coding, tech discussions",
            "categories": [
                {
                    "name": "📢 ANNOUNCEMENTS",
                    "channels": [
                        {"name": "📣-announcements", "type": "text", "topic": "Official announcements and news"},
                        {"name": "📌-rules", "type": "text", "topic": "Server rules - READ FIRST"},
                        {"name": "🎯-goals", "type": "text", "topic": "Project goals and milestones"},
                        {"name": "🔔-updates", "type": "text", "topic": "Bot updates and changelog"},
                    ]
                },
                {
                    "name": "💬 GENERAL CHAT",
                    "channels": [
                        {"name": "💬-general-chat", "type": "text", "topic": "General chat, introduce yourself"},
                        {"name": "😂-memes", "type": "text", "topic": "Share memes and funny content"},
                        {"name": "🎮-gaming-chat", "type": "text", "topic": "Gaming discussions"},
                        {"name": "📷-media", "type": "text", "topic": "Share photos, videos, art"},
                        {"name": "🤖-bot-commands", "type": "text", "topic": "Bot commands - use !help"},
                    ]
                },
                {
                    "name": "💻 DEVELOPMENT",
                    "channels": [
                        {"name": "🐍-python", "type": "text", "topic": "Python programming discussions"},
                        {"name": "📜-javascript", "type": "text", "topic": "JavaScript, TypeScript, Node.js"},
                        {"name": "☕-java", "type": "text", "topic": "Java programming"},
                        {"name": "💾-cpp", "type": "text", "topic": "C++ programming"},
                        {"name": "🌐-web-dev", "type": "text", "topic": "HTML, CSS, frontend development"},
                        {"name": "📱-mobile-dev", "type": "text", "topic": "Mobile app development"},
                        {"name": "🛡️-cybersecurity", "type": "text", "topic": "Security, ethical hacking, CTF"},
                        {"name": "🤖-ai-ml", "type": "text", "topic": "Artificial Intelligence, Machine Learning"},
                        {"name": "📚-resources", "type": "text", "topic": "Learning resources, tutorials, docs"},
                    ]
                },
                {
                    "name": "🎙️ VOICE CHANNELS",
                    "channels": [
                        {"name": "🎙️ General Voice", "type": "voice"},
                        {"name": "💻 Coding Room", "type": "voice"},
                        {"name": "🎮 Gaming", "type": "voice"},
                        {"name": "🎵 Music", "type": "voice"},
                        {"name": "🔒 Private Room", "type": "voice"},
                    ]
                },
                {
                    "name": "🛠️ MANAGEMENT",
                    "channels": [
                        {"name": "🛡️-mod-log", "type": "text", "topic": "Moderation logs"},
                        {"name": "📊-statistics", "type": "text", "topic": "Server statistics"},
                        {"name": "🎫-support", "type": "text", "topic": "Support tickets"},
                        {"name": "🔒-admin-only", "type": "text", "topic": "Admin only"},
                    ]
                }
            ],
            "roles": [
                {"name": "👑 Founder", "color": "gold", "hoist": True},
                {"name": "🛡️ Admin", "color": "red", "hoist": True},
                {"name": "🔨 Moderator", "color": "blue", "hoist": True},
                {"name": "💻 Developer", "color": "green", "hoist": True},
                {"name": "🎨 Designer", "color": "purple", "hoist": True},
                {"name": "👤 Member", "color": "default", "hoist": False},
            ]
        },
        "oyun": {
            "name": "🎮 Gaming & E-Sports",
            "description": "Gaming community, e-sports, tournaments",
            "categories": [
                {
                    "name": "📢 ANNOUNCEMENTS",
                    "channels": [
                        {"name": "📣-announcements", "type": "text", "topic": "Official announcements"},
                        {"name": "📌-rules", "type": "text", "topic": "Server rules"},
                        {"name": "🏆-tournaments", "type": "text", "topic": "Tournament announcements and results"},
                    ]
                },
                {
                    "name": "💬 GENERAL",
                    "channels": [
                        {"name": "💬-general-chat", "type": "text", "topic": "General chat"},
                        {"name": "🎮-gaming-chat", "type": "text", "topic": "Gaming discussions"},
                        {"name": "😂-memes", "type": "text", "topic": "Memes and fun"},
                        {"name": "📸-screenshots", "type": "text", "topic": "Screenshots and clips"},
                        {"name": "🤖-bot-commands", "type": "text", "topic": "Bot commands"},
                    ]
                },
                {
                    "name": "🎮 GAMES",
                    "channels": [
                        {"name": "🎯-valorant", "type": "text", "topic": "Valorant discussions"},
                        {"name": "🔫-cs2", "type": "text", "topic": "CS2 discussions"},
                        {"name": "🏰-minecraft", "type": "text", "topic": "Minecraft discussions"},
                        {"name": "🚗-gta-v", "type": "text", "topic": "GTA V discussions"},
                        {"name": "⚽-fifa", "type": "text", "topic": "FIFA / EA FC discussions"},
                        {"name": "🎯-pubg", "type": "text", "topic": "PUBG discussions"},
                        {"name": "🏎️-racing", "type": "text", "topic": "Racing games"},
                    ]
                },
                {
                    "name": "🎙️ TEAM VOICE",
                    "channels": [
                        {"name": "🎙️ General Voice", "type": "voice"},
                        {"name": "🔴 Red Team", "type": "voice"},
                        {"name": "🔵 Blue Team", "type": "voice"},
                        {"name": "🏆 Tournament", "type": "voice"},
                    ]
                },
                {
                    "name": "🛠️ MANAGEMENT",
                    "channels": [
                        {"name": "🛡️-mod-log", "type": "text", "topic": "Moderation logs"},
                        {"name": "🎫-support", "type": "text", "topic": "Support"},
                        {"name": "📋-applications", "type": "text", "topic": "Applications"},
                    ]
                }
            ],
            "roles": [
                {"name": "👑 Founder", "color": "gold", "hoist": True},
                {"name": "🛡️ Admin", "color": "red", "hoist": True},
                {"name": "🎮 E-Sports Player", "color": "green", "hoist": True},
                {"name": "🏆 Team Captain", "color": "blue", "hoist": True},
                {"name": "👤 Gamer", "color": "default", "hoist": False},
            ]
        },
        "topluluk": {
            "name": "🌍 Community & Social",
            "description": "Community server for socializing and networking",
            "categories": [
                {
                    "name": "📢 ANNOUNCEMENTS",
                    "channels": [
                        {"name": "📣-announcements", "type": "text", "topic": "Announcements"},
                        {"name": "📌-rules", "type": "text", "topic": "Rules"},
                        {"name": "🎉-events", "type": "text", "topic": "Events and meetups"},
                    ]
                },
                {
                    "name": "💬 GENERAL",
                    "channels": [
                        {"name": "💬-general", "type": "text", "topic": "General chat"},
                        {"name": "👋-introductions", "type": "text", "topic": "Introduce yourself"},
                        {"name": "📷-photography", "type": "text", "topic": "Photography"},
                        {"name": "🎵-music-recs", "type": "text", "topic": "Music recommendations"},
                        {"name": "📚-books", "type": "text", "topic": "Book discussions"},
                        {"name": "🎬-movies-tv", "type": "text", "topic": "Movies and series"},
                        {"name": "🍔-food", "type": "text", "topic": "Food and recipes"},
                    ]
                },
                {
                    "name": "🎙️ VOICE",
                    "channels": [
                        {"name": "🎙️ General Voice", "type": "voice"},
                        {"name": "🎵 Music", "type": "voice"},
                        {"name": "🗣️ Chat", "type": "voice"},
                        {"name": "🔒 Private", "type": "voice"},
                    ]
                },
                {
                    "name": "🛠️ MANAGEMENT",
                    "channels": [
                        {"name": "🛡️-mod-log", "type": "text", "topic": "Moderation"},
                        {"name": "💬-suggestions", "type": "text", "topic": "Suggestions"},
                        {"name": "📋-polls", "type": "text", "topic": "Polls"},
                    ]
                }
            ],
            "roles": [
                {"name": "👑 Founder", "color": "gold", "hoist": True},
                {"name": "🛡️ Moderator", "color": "red", "hoist": True},
                {"name": "⭐ VIP", "color": "gold", "hoist": True},
                {"name": "👤 Member", "color": "default", "hoist": False},
            ]
        },
        "music": {
            "name": "🎵 Music & Art",
            "description": "Music sharing, art, creative community",
            "categories": [
                {
                    "name": "📢 ANNOUNCEMENTS",
                    "channels": [
                        {"name": "📣-announcements", "type": "text", "topic": "Announcements"},
                        {"name": "📌-rules", "type": "text", "topic": "Rules"},
                    ]
                },
                {
                    "name": "💬 GENERAL",
                    "channels": [
                        {"name": "💬-general", "type": "text", "topic": "General chat"},
                        {"name": "🎵-music-share", "type": "text", "topic": "Share your music"},
                        {"name": "🎨-art-share", "type": "text", "topic": "Art sharing"},
                        {"name": "🎸-instruments", "type": "text", "topic": "Instrument discussions"},
                        {"name": "📝-lyrics", "type": "text", "topic": "Lyrics writing"},
                        {"name": "🎧-producer", "type": "text", "topic": "Music production"},
                    ]
                },
                {
                    "name": "🎙️ VOICE & MUSIC",
                    "channels": [
                        {"name": "🎵 Music Room", "type": "voice"},
                        {"name": "🎤 Karaoke", "type": "voice"},
                        {"name": "🎸 Live Performance", "type": "voice"},
                        {"name": "🎧 Producer Room", "type": "voice"},
                    ]
                },
                {
                    "name": "🛠️ MANAGEMENT",
                    "channels": [
                        {"name": "🛡️-mod-log", "type": "text", "topic": "Moderation"},
                        {"name": "🎫-support", "type": "text", "topic": "Support"},
                    ]
                }
            ],
            "roles": [
                {"name": "👑 Founder", "color": "gold", "hoist": True},
                {"name": "🎵 DJ", "color": "purple", "hoist": True},
                {"name": "🎸 Musician", "color": "green", "hoist": True},
                {"name": "🎧 Producer", "color": "blue", "hoist": False},
                {"name": "🎤 Vocalist", "color": "orange", "hoist": False},
                {"name": "👤 Member", "color": "default", "hoist": False},
            ]
        },
        "sanat": {
            "name": "🎨 Art & Creative",
            "description": "Art, design, creative community",
            "categories": [
                {
                    "name": "📢 ANNOUNCEMENTS",
                    "channels": [
                        {"name": "📣-announcements", "type": "text", "topic": "Announcements"},
                        {"name": "📌-rules", "type": "text", "topic": "Rules"},
                    ]
                },
                {
                    "name": "💬 GENERAL",
                    "channels": [
                        {"name": "💬-general", "type": "text", "topic": "General chat"},
                        {"name": "🎨-digital-art", "type": "text", "topic": "Digital art"},
                        {"name": "🖌️-painting", "type": "text", "topic": "Traditional painting"},
                        {"name": "📷-photography", "type": "text", "topic": "Photography"},
                        {"name": "✏️-sketching", "type": "text", "topic": "Sketching"},
                        {"name": "🎭-design", "type": "text", "topic": "Design"},
                    ]
                },
                {
                    "name": "🎙️ VOICE",
                    "channels": [
                        {"name": "🎙️ General Voice", "type": "voice"},
                        {"name": "🎨 Art Chat", "type": "voice"},
                    ]
                },
                {
                    "name": "🛠️ MANAGEMENT",
                    "channels": [
                        {"name": "🛡️-mod-log", "type": "text", "topic": "Moderation"},
                        {"name": "💬-critique", "type": "text", "topic": "Art criticism"},
                    ]
                }
            ],
            "roles": [
                {"name": "👑 Founder", "color": "gold", "hoist": True},
                {"name": "🎨 Artist", "color": "purple", "hoist": True},
                {"name": "📷 Photographer", "color": "teal", "hoist": True},
                {"name": "✏️ Sketch Artist", "color": "blue", "hoist": False},
                {"name": "👤 Member", "color": "default", "hoist": False},
            ]
        }
    }

    # ═══════════════════════════════════════════════════════════════════
    # AUDIT LOGGING HELPER
    # ═══════════════════════════════════════════════════════════════════
    def _log_audit(self, guild_id: int, action: str, details: str):
        """Adds an entry to the audit log."""
        self.audit_logs[guild_id].append({
            "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "details": details
        })
        # Keep last 100 entries
        if len(self.audit_logs[guild_id]) > 100:
            self.audit_logs[guild_id] = self.audit_logs[guild_id][-100:]

    # ═══════════════════════════════════════════════════════════════════
    # MAIN ARCHITECT — KOMPLE SUNUCU KUR
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="architect", aliases=["build", "server", "kur"])
    @commands.has_permissions(administrator=True)
    @commands.cooldown(1, 300, commands.BucketType.guild)
    async def architect_server(self, ctx, theme: str = None):
        """🏗️ Build the entire server from scratch with one command."""
        if not theme:
            await self._show_themes(ctx)
            return

        theme = theme.lower()

        # Check if custom template
        if theme == "custom":
            if ctx.guild.id not in self.custom_templates:
                await ctx.send("❌ No custom templates found.\nUse `!customtemplate` to create one first.")
                return
            custom_names = list(self.custom_templates[ctx.guild.id].keys())
            await ctx.send(f"📋 Available custom templates: {', '.join(custom_names)}\nUsage: `!architect custom <template_name>`")
            return

        # Check if custom template with name
        if theme.startswith("custom "):
            template_name = theme[7:].strip().lower()
            if ctx.guild.id in self.custom_templates and template_name in self.custom_templates[ctx.guild.id]:
                theme_data = self.custom_templates[ctx.guild.id][template_name]
                theme_name = template_name
            else:
                await ctx.send(f"❌ Custom template `{template_name}` not found.")
                return
        else:
            if theme not in self.THEMES:
                await self._show_themes(ctx, error=f"❌ `{theme}` is not a valid theme.")
                return
            theme_data = self.THEMES[theme]
            theme_name = theme

        # Confirmation
        confirm_msg = await ctx.send(
            f"⚠️ **CONFIRMATION REQUIRED**\n\n"
            f"This will reorganize the ENTIRE server according to the `{theme_name}` theme.\n\n"
            f"**Actions:**\n"
            f"• Create categories and channels\n"
            f"• Create roles with colors\n"
            f"• Set channel topics\n"
            f"• Generate DOCX report\n\n"
            f"React ✅ to confirm, ❌ to cancel."
        )
        await confirm_msg.add_reaction("✅")
        await confirm_msg.add_reaction("❌")

        def check(reaction, user):
            return user == ctx.author and str(reaction.emoji) in ["✅", "❌"] and reaction.message.id == confirm_msg.id

        try:
            reaction, user = await self.bot.wait_for("reaction_add", timeout=60.0, check=check)
            if str(reaction.emoji) == "❌":
                await confirm_msg.edit(content="❌ Server build cancelled.", embed=None)
                return
        except asyncio.TimeoutError:
            await confirm_msg.edit(content="⏳ Timed out. Server build cancelled.", embed=None)
            return

        await confirm_msg.delete()

        async with ctx.typing():
            status_msg = await ctx.send("🏗️ **Building server...**\nThis may take a few minutes.")

            try:
                report = await self._build_server(ctx.guild, theme_data, theme_name)
                self._log_audit(ctx.guild.id, "SERVER_BUILD", f"Theme: {theme_name}, Categories: {report['categories']}, Channels: {report['channels']}, Roles: {report['roles']}")

                embed = discord.Embed(
                    title="✅ Server Built Successfully!",
                    description=(
                        f"**Theme:** {theme_data.get('name', theme_name)}\n"
                        f"**Categories Created:** `{report['categories']}`\n"
                        f"**Channels Created:** `{report['channels']}`\n"
                        f"**Roles Created:** `{report['roles']}`\n\n"
                        f"Server is now fully organized!"
                    ),
                    color=discord.Color.green()
                )
                await status_msg.delete()
                await ctx.send(embed=embed)
                await self._generate_report(ctx, theme_data, report, theme_name)

            except Exception as e:
                logger.error(f"Server build error: {e}")
                await status_msg.edit(content=f"❌ Build failed: {str(e)}", embed=None)

    # ═══════════════════════════════════════════════════════════════════
    # CUSTOM TEMPLATE BUILDER
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="customtemplate", aliases=["customtheme", "mytemplate", "template"])
    @commands.has_permissions(administrator=True)
    async def custom_template(self, ctx):
        """🎨 Create a custom server template via DM."""
        await ctx.author.send(
            "🎨 **Custom Template Builder**\n\n"
            "I'll help you create a custom server template.\n"
            "Send me a JSON object in this format:\n\n"
            "```json\n"
            "{\n"
            '  "name": "My Custom Theme",\n'
            '  "categories": [\n'
            '    {\n'
            '      "name": "Category Name",\n'
            '      "channels": [\n'
            '        {"name": "channel-name", "type": "text", "topic": "Channel topic"},\n'
            '        {"name": "Voice Channel", "type": "voice"}\n'
            '      ]\n'
            '    }\n'
            '  ],\n'
            '  "roles": [\n'
            '    {"name": "Role Name", "color": "blue", "hoist": true}\n'
            '  ]\n'
            '}\n'
            "```\n\n"
            "**Available colors:** `default` `gold` `red` `blue` `green` `purple` `orange` `teal` `magenta`\n"
            "**Channel types:** `text` `voice`\n"
            "**hoist:** `true` or `false`"
        )

        def check(m):
            return m.author == ctx.author and isinstance(m.channel, discord.DMChannel)

        try:
            msg = await self.bot.wait_for("message", timeout=300.0, check=check)
            content = msg.content

            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            template = json.loads(content.strip())

            if "name" not in template or "categories" not in template:
                await ctx.author.send("❌ Invalid template. Must have `name` and `categories` fields.")
                return

            if ctx.guild.id not in self.custom_templates:
                self.custom_templates[ctx.guild.id] = {}

            template_key = template["name"].lower().replace(" ", "_")
            self.custom_templates[ctx.guild.id][template_key] = template
            self._log_audit(ctx.guild.id, "CUSTOM_TEMPLATE_CREATED", f"Template: {template['name']}")

            await ctx.author.send(
                f"✅ Custom template `{template['name']}` saved!\n\n"
                f"To apply it, use:\n"
                f"`!architect custom {template_key}`"
            )

        except json.JSONDecodeError:
            await ctx.author.send("❌ Invalid JSON format. Please check your syntax.")
        except asyncio.TimeoutError:
            await ctx.author.send("⏳ Timed out. Custom template creation cancelled.")
        except Exception as e:
            await ctx.author.send(f"❌ Error: {str(e)}")

    # ═══════════════════════════════════════════════════════════════════
    # ROLE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="createrole", aliases=["rolecreate", "addrole"])
    @commands.has_permissions(manage_roles=True)
    async def create_role(self, ctx, name: str, color: str = "default", hoist: str = "false"):
        """🎭 Create a role. Colors: default, gold, red, blue, green, purple, orange, teal, magenta."""
        try:
            color_map = {
                "default": discord.Color.default(), "gold": discord.Color.gold(),
                "red": discord.Color.red(), "blue": discord.Color.blue(),
                "green": discord.Color.green(), "purple": discord.Color.purple(),
                "orange": discord.Color.orange(), "teal": discord.Color.teal(),
                "magenta": discord.Color.magenta()
            }
            role_color = color_map.get(color.lower(), discord.Color.default())
            is_hoist = hoist.lower() in ["true", "yes", "1"]

            role = await ctx.guild.create_role(name=name, color=role_color, hoist=is_hoist, reason=f"Created by {ctx.author.name}")
            self._log_audit(ctx.guild.id, "ROLE_CREATED", f"Role: {name}")

            embed = discord.Embed(
                title="✅ Role Created",
                description=f"**Name:** {role.mention}\n**Color:** `{color.upper()}`\n**Hoisted:** `{is_hoist}`",
                color=role_color if color.lower() != "default" else discord.Color.green()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            await ctx.send(f"❌ Error: {str(e)}")

    @commands.command(name="deleterole", aliases=["roledelete", "removerole"])
    @commands.has_permissions(manage_roles=True)
    async def delete_role(self, ctx, role: discord.Role):
        """🗑️ Delete a role."""
        name = role.name
        await role.delete(reason=f"Deleted by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "ROLE_DELETED", f"Role: {name}")
        await ctx.send(f"🗑️ Role `{name}` deleted.")

    @commands.command(name="renamerole", aliases=["rolerename"])
    @commands.has_permissions(manage_roles=True)
    async def rename_role(self, ctx, role: discord.Role, *, new_name: str):
        """✏️ Rename a role."""
        old_name = role.name
        await role.edit(name=new_name, reason=f"Renamed by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "ROLE_RENAMED", f"{old_name} → {new_name}")
        await ctx.send(f"✏️ Role `{old_name}` renamed to `{new_name}`.")

    @commands.command(name="colorrole", aliases=["rolecolor"])
    @commands.has_permissions(manage_roles=True)
    async def color_role(self, ctx, role: discord.Role, color: str):
        """🎨 Change role color."""
        color_map = {
            "default": discord.Color.default(), "gold": discord.Color.gold(),
            "red": discord.Color.red(), "blue": discord.Color.blue(),
            "green": discord.Color.green(), "purple": discord.Color.purple(),
            "orange": discord.Color.orange(), "teal": discord.Color.teal(),
            "magenta": discord.Color.magenta()
        }
        new_color = color_map.get(color.lower(), discord.Color.default())
        await role.edit(color=new_color, reason=f"Color changed by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "ROLE_COLOR_CHANGED", f"Role: {role.name}, Color: {color}")
        await ctx.send(f"🎨 Role `{role.name}` color changed to `{color}`.")

    @commands.command(name="massrole", aliases=["massassign", "roleassign"])
    @commands.has_permissions(administrator=True)
    async def mass_role(self, ctx, role: discord.Role):
        """👥 Assign a role to ALL members in the server."""
        confirm = await ctx.send(f"⚠️ Assign {role.mention} to **ALL {ctx.guild.member_count} members**?\nReact ✅ to confirm.")
        await confirm.add_reaction("✅")

        def check(reaction, user):
            return user == ctx.author and str(reaction.emoji) == "✅" and reaction.message.id == confirm.id

        try:
            await self.bot.wait_for("reaction_add", timeout=30.0, check=check)
        except asyncio.TimeoutError:
            await confirm.edit(content="⏳ Timed out.")
            return

        await confirm.delete()
        status = await ctx.send(f"👥 Assigning {role.mention} to all members...")

        count = 0
        for member in ctx.guild.members:
            if not member.bot and role not in member.roles:
                try:
                    await member.add_roles(role, reason=f"Mass role by {ctx.author.name}")
                    count += 1
                except:
                    pass

        self._log_audit(ctx.guild.id, "MASS_ROLE", f"Role: {role.name}, Assigned to: {count} members")
        await status.edit(content=f"✅ Role {role.mention} assigned to `{count}` members.")

    # ═══════════════════════════════════════════════════════════════════
    # CHANNEL MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="createchannel", aliases=["channelcreate"])
    @commands.has_permissions(manage_channels=True)
    async def create_channel(self, ctx, channel_type: str, *, name: str):
        """📝 Create a channel. Type: text|voice"""
        if channel_type.lower() == "text":
            channel = await ctx.guild.create_text_channel(name, reason=f"Created by {ctx.author.name}")
        elif channel_type.lower() == "voice":
            channel = await ctx.guild.create_voice_channel(name, reason=f"Created by {ctx.author.name}")
        else:
            await ctx.send("❌ Type must be `text` or `voice`.")
            return
        self._log_audit(ctx.guild.id, "CHANNEL_CREATED", f"Channel: {name}")
        await ctx.send(f"✅ Channel `{channel.name}` created.")

    @commands.command(name="deletechannel", aliases=["channeldelete"])
    @commands.has_permissions(manage_channels=True)
    async def delete_channel(self, ctx, channel: discord.TextChannel | discord.VoiceChannel):
        """🗑️ Delete a channel."""
        name = channel.name
        await channel.delete(reason=f"Deleted by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "CHANNEL_DELETED", f"Channel: {name}")
        await ctx.send(f"🗑️ Channel `{name}` deleted.")

    @commands.command(name="renamechannel", aliases=["channelrename"])
    @commands.has_permissions(manage_channels=True)
    async def rename_channel(self, ctx, channel: discord.TextChannel | discord.VoiceChannel, *, new_name: str):
        """✏️ Rename a channel."""
        old_name = channel.name
        await channel.edit(name=new_name, reason=f"Renamed by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "CHANNEL_RENAMED", f"{old_name} → {new_name}")
        await ctx.send(f"✏️ `{old_name}` → `{new_name}`")

    @commands.command(name="topic", aliases=["settopic", "channeltopic"])
    @commands.has_permissions(manage_channels=True)
    async def set_topic(self, ctx, channel: discord.TextChannel, *, topic: str):
        """📌 Set channel topic."""
        await channel.edit(topic=topic, reason=f"Topic set by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "TOPIC_SET", f"Channel: {channel.name}")
        await ctx.send(f"📌 Topic set for {channel.mention}.")

    @commands.command(name="lock", aliases=["lockchannel"])
    @commands.has_permissions(manage_channels=True)
    async def lock_channel(self, ctx, channel: discord.TextChannel = None):
        """🔒 Lock a channel."""
        target = channel or ctx.channel
        await target.set_permissions(ctx.guild.default_role, send_messages=False)
        self._log_audit(ctx.guild.id, "CHANNEL_LOCKED", f"Channel: {target.name}")
        await ctx.send(f"🔒 {target.mention} locked.")

    @commands.command(name="unlock", aliases=["unlockchannel"])
    @commands.has_permissions(manage_channels=True)
    async def unlock_channel(self, ctx, channel: discord.TextChannel = None):
        """🔓 Unlock a channel."""
        target = channel or ctx.channel
        await target.set_permissions(ctx.guild.default_role, send_messages=True)
        self._log_audit(ctx.guild.id, "CHANNEL_UNLOCKED", f"Channel: {target.name}")
        await ctx.send(f"🔓 {target.mention} unlocked.")

    @commands.command(name="slowmode", aliases=["slow"])
    @commands.has_permissions(manage_channels=True)
    async def set_slowmode(self, ctx, seconds: int, channel: discord.TextChannel = None):
        """⏱️ Set slowmode (seconds)."""
        target = channel or ctx.channel
        await target.edit(slowmode_delay=seconds)
        self._log_audit(ctx.guild.id, "SLOWMODE_SET", f"Channel: {target.name}, Seconds: {seconds}")
        await ctx.send(f"⏱️ Slowmode `{seconds}s` for {target.mention}.")

    @commands.command(name="nsfw", aliases=["marknsfw"])
    @commands.has_permissions(manage_channels=True)
    async def toggle_nsfw(self, ctx, channel: discord.TextChannel = None):
        """🔞 Toggle NSFW."""
        target = channel or ctx.channel
        new_status = not target.nsfw
        await target.edit(nsfw=new_status)
        self._log_audit(ctx.guild.id, "NSFW_TOGGLED", f"Channel: {target.name}, Status: {new_status}")
        await ctx.send(f"🔞 NSFW `{'ON' if new_status else 'OFF'}` for {target.mention}.")

    @commands.command(name="clone", aliases=["clonechannel"])
    @commands.has_permissions(manage_channels=True)
    async def clone_channel(self, ctx, channel: discord.TextChannel | discord.VoiceChannel, *, new_name: str = None):
        """📋 Clone a channel."""
        name = new_name or f"{channel.name}-copy"
        cloned = await channel.clone(name=name, reason=f"Cloned by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "CHANNEL_CLONED", f"{channel.name} → {name}")
        await ctx.send(f"📋 Cloned: {cloned.mention}")

    @commands.command(name="move", aliases=["movechannel"])
    @commands.has_permissions(manage_channels=True)
    async def move_channel(self, ctx, channel: discord.TextChannel | discord.VoiceChannel, category: discord.CategoryChannel):
        """📦 Move channel to category."""
        await channel.edit(category=category, reason=f"Moved by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "CHANNEL_MOVED", f"{channel.name} → {category.name}")
        await ctx.send(f"📦 {channel.mention} → `{category.name}`")

    # ═══════════════════════════════════════════════════════════════════
    # CATEGORY MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="createcategory", aliases=["categorycreate"])
    @commands.has_permissions(manage_channels=True)
    async def create_category(self, ctx, *, name: str):
        """📁 Create a category."""
        category = await ctx.guild.create_category(name, reason=f"Created by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "CATEGORY_CREATED", f"Category: {name}")
        await ctx.send(f"📁 Category `{category.name}` created.")

    @commands.command(name="deletecategory", aliases=["categorydelete"])
    @commands.has_permissions(manage_channels=True)
    async def delete_category(self, ctx, category: discord.CategoryChannel):
        """🗑️ Delete a category."""
        name = category.name
        await category.delete(reason=f"Deleted by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "CATEGORY_DELETED", f"Category: {name}")
        await ctx.send(f"🗑️ Category `{name}` deleted.")

    @commands.command(name="renamecategory", aliases=["categoryrename"])
    @commands.has_permissions(manage_channels=True)
    async def rename_category(self, ctx, category: discord.CategoryChannel, *, new_name: str):
        """✏️ Rename a category."""
        old_name = category.name
        await category.edit(name=new_name, reason=f"Renamed by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "CATEGORY_RENAMED", f"{old_name} → {new_name}")
        await ctx.send(f"✏️ `{old_name}` → `{new_name}`")

    # ═══════════════════════════════════════════════════════════════════
    # SERVER MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="servername", aliases=["renameserver"])
    @commands.has_permissions(administrator=True)
    async def rename_server(self, ctx, *, new_name: str):
        """🏷️ Rename the server."""
        old_name = ctx.guild.name
        await ctx.guild.edit(name=new_name, reason=f"Renamed by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "SERVER_RENAMED", f"{old_name} → {new_name}")
        await ctx.send(f"🏷️ `{old_name}` → `{new_name}`")

    @commands.command(name="serverinfo", aliases=["guildinfo", "serverstats"])
    async def server_info(self, ctx):
        """📊 Show server information."""
        guild = ctx.guild
        embed = discord.Embed(
            title=f"📊 {guild.name} — Server Info",
            color=discord.Color.blue(),
            timestamp=datetime.utcnow()
        )
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)

        embed.add_field(name="🆔 Server ID", value=f"`{guild.id}`", inline=True)
        embed.add_field(name="👑 Owner", value=guild.owner.mention if guild.owner else "?", inline=True)
        embed.add_field(name="📅 Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
        embed.add_field(name="👥 Members", value=f"`{guild.member_count}`", inline=True)
        embed.add_field(name="🤖 Bots", value=f"`{sum(1 for m in guild.members if m.bot)}`", inline=True)
        embed.add_field(name="👤 Humans", value=f"`{sum(1 for m in guild.members if not m.bot)}`", inline=True)
        embed.add_field(name="📝 Text Channels", value=f"`{len(guild.text_channels)}`", inline=True)
        embed.add_field(name="🎙️ Voice Channels", value=f"`{len(guild.voice_channels)}`", inline=True)
        embed.add_field(name="📁 Categories", value=f"`{len(guild.categories)}`", inline=True)
        embed.add_field(name="🎭 Roles", value=f"`{len(guild.roles)}`", inline=True)
        embed.add_field(name="😀 Emojis", value=f"`{len(guild.emojis)}`", inline=True)
        embed.add_field(name="🚀 Boost Tier", value=f"`{guild.premium_tier}`", inline=True)
        embed.add_field(name="💎 Boosts", value=f"`{guild.premium_subscription_count}`", inline=True)

        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # EMOJI MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="addemoji", aliases=["emojiadd"])
    @commands.has_permissions(manage_emojis=True)
    async def add_emoji(self, ctx, name: str, url: str):
        """😀 Add an emoji to the server."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        img_bytes = await resp.read()
                        emoji = await ctx.guild.create_custom_emoji(name=name, image=img_bytes, reason=f"Added by {ctx.author.name}")
                        self._log_audit(ctx.guild.id, "EMOJI_ADDED", f"Emoji: {name}")
                        await ctx.send(f"😀 Emoji added: {emoji}")
                    else:
                        await ctx.send(f"❌ Failed to download image. Status: {resp.status}")
        except Exception as e:
            await ctx.send(f"❌ Error: {str(e)}")

    @commands.command(name="listemoji", aliases=["emojilist", "allemoji"])
    async def list_emojis(self, ctx):
        """😀 List all server emojis."""
        if not ctx.guild.emojis:
            await ctx.send("❌ No emojis in this server.")
            return

        emoji_list = []
        for emoji in ctx.guild.emojis[:30]:
            emoji_list.append(f"{emoji} `:{emoji.name}:` (`{emoji.id}`)")

        embed = discord.Embed(
            title=f"😀 Server Emojis ({len(ctx.guild.emojis)})",
            description="\n".join(emoji_list) if emoji_list else "No emojis",
            color=discord.Color.blue()
        )
        await ctx.send(embed=embed)

    @commands.command(name="deleteemoji", aliases=["emojidelete"])
    @commands.has_permissions(manage_emojis=True)
    async def delete_emoji(self, ctx, emoji: discord.Emoji):
        """🗑️ Delete an emoji from the server."""
        name = emoji.name
        await emoji.delete(reason=f"Deleted by {ctx.author.name}")
        self._log_audit(ctx.guild.id, "EMOJI_DELETED", f"Emoji: {name}")
        await ctx.send(f"🗑️ Emoji `{name}` deleted.")

    # ═══════════════════════════════════════════════════════════════════
    # INVITE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="invitecreate", aliases=["invitelink", "createinvite"])
    @commands.has_permissions(create_instant_invite=True)
    async def create_invite(self, ctx, max_uses: int = 0, max_age_hours: int = 24):
        """🔗 Create a server invite link."""
        try:
            max_age_seconds = max_age_hours * 3600 if max_age_hours > 0 else 0
            invite = await ctx.channel.create_invite(
                max_uses=max_uses if max_uses > 0 else 0,
                max_age=max_age_seconds,
                reason=f"Created by {ctx.author.name}"
            )
            self._log_audit(ctx.guild.id, "INVITE_CREATED", f"Max uses: {max_uses}, Hours: {max_age_hours}")
            embed = discord.Embed(
                title="🔗 Invite Created",
                description=f"**Link:** `{invite.url}`\n**Max Uses:** `{max_uses if max_uses > 0 else 'Unlimited'}`\n**Expires:** `{max_age_hours}h`",
                color=discord.Color.green()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            await ctx.send(f"❌ Error: {str(e)}")

    # ═══════════════════════════════════════════════════════════════════
    # AUTO-ROLE & WELCOME
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="autorole", aliases=["auto-role", "joinrole"])
    @commands.has_permissions(administrator=True)
    async def set_autorole(self, ctx, role: discord.Role):
        """🎭 Set auto-role for new members."""
        self.autorole_settings[ctx.guild.id] = role.id
        self._log_audit(ctx.guild.id, "AUTOROLE_SET", f"Role: {role.name}")
        await ctx.send(f"🎭 Auto-role set to {role.mention}.")

    @commands.command(name="welcome", aliases=["welcomechannel", "welcomemsg"])
    @commands.has_permissions(administrator=True)
    async def set_welcome(self, ctx, channel: discord.TextChannel, *, message: str = None):
        """👋 Set welcome message. Variables: {user}, {user_name}, {server}"""
        default_msg = "👋 Welcome {user} to {server}!"
        self.welcome_settings[ctx.guild.id] = {
            "channel_id": channel.id,
            "message_template": message or default_msg
        }
        self._log_audit(ctx.guild.id, "WELCOME_SET", f"Channel: {channel.name}")
        await ctx.send(f"👋 Welcome messages will be sent to {channel.mention}.")

    @commands.Cog.listener()
    async def on_member_join(self, member):
        """Handles auto-role and welcome messages for new members."""
        guild_id = member.guild.id

        # Auto-role
        if guild_id in self.autorole_settings:
            role_id = self.autorole_settings[guild_id]
            role = member.guild.get_role(role_id)
            if role:
                try:
                    await member.add_roles(role, reason="Auto-role on join")
                except:
                    pass

        # Welcome message
        if guild_id in self.welcome_settings:
            welcome = self.welcome_settings[guild_id]
            channel = member.guild.get_channel(welcome["channel_id"])
            if channel:
                msg_template = welcome["message_template"]
                message = msg_template.replace("{user}", member.mention).replace("{user_name}", member.name).replace("{server}", member.guild.name)
                try:
                    await channel.send(message)
                except:
                    pass

    # ═══════════════════════════════════════════════════════════════════
    # PERMISSION TEMPLATES
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="permtemplate", aliases=["permtemplates", "permapply"])
    @commands.has_permissions(administrator=True)
    async def apply_permission_template(self, ctx, template: str, channel: discord.TextChannel = None):
        """
        🛡️ Apply a permission template to a channel.

        Usage: !permtemplate <template> [#channel]
        Templates: locked, open, announce, private
        """
        target = channel or ctx.channel
        templates = {
            "locked": {"send_messages": False, "add_reactions": False},
            "open": {"send_messages": True, "add_reactions": True},
            "announce": {"send_messages": False, "add_reactions": True},
            "private": {"read_messages": False, "send_messages": False},
        }

        if template.lower() not in templates:
            await ctx.send(f"❌ Template `{template}` not found.\nAvailable: {', '.join(templates.keys())}")
            return

        perms = templates[template.lower()]
        everyone = ctx.guild.default_role
        await target.set_permissions(everyone, **perms)

        self._log_audit(ctx.guild.id, "PERM_TEMPLATE_APPLIED", f"Channel: {target.name}, Template: {template}")
        await ctx.send(f"🛡️ Permission template `{template}` applied to {target.mention}.")

    # ═══════════════════════════════════════════════════════════════════
    # CLEAR ALL — TOPLU SİLME
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="clearall", aliases=["wipe", "deleteall"])
    @commands.has_permissions(administrator=True)
    async def clear_all(self, ctx):
        """🚨 DELETE ALL channels, categories, and roles (except basic)."""
        confirm_msg = await ctx.send(
            "🚨 **DANGER ZONE**\n\n"
            "This will delete:\n"
            "• ALL channels\n"
            "• ALL categories\n"
            "• ALL roles (except @everyone and bot roles)\n\n"
            "React ✅ to confirm, ❌ to cancel."
        )
        await confirm_msg.add_reaction("✅")
        await confirm_msg.add_reaction("❌")

        def check(reaction, user):
            return user == ctx.author and str(reaction.emoji) in ["✅", "❌"] and reaction.message.id == confirm_msg.id

        try:
            reaction, user = await self.bot.wait_for("reaction_add", timeout=30.0, check=check)
            if str(reaction.emoji) == "❌":
                await confirm_msg.edit(content="❌ Cancelled.", embed=None)
                return
        except asyncio.TimeoutError:
            await confirm_msg.edit(content="⏳ Timed out.", embed=None)
            return

        await confirm_msg.delete()
        status = await ctx.send("🚨 Deleting everything...")

        deleted_channels = 0
        deleted_roles = 0

        # Delete all channels
        for channel in ctx.guild.channels:
            try:
                await channel.delete()
                deleted_channels += 1
            except:
                pass

        # Delete all roles
        for role in ctx.guild.roles:
            if role.name == "@everyone" or role.managed:
                continue
            try:
                await role.delete()
                deleted_roles += 1
            except:
                pass

        # Create default channel
        try:
            await ctx.guild.create_text_channel("general")
        except:
            pass

        self._log_audit(ctx.guild.id, "SERVER_WIPED", f"Channels: {deleted_channels}, Roles: {deleted_roles}")
        await status.edit(content=f"✅ Server wiped.\nDeleted: `{deleted_channels}` channels, `{deleted_roles}` roles.\nCreated default `general` channel.")

    # ═══════════════════════════════════════════════════════════════════
    # BACKUP & RESTORE
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="backup", aliases=["serverbackup", "save"])
    @commands.has_permissions(administrator=True)
    async def backup_server(self, ctx):
        """💾 Backup server structure to JSON and send to DM."""
        data = {
            "server_name": ctx.guild.name,
            "server_id": ctx.guild.id,
            "backup_date": datetime.utcnow().isoformat(),
            "categories": [],
            "roles": []
        }

        for category in ctx.guild.categories:
            cat_data = {"name": category.name, "channels": []}
            for channel in category.channels:
                channel_data = {
                    "name": channel.name,
                    "type": "text" if isinstance(channel, discord.TextChannel) else "voice",
                    "topic": getattr(channel, "topic", "")
                }
                cat_data["channels"].append(channel_data)
            data["categories"].append(cat_data)

        for role in ctx.guild.roles:
            if role.name != "@everyone" and not role.managed:
                data["roles"].append({
                    "name": role.name,
                    "color": str(role.color),
                    "hoist": role.hoist
                })

        output_path = f"data/temp/{ctx.guild.name}_backup.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        await ctx.author.send(
            content=f"💾 **Server Backup — {ctx.guild.name}**\nBackup date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC",
            file=discord.File(output_path)
        )

        if os.path.exists(output_path):
            os.remove(output_path)

        self._log_audit(ctx.guild.id, "BACKUP_CREATED", f"Categories: {len(data['categories'])}, Roles: {len(data['roles'])}")
        await ctx.send("💾 Backup sent to your DM!")

    # ═══════════════════════════════════════════════════════════════════
    # AUDIT LOG VIEW
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="auditlog", aliases=["audit", "logs"])
    @commands.has_permissions(administrator=True)
    async def show_audit_log(self, ctx):
        """📋 Show recent server architect actions."""
        logs = self.audit_logs.get(ctx.guild.id, [])

        if not logs:
            await ctx.send("📋 No audit entries yet.")
            return

        embed = discord.Embed(
            title="📋 Audit Log — Recent Actions",
            description=f"Last {len(logs)} actions:",
            color=discord.Color.blue()
        )

        for entry in logs[-15:]:
            embed.add_field(
                name=f"{entry['timestamp']} — {entry['action']}",
                value=f"`{entry['details'][:100]}`",
                inline=False
            )

        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═══════════════════════════════════════════════════════════════════
    async def _build_server(self, guild, theme_data, theme_name):
        """Builds the entire server structure."""
        report = {"categories": 0, "channels": 0, "roles": 0}

        color_map = {
            "default": discord.Color.default(), "gold": discord.Color.gold(),
            "red": discord.Color.red(), "blue": discord.Color.blue(),
            "green": discord.Color.green(), "purple": discord.Color.purple(),
            "orange": discord.Color.orange(), "teal": discord.Color.teal(),
            "magenta": discord.Color.magenta()
        }

        # Create roles
        for role_data in theme_data.get("roles", []):
            try:
                existing = discord.utils.get(guild.roles, name=role_data["name"])
                if not existing:
                    role_color = color_map.get(role_data.get("color", "default"), discord.Color.default())
                    await guild.create_role(
                        name=role_data["name"],
                        color=role_color,
                        hoist=role_data.get("hoist", False),
                        reason=f"Server architect: {theme_name}"
                    )
                    report["roles"] += 1
            except Exception as e:
                logger.error(f"Role creation error: {e}")

        # Create categories and channels
        for category_data in theme_data.get("categories", []):
            try:
                existing = discord.utils.get(guild.categories, name=category_data["name"])
                category = existing if existing else await guild.create_category(category_data["name"])
                if not existing:
                    report["categories"] += 1

                for channel_data in category_data.get("channels", []):
                    try:
                        existing_channel = discord.utils.get(guild.channels, name=channel_data["name"], category=category)
                        if existing_channel:
                            continue

                        if channel_data["type"] == "text":
                            await guild.create_text_channel(
                                channel_data["name"],
                                category=category,
                                topic=channel_data.get("topic", ""),
                                reason=f"Server architect: {theme_name}"
                            )
                        else:
                            await guild.create_voice_channel(
                                channel_data["name"],
                                category=category,
                                reason=f"Server architect: {theme_name}"
                            )
                        report["channels"] += 1
                    except Exception as e:
                        logger.error(f"Channel creation error: {e}")
            except Exception as e:
                logger.error(f"Category creation error: {e}")

        return report

    async def _generate_report(self, ctx, theme_data, report, theme_name):
        """Generates DOCX report and sends to DM."""
        try:
            content = (
                f"MimarBot Server Architect Report\n"
                f"═══════════════════════════════════\n\n"
                f"Server: {ctx.guild.name}\n"
                f"Theme: {theme_data.get('name', theme_name)}\n"
                f"Build Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC\n"
                f"Requested By: {ctx.author.name}\n\n"
                f"─────────────────────────────────────\n"
                f"STATISTICS\n"
                f"─────────────────────────────────────\n"
                f"Categories Created: {report['categories']}\n"
                f"Channels Created: {report['channels']}\n"
                f"Roles Created: {report['roles']}\n\n"
                f"─────────────────────────────────────\n"
                f"ROLE LIST\n"
                f"─────────────────────────────────────\n"
            )

            for role in theme_data.get("roles", []):
                content += f"• {role['name']}\n"

            content += f"\n─────────────────────────────────────\n"
            content += f"CATEGORY & CHANNEL LIST\n"
            content += f"─────────────────────────────────────\n"

            for category in theme_data.get("categories", []):
                content += f"\n{category['name']}\n"
                for channel in category.get("channels", []):
                    icon = "📝" if channel["type"] == "text" else "🎙️"
                    content += f"  {icon} {channel['name']}\n"
                    if channel.get("topic"):
                        content += f"     Topic: {channel['topic']}\n"

            content += f"\n─────────────────────────────────────\n"
            content += f"RECOMMENDED BOTS\n"
            content += f"─────────────────────────────────────\n"
            content += f"• MEE6 — Moderation & Leveling\n"
            content += f"• Arcane — Leveling & Engagement\n"
            content += f"• Jockie Music — Music Player\n"
            content += f"• Dyno — Full Moderation Suite\n"
            content += f"• Carl-bot — Reaction Roles & Logging\n"
            content += f"• Ticket Tool — Support System\n\n"
            content += f"Generated by MimarBot v2.0\n"
            content += f"CarbonE Team\n"

            safe_name = "".join(c for c in ctx.guild.name if c.isalnum() or c in " _-")[:30]
            output_path = f"data/temp/{safe_name}_server_report.docx"

            success = await write_docx(content, output_path)

            if success:
                await ctx.author.send(
                    content=f"📄 **Server Report Generated!**\nHere's your full report for `{ctx.guild.name}`:",
                    file=discord.File(output_path)
                )
                if os.path.exists(output_path):
                    os.remove(output_path)

            await self._send_bot_recommendations(ctx)

        except Exception as e:
            logger.error(f"Report generation error: {e}")

    async def _send_bot_recommendations(self, ctx):
        """Sends recommended bots panel."""
        embed = discord.Embed(
            title="🔗 Recommended Bots",
            description=(
                "Your server is built! Here are some bots to complete your setup:\n\n"
                "**I cannot add bots directly (Discord API restriction),**\n"
                "but you can click the links below to invite them."
            ),
            color=discord.Color.blue()
        )
        embed.add_field(name="🛡️ MEE6", value="[Invite](https://mee6.xyz/invite)\n*Moderation, leveling*", inline=True)
        embed.add_field(name="⭐ Arcane", value="[Invite](https://arcane.bot/invite)\n*Leveling, rewards*", inline=True)
        embed.add_field(name="🎵 Jockie Music", value="[Invite](https://jockiemusic.com/invite)\n*Music bots*", inline=True)
        embed.add_field(name="🔨 Dyno", value="[Invite](https://dyno.gg/invite)\n*Full moderation*", inline=True)
        embed.add_field(name="⚡ Carl-bot", value="[Invite](https://carl.gg/invite)\n*Reaction roles, logging*", inline=True)
        embed.add_field(name="🎫 Ticket Tool", value="[Invite](https://tickettool.xyz/invite)\n*Support tickets*", inline=True)
        embed.set_footer(text="Click any link to invite • Admin permission required")
        await ctx.send(embed=embed)

    async def _show_themes(self, ctx, error: str = None):
        """Shows available themes."""
        embed = discord.Embed(
            title="🏗️ Server Architect Themes",
            description="Build your entire server with one command.\n\n**Usage:** `!architect <theme>`\n\n─────────────────────────────",
            color=discord.Color.blue()
        )
        themes = [
            ("💻", "yazilim", "Software & Technology"),
            ("🎮", "oyun", "Gaming & E-Sports"),
            ("🌍", "topluluk", "Community & Social"),
            ("🎵", "music", "Music & Art"),
            ("🎨", "sanat", "Art & Creative"),
        ]
        for emoji, name, desc in themes:
            embed.add_field(name=f"{emoji} `{name}`", value=f"{desc}\n`!architect {name}`", inline=False)

        if error:
            embed.add_field(name="\u200b", value=error, inline=False)

        embed.set_footer(text="Admin permission required • !customtemplate for custom themes")
        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════════════════════════════
    # ARCHITECT HELP
    # ═══════════════════════════════════════════════════════════════════
    @commands.command(name="archhelp", aliases=["architecthelp", "serverhelp"])
    async def architect_help(self, ctx):
        """🏗️ Shows server architect help."""
        embed = discord.Embed(
            title="🏗️ Server Architect & Manager",
            description="Complete server management system with 30+ commands.",
            color=discord.Color.blue()
        )

        embed.add_field(name="🏗️ `!architect <theme>`", value="Build server with theme: yazilim, oyun, topluluk, music, sanat", inline=False)
        embed.add_field(name="🎨 `!customtemplate`", value="Create custom server template via DM (JSON)", inline=False)

        embed.add_field(name="── Role Management ──", value="\u200b", inline=False)
        embed.add_field(name="🎭 `!createrole <name> [color]`", value="Create role. Colors: gold, red, blue, green, purple, orange, teal, magenta", inline=False)
        embed.add_field(name="🗑️ `!deleterole @role`", value="Delete role", inline=False)
        embed.add_field(name="✏️ `!renamerole @role <new_name>`", value="Rename role", inline=False)
        embed.add_field(name="🎨 `!colorrole @role <color>`", value="Change role color", inline=False)
        embed.add_field(name="👥 `!massrole @role`", value="Assign role to ALL members", inline=False)

        embed.add_field(name="── Channel Management ──", value="\u200b", inline=False)
        embed.add_field(name="📝 `!createchannel <text|voice> <name>`", value="Create channel", inline=False)
        embed.add_field(name="🗑️ `!deletechannel #channel`", value="Delete channel", inline=False)
        embed.add_field(name="✏️ `!renamechannel #channel <new_name>`", value="Rename channel", inline=False)
        embed.add_field(name="📌 `!topic #channel <topic>`", value="Set channel topic", inline=False)
        embed.add_field(name="🔒 `!lock [#channel]`", value="Lock channel", inline=False)
        embed.add_field(name="🔓 `!unlock [#channel]`", value="Unlock channel", inline=False)
        embed.add_field(name="⏱️ `!slowmode <seconds> [#channel]`", value="Set slowmode", inline=False)
        embed.add_field(name="🔞 `!nsfw [#channel]`", value="Toggle NSFW", inline=False)
        embed.add_field(name="📋 `!clone #channel [new_name]`", value="Clone channel", inline=False)
        embed.add_field(name="📦 `!move #channel <category>`", value="Move channel to category", inline=False)

        embed.add_field(name="── Category Management ──", value="\u200b", inline=False)
        embed.add_field(name="📁 `!createcategory <name>`", value="Create category", inline=False)
        embed.add_field(name="🗑️ `!deletecategory <category>`", value="Delete category", inline=False)
        embed.add_field(name="✏️ `!renamecategory <category> <new_name>`", value="Rename category", inline=False)

        embed.add_field(name="── Server Management ──", value="\u200b", inline=False)
        embed.add_field(name="🏷️ `!servername <name>`", value="Rename server", inline=False)
        embed.add_field(name="📊 `!serverinfo`", value="Server information", inline=False)

        embed.add_field(name="── Emoji Management ──", value="\u200b", inline=False)
        embed.add_field(name="😀 `!addemoji <name> <url>`", value="Add emoji to server", inline=False)
        embed.add_field(name="😀 `!listemoji`", value="List all emojis", inline=False)
        embed.add_field(name="🗑️ `!deleteemoji :emoji:`", value="Delete emoji", inline=False)

        embed.add_field(name="── Invite & Automation ──", value="\u200b", inline=False)
        embed.add_field(name="🔗 `!invitecreate [max_uses] [hours]`", value="Create invite link", inline=False)
        embed.add_field(name="🎭 `!autorole @role`", value="Auto-role for new members", inline=False)
        embed.add_field(name="👋 `!welcome #channel [message]`", value="Welcome message. Variables: {user}, {user_name}, {server}", inline=False)

        embed.add_field(name="── Advanced ──", value="\u200b", inline=False)
        embed.add_field(name="🛡️ `!permtemplate <locked|open|announce|private>`", value="Apply permission template", inline=False)
        embed.add_field(name="🚨 `!clearall`", value="Delete ALL channels and roles (DANGER!)", inline=False)
        embed.add_field(name="💾 `!backup`", value="Backup server structure to DM (JSON)", inline=False)
        embed.add_field(name="📋 `!auditlog`", value="View recent architect actions", inline=False)

        embed.set_footer(text="MimarBot Server Architect • 30+ commands • Engineering Masterpiece")
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(ServerArchitect(bot))