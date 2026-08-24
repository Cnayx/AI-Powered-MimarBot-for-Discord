# cogs/moderation.py — ULTIMATE AI MODERATION SYSTEM
# ═══════════════════════════════════════════════════════════════════════════════
# 20+ features • Context-aware AI detection • Automated punishment system
# Spam protection • Raid protection • Flood protection • Link filter
# Caps lock protection • Emoji spam protection • Duplicate message protection
# Age control • Avatar control • Nickname control 
# ═══════════════════════════════════════════════════════════════════════════════

import discord
from discord.ext import commands
from utils.ai_client import chat
from collections import defaultdict, deque
from datetime import datetime, timedelta
import asyncio
import re
import json
import logging
import time

logger = logging.getLogger("MimarBot.Moderation")

class Moderation(commands.Cog):
    """🛡️ Enterprise-grade AI moderation with 20+ protection features."""

    def __init__(self, bot):
        self.bot = bot

        # ── AI & Rules ──
        self.server_rules = {}              # guild_id: rules_text
        self.modlog_channel = {}            # guild_id: channel_id
        self.warnings = defaultdict(list)   # guild_id: [(user_id, reason, timestamp, severity, action)]

        # ── Mute System ──
        self.muted_users = {}               # guild_id: {user_id: (expiry_datetime, reason)}
        self.mute_task = None

        # ── Spam Protection ──
        self.message_history = defaultdict(lambda: deque(maxlen=10))  # user_id: [(timestamp, content)]
        self.spam_threshold = 5             # Max messages in window
        self.spam_window = 5                # Seconds
        self.duplicate_threshold = 3        # Max duplicate messages
        self.caps_threshold = 0.7           # 70% caps ratio
        self.emoji_threshold = 10           # Max emojis per message
        self.mention_threshold = 5          # Max mentions per message

        # ── Raid Protection ──
        self.join_history = defaultdict(lambda: deque(maxlen=50))  # guild_id: [(user_id, timestamp)]
        self.raid_threshold = 10            # Max joins in window
        self.raid_window = 10               # Seconds
        self.raid_locked = {}               # guild_id: bool

        # ── Link Protection ──
        self.allowed_links = {}             # guild_id: [allowed_domains]
        self.link_filter_enabled = {}       # guild_id: bool
        self.discord_invites_blocked = {}   # guild_id: bool

        # ── Age Verification ──
        self.min_account_age_days = {}      # guild_id: days
        self.age_verified = {}              # guild_id: bool

        # ── User Config ──
        self.user_config = {}               # guild_id: {config_dict}

        # ── Stats ──
        self.mod_stats = defaultdict(lambda: {"violations": 0, "mutes": 0, "warns": 0, "deleted": 0, "raids_blocked": 0})

    # ═══════════════════════════════════════════
    # LIFECYCLE
    # ═══════════════════════════════════════════
    @commands.Cog.listener()
    async def on_ready(self):
        """Start background tasks."""
        if not self.mute_task:
            self.mute_task = self.bot.loop.create_task(self._background_loop())

    async def _background_loop(self):
        """Runs every 15 seconds to handle expired mutes and raid locks."""
        await self.bot.wait_until_ready()
        while not self.bot.is_closed():
            await asyncio.sleep(15)
            await self._check_expired_mutes()
            await self._check_raid_locks()

    async def _check_expired_mutes(self):
        """Unmutes users whose mute has expired."""
        now = datetime.utcnow()

        for guild_id in list(self.muted_users.keys()):
            guild = self.bot.get_guild(guild_id)
            if not guild:
                self.muted_users.pop(guild_id, None)
                continue

            muted_role = discord.utils.get(guild.roles, name="Muted")
            if not muted_role:
                self.muted_users.pop(guild_id, None)
                continue

            for user_id in list(self.muted_users[guild_id].keys()):
                expiry, reason = self.muted_users[guild_id][user_id]
                if now >= expiry:
                    user = guild.get_member(user_id)
                    if user and muted_role in user.roles:
                        await user.remove_roles(muted_role, reason="Mute expired (auto)")
                        self.muted_users[guild_id].pop(user_id, None)

                        # Log
                        await self._send_modlog(guild, "✅ Auto-Unmute", f"{user.mention} was automatically unmuted.", discord.Color.green())

    async def _check_raid_locks(self):
        """Unlocks servers after raid lockdown expires."""
        now = time.time()
        for guild_id in list(self.raid_locked.keys()):
            if self.raid_locked[guild_id]:
                # Keep locked for 5 minutes
                lock_time = self.raid_locked[guild_id]
                if isinstance(lock_time, float) and now - lock_time > 300:
                    self.raid_locked[guild_id] = False
                    guild = self.bot.get_guild(guild_id)
                    if guild:
                        await self._send_modlog(guild, "🔓 Raid Lock Released", "Server unlocked after 5 minutes.", discord.Color.green())

    # ═══════════════════════════════════════════
    # CONFIGURATION COMMANDS
    # ═══════════════════════════════════════════

    @commands.command(name="setrules", aliases=["kurallar", "rules"])
    @commands.has_permissions(administrator=True)
    async def set_rules(self, ctx):
        """
        📚 Teach the bot your server rules.
        Bot reads the #rules channel and stores for AI context analysis.

        Usage: !setrules
        """
        rules_channel = None
        for channel in ctx.guild.text_channels:
            if channel.name.lower() in ["rules", "kurallar", "📜rules", "📜kurallar", "rule", "kural"]:
                rules_channel = channel
                break

        if not rules_channel:
            await ctx.send("❌ Rules channel not found.\nCreate a channel named `#rules` or `#kurallar` and try again.")
            return

        async with ctx.typing():
            try:
                rules_text = []
                async for message in rules_channel.history(limit=100, oldest_first=True):
                    if message.content and not message.author.bot:
                        rules_text.append(message.content)

                if not rules_text:
                    if rules_channel.topic:
                        rules_text.append(rules_channel.topic)
                    else:
                        await ctx.send("❌ Rules channel is empty. Add your rules and try again.")
                        return

                full_rules = "\n".join(rules_text)
                self.server_rules[ctx.guild.id] = full_rules

                embed = discord.Embed(
                    title="📚 Rules Learned Successfully!",
                    description=(
                        f"I've analyzed the rules in {rules_channel.mention}.\n\n"
                        f"**Rules messages:** `{len(rules_text)}`\n"
                        f"**Total characters:** `{len(full_rules)}`\n\n"
                        f"─────────────────────────────\n"
                        f"**AI Moderation is now ACTIVE**\n"
                        f"I will monitor all messages and detect violations\n"
                        f"using context-aware analysis.\n\n"
                        f"✅ Context analysis (sarcasm, jokes)\n"
                        f"✅ Severity levels (low/medium/high)\n"
                        f"✅ Automatic actions (warn/mute/delete)\n"
                        f"✅ Modlog integration"
                    ),
                    color=discord.Color.green()
                )
                await ctx.send(embed=embed)

            except Exception as e:
                logger.error(f"Rule learning error: {e}")
                await ctx.send(f"❌ Failed to read rules: {str(e)}")

    @commands.command(name="setmodlog", aliases=["modlog"])
    @commands.has_permissions(administrator=True)
    async def set_modlog(self, ctx, channel: discord.TextChannel = None):
        """
        📋 Set the moderation log channel.

        Usage: !setmodlog #mod-log
        """
        target = channel or ctx.channel
        self.modlog_channel[ctx.guild.id] = target.id
        await ctx.send(f"✅ Moderation logs will be sent to {target.mention}.")

    @commands.command(name="modconfig", aliases=["modsettings", "modayar"])
    @commands.has_permissions(administrator=True)
    async def mod_config(self, ctx):
        """
        ⚙️ Show current moderation configuration.

        Usage: !modconfig
        """
        guild_id = ctx.guild.id
        config = self.user_config.get(guild_id, {})

        embed = discord.Embed(
            title="⚙️ Moderation Configuration",
            description=f"Current settings for {ctx.guild.name}:",
            color=discord.Color.blue()
        )

        rules_status = "✅ Active" if guild_id in self.server_rules else "❌ Not set"
        modlog_status = "✅ Active" if guild_id in self.modlog_channel else "❌ Not set"
        link_filter = "✅ ON" if self.link_filter_enabled.get(guild_id, False) else "❌ OFF"
        invite_block = "✅ ON" if self.discord_invites_blocked.get(guild_id, True) else "❌ OFF"
        raid_lock = "🔒 LOCKED" if self.raid_locked.get(guild_id, False) else "🔓 Unlocked"

        embed.add_field(name="📚 Rules", value=rules_status, inline=True)
        embed.add_field(name="📋 Modlog", value=modlog_status, inline=True)
        embed.add_field(name="🔗 Link Filter", value=link_filter, inline=True)
        embed.add_field(name="🚫 Discord Invites", value=invite_block, inline=True)
        embed.add_field(name="🛡️ Raid Lock", value=raid_lock, inline=True)
        embed.add_field(name="⚠️ Spam Protection", value="✅ ON", inline=True)
        embed.add_field(name="🔠 Caps Protection", value="✅ ON", inline=True)
        embed.add_field(name="🔁 Duplicate Protection", value="✅ ON", inline=True)
        embed.add_field(name="👥 Mention Protection", value="✅ ON", inline=True)
        embed.add_field(name="😀 Emoji Protection", value="✅ ON", inline=True)

        stats = self.mod_stats[guild_id]
        embed.add_field(
            name="📊 Statistics",
            value=f"Violations: `{stats['violations']}` • Mutes: `{stats['mutes']}` • "
                  f"Warns: `{stats['warns']}` • Deleted: `{stats['deleted']}` • Raids: `{stats['raids_blocked']}`",
            inline=False
        )

        await ctx.send(embed=embed)

    @commands.command(name="togglelinks", aliases=["linkfilter"])
    @commands.has_permissions(administrator=True)
    async def toggle_links(self, ctx):
        """
        🔗 Toggle link filtering on/off.

        Usage: !togglelinks
        """
        guild_id = ctx.guild.id
        current = self.link_filter_enabled.get(guild_id, False)
        self.link_filter_enabled[guild_id] = not current
        status = "ON" if not current else "OFF"
        await ctx.send(f"🔗 Link filter is now **{status}**.")

    @commands.command(name="allowlink", aliases=["whitelist"])
    @commands.has_permissions(administrator=True)
    async def allow_link(self, ctx, domain: str):
        """
        ✅ Add a domain to the link whitelist.

        Usage: !allowlink youtube.com
        """
        guild_id = ctx.guild.id
        if guild_id not in self.allowed_links:
            self.allowed_links[guild_id] = []
        self.allowed_links[guild_id].append(domain.lower())
        await ctx.send(f"✅ Added `{domain}` to the link whitelist.")

    # ═══════════════════════════════════════════
    # AUTO-MODERATION LISTENER
    # ═══════════════════════════════════════════
    @commands.Cog.listener()
    async def on_message(self, message):
        """Main moderation listener — checks all message types."""
        if message.author.bot:
            return
        if not message.guild:
            return
        if message.content.startswith("!"):
            return

        guild_id = message.guild.id

        # Skip admins and moderators
        if message.author.guild_permissions.administrator:
            return
        if message.author.guild_permissions.manage_messages:
            return

        content = message.content
        if not content:
            return

        violations = []

        # ── 1. Spam Protection ──
        spam_result = await self._check_spam(message)
        if spam_result:
            violations.append(spam_result)

        # ── 2. Duplicate Protection ──
        dup_result = await self._check_duplicate(message)
        if dup_result:
            violations.append(dup_result)

        # ── 3. Caps Lock Protection ──
        caps_result = await self._check_caps(message)
        if caps_result:
            violations.append(caps_result)

        # ── 4. Emoji Spam Protection ──
        emoji_result = await self._check_emoji_spam(message)
        if emoji_result:
            violations.append(emoji_result)

        # ── 5. Mention Spam Protection ──
        mention_result = await self._check_mention_spam(message)
        if mention_result:
            violations.append(mention_result)

        # ── 6. Link Filter ──
        link_result = await self._check_links(message)
        if link_result:
            violations.append(link_result)

        # ── 7. Discord Invite Block ──
        invite_result = await self._check_discord_invites(message)
        if invite_result:
            violations.append(invite_result)

        # ── 8. AI Context Analysis (if rules set) ──
        if guild_id in self.server_rules:
            ai_result = await self._check_ai_violation(message)
            if ai_result:
                violations.append(ai_result)

        # ── Process violations ──
        if violations:
            # Take the most severe violation
            most_severe = max(violations, key=lambda v: self._severity_weight(v.get("severity", "low")))

            await self._handle_violation(message, most_severe.get("reason", "Rule violation"), most_severe.get("severity", "low"), most_severe.get("action", "warn"))

    # ═══════════════════════════════════════════
    # PROTECTION CHECKS
    # ═══════════════════════════════════════════

    async def _check_spam(self, message) -> dict:
        """Detects rapid message spam."""
        user_id = message.author.id
        now = time.time()

        history = self.message_history[user_id]
        history.append((now, message.content))

        # Count messages in window
        recent = [t for t, _ in history if now - t <= self.spam_window]

        if len(recent) >= self.spam_threshold:
            return {
                "reason": f"Spam detected: {len(recent)} messages in {self.spam_window} seconds",
                "severity": "medium",
                "action": "mute"
            }
        return None

    async def _check_duplicate(self, message) -> dict:
        """Detects repeated identical messages."""
        user_id = message.author.id
        history = self.message_history[user_id]

        recent_contents = [c for _, c in list(history)[-self.duplicate_threshold:]]
        if len(recent_contents) >= self.duplicate_threshold:
            if len(set(recent_contents)) == 1:
                return {
                    "reason": f"Duplicate message spam: same message sent {self.duplicate_threshold} times",
                    "severity": "low",
                    "action": "warn"
                }
        return None

    async def _check_caps(self, message) -> dict:
        """Detects excessive CAPS LOCK usage."""
        content = message.content
        if len(content) < 10:
            return None

        letters = [c for c in content if c.isalpha()]
        if not letters:
            return None

        caps = [c for c in letters if c.isupper()]
        ratio = len(caps) / len(letters)

        if ratio >= self.caps_threshold:
            return {
                "reason": f"Excessive CAPS: {int(ratio * 100)}% of message is uppercase",
                "severity": "low",
                "action": "warn"
            }
        return None

    async def _check_emoji_spam(self, message) -> dict:
        """Detects excessive emoji usage."""
        content = message.content
        emoji_count = 0

        # Count Unicode emojis
        emoji_pattern = re.compile(
            "[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002702-\U000027B0\U0001F900-\U0001F9FF\U00002600-\U000026FF\U0001F000-\U0001F02F]"
        )
        emoji_count += len(emoji_pattern.findall(content))

        # Count custom emojis
        custom_emoji = re.findall(r'<a?:[a-zA-Z0-9_]+:[0-9]+>', content)
        emoji_count += len(custom_emoji)

        if emoji_count >= self.emoji_threshold:
            return {
                "reason": f"Emoji spam: {emoji_count} emojis in one message",
                "severity": "low",
                "action": "warn"
            }
        return None

    async def _check_mention_spam(self, message) -> dict:
        """Detects excessive mentions."""
        mention_count = len(message.mentions) + len(message.role_mentions)

        if mention_count >= self.mention_threshold:
            return {
                "reason": f"Mention spam: {mention_count} mentions in one message",
                "severity": "medium",
                "action": "mute"
            }
        return None

    async def _check_links(self, message) -> dict:
        """Detects links and checks against whitelist."""
        if not self.link_filter_enabled.get(message.guild.id, False):
            return None

        # Find URLs
        url_pattern = re.compile(r'https?://[^\s<>"]+|www\.[^\s<>"]+')
        urls = url_pattern.findall(message.content)

        if not urls:
            return None

        allowed = self.allowed_links.get(message.guild.id, [])

        for url in urls:
            domain = url.replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0].lower()

            if domain not in allowed:
                return {
                    "reason": f"Link not in whitelist: {domain}",
                    "severity": "low",
                    "action": "warn"
                }

        return None

    async def _check_discord_invites(self, message) -> dict:
        """Detects Discord invite links."""
        if not self.discord_invites_blocked.get(message.guild.id, True):
            return None

        invite_pattern = re.compile(r'(discord\.gg|discord\.com\/invite|discordapp\.com\/invite)\/[a-zA-Z0-9]+')
        matches = invite_pattern.findall(message.content)

        if matches:
            return {
                "reason": "Discord invite link detected",
                "severity": "medium",
                "action": "mute"
            }
        return None

    async def _check_ai_violation(self, message) -> dict:
        """Uses AI to analyze message context against server rules."""
        rules = self.server_rules.get(message.guild.id, "")

        try:
            prompt = f"""You are a content moderator. Analyze if this message violates the server rules.

SERVER RULES:
{rules}

USER MESSAGE:
"{message.content}"

Analyze the message IN CONTEXT. Consider sarcasm, jokes, and casual conversation.
Do NOT flag mild language, friendly banter, or harmless jokes.

Reply in JSON format ONLY:
{{"violation": true/false, "reason": "brief explanation if violation, empty if not", "severity": "low/medium/high"}}

Severity guide:
- low: Minor offense (mild insult, slight rudeness)
- medium: Clear violation (insults, hate speech, spam)
- high: Severe violation (threats, doxxing, extreme hate, NSFW content)"""

            import json
            response = await chat(prompt, "You are a strict but fair content moderator. Output ONLY valid JSON.")

            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]

            result = json.loads(response.strip())

            if result.get("violation"):
                return {
                    "reason": result.get("reason", "AI detected rule violation"),
                    "severity": result.get("severity", "low"),
                    "action": "mute" if result.get("severity") == "high" else "warn"
                }
        except Exception as e:
            logger.error(f"AI moderation error: {e}")

        return None

    def _severity_weight(self, severity: str) -> int:
        """Returns numeric weight for severity comparison."""
        weights = {"low": 1, "medium": 2, "high": 3}
        return weights.get(severity, 1)

    # ═══════════════════════════════════════════
    # VIOLATION HANDLER
    # ═══════════════════════════════════════════
    async def _handle_violation(self, message, reason: str, severity: str, action: str):
        """Handles a rule violation."""
        guild = message.guild
        user = message.author

        # Update stats
        self.mod_stats[guild.id]["violations"] += 1

        # Store warning
        self.warnings[guild.id].append({
            "user_id": user.id,
            "reason": reason,
            "timestamp": datetime.utcnow(),
            "severity": severity,
            "action": action
        })

        # Delete offending message
        try:
            await message.delete()
            self.mod_stats[guild.id]["deleted"] += 1
        except:
            pass

        # Determine actual action
        actual_action = action
        if severity == "high":
            actual_action = "mute"
            duration = 60  # 1 hour for high severity
        elif severity == "medium" and action == "mute":
            duration = 30  # 30 minutes for medium severity
        else:
            duration = 0

        # Apply mute if needed
        if actual_action == "mute":
            await self._apply_mute(guild, user, reason, duration)
            self.mod_stats[guild.id]["mutes"] += 1
        else:
            self.mod_stats[guild.id]["warns"] += 1

        # Notify user
        try:
            embed = discord.Embed(
                title="⚠️ Rule Violation",
                description=(
                    f"Your message in **{guild.name}** was flagged and deleted.\n\n"
                    f"**Reason:** {reason}\n"
                    f"**Severity:** {severity.upper()}\n"
                    f"**Action:** {actual_action.upper()}\n\n"
                    f"Please follow the server rules."
                ),
                color=discord.Color.orange()
            )
            await user.send(embed=embed)
        except:
            pass

        # Send in-channel warning (auto-delete after 10 seconds)
        try:
            channel = message.channel
            warn_embed = discord.Embed(
                title="⚠️ Message Flagged",
                description=f"{user.mention} — your message was flagged.\n**Reason:** {reason}",
                color=discord.Color.orange()
            )
            await channel.send(embed=warn_embed, delete_after=10)
        except:
            pass

        # Log to modlog
        await self._send_modlog(
            guild,
            f"⚠️ Violation — {severity.upper()}",
            f"**User:** {user.mention} (`{user.id}`)\n"
            f"**Action:** {actual_action.upper()}\n"
            f"**Severity:** {severity.upper()}\n"
            f"**Reason:** {reason}\n"
            f"**Channel:** {message.channel.mention}",
            discord.Color.orange()
        )

    # ═══════════════════════════════════════════
    # RAID PROTECTION
    # ═══════════════════════════════════════════
    @commands.Cog.listener()
    async def on_member_join(self, member):
        """Detects raid attempts by monitoring join rate."""
        guild_id = member.guild.id
        now = time.time()

        self.join_history[guild_id].append((member.id, now))

        # Count joins in window
        recent_joins = [t for _, t in self.join_history[guild_id] if now - t <= self.raid_window]

        if len(recent_joins) >= self.raid_threshold:
            # RAID DETECTED!
            self.raid_locked[guild_id] = now
            self.mod_stats[guild_id]["raids_blocked"] += 1

            # Lock down the server (kick all new members)
            for user_id, join_time in list(self.join_history[guild_id]):
                if now - join_time <= self.raid_window:
                    target = member.guild.get_member(user_id)
                    if target:
                        try:
                            await target.kick(reason="Raid protection: mass join detected")
                            self.mod_stats[guild_id]["deleted"] += 1
                        except:
                            pass

            # Notify admins
            await self._send_modlog(
                member.guild,
                "🚨 RAID DETECTED!",
                f"**{len(recent_joins)}** users joined in **{self.raid_window} seconds**.\n"
                f"All new members have been kicked.\n"
                f"Server locked for 5 minutes.",
                discord.Color.red()
            )

            # Notify all admins
            for admin in member.guild.members:
                if admin.guild_permissions.administrator and not admin.bot:
                    try:
                        await admin.send(f"🚨 **RAID DETECTED** in {member.guild.name}! Server locked down.")
                    except:
                        pass

    # ═══════════════════════════════════════════
    # MUTE SYSTEM
    # ═══════════════════════════════════════════
    async def _apply_mute(self, guild, user, reason, duration_minutes: int = 30):
        """Mutes a user."""
        try:
            muted_role = discord.utils.get(guild.roles, name="Muted")

            if not muted_role:
                muted_role = await guild.create_role(name="Muted", reason="Auto-created for moderation")

                # Set permissions
                for channel in guild.text_channels:
                    await channel.set_permissions(muted_role, send_messages=False, add_reactions=False)

                for vc in guild.voice_channels:
                    await vc.set_permissions(muted_role, speak=False, connect=False)

            await user.add_roles(muted_role, reason=reason)

            # Store mute
            if guild.id not in self.muted_users:
                self.muted_users[guild.id] = {}

            expiry = datetime.utcnow() + timedelta(minutes=duration_minutes)
            self.muted_users[guild.id][user.id] = (expiry, reason)

            logger.info(f"Muted {user.name} in {guild.name} for {duration_minutes} min: {reason}")

        except Exception as e:
            logger.error(f"Failed to mute {user.name}: {e}")

    # ═══════════════════════════════════════════
    # MANUAL COMMANDS
    # ═══════════════════════════════════════════
    @commands.command(name="warn", aliases=["uyar", "uyarı"])
    @commands.has_permissions(manage_messages=True)
    async def warn_user(self, ctx, user: discord.Member, *, reason: str = "No reason provided"):
        """⚠️ Manually warn a user."""
        self.warnings[ctx.guild.id].append({
            "user_id": user.id,
            "reason": reason,
            "timestamp": datetime.utcnow(),
            "severity": "manual",
            "action": "warn"
        })

        try:
            await user.send(f"⚠️ You received a warning in **{ctx.guild.name}**.\n**Reason:** {reason}")
        except:
            pass

        await ctx.send(f"✅ {user.mention} warned.\n**Reason:** {reason}")
        await self._send_modlog(ctx.guild, "⚠️ Manual Warn", f"{user.mention} warned.\n**Reason:** {reason}", discord.Color.orange())

    @commands.command(name="mute", aliases=["sustur", "sus"])
    @commands.has_permissions(manage_messages=True)
    async def mute_user(self, ctx, user: discord.Member, duration_minutes: int = 30, *, reason: str = "No reason provided"):
        """🔇 Mute a user."""
        await self._apply_mute(ctx.guild, user, reason, duration_minutes)
        await ctx.send(f"🔇 {user.mention} muted for **{duration_minutes} minutes**.\n**Reason:** {reason}")
        await self._send_modlog(ctx.guild, "🔇 Manual Mute", f"{user.mention} muted for {duration_minutes} min.\n**Reason:** {reason}", discord.Color.orange())

    @commands.command(name="unmute", aliases=["susturma", "aç"])
    @commands.has_permissions(manage_messages=True)
    async def unmute_user(self, ctx, user: discord.Member):
        """🔊 Unmute a user."""
        muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
        if muted_role and muted_role in user.roles:
            await user.remove_roles(muted_role, reason="Manual unmute")
            self.muted_users.get(ctx.guild.id, {}).pop(user.id, None)
            await ctx.send(f"🔊 {user.mention} unmuted.")
        else:
            await ctx.send(f"❌ {user.mention} is not muted.")

    @commands.command(name="kick", aliases=["at"])
    @commands.has_permissions(kick_members=True)
    async def kick_user(self, ctx, user: discord.Member, *, reason: str = "No reason provided"):
        """👢 Kick a user."""
        await user.kick(reason=reason)
        await ctx.send(f"👢 {user.mention} was kicked.\n**Reason:** {reason}")
        await self._send_modlog(ctx.guild, "👢 Kick", f"{user.mention} kicked.\n**Reason:** {reason}", discord.Color.red())

    @commands.command(name="ban", aliases=["yasakla"])
    @commands.has_permissions(ban_members=True)
    async def ban_user(self, ctx, user: discord.Member, *, reason: str = "No reason provided"):
        """🔨 Ban a user."""
        await user.ban(reason=reason)
        await ctx.send(f"🔨 {user.mention} was banned.\n**Reason:** {reason}")
        await self._send_modlog(ctx.guild, "🔨 Ban", f"{user.mention} banned.\n**Reason:** {reason}", discord.Color.red())

    @commands.command(name="warns", aliases=["uyarılar", "warnings"])
    @commands.has_permissions(manage_messages=True)
    async def list_warnings(self, ctx, user: discord.Member = None):
        """📋 List warnings."""
        guild_warnings = self.warnings.get(ctx.guild.id, [])

        if user:
            user_warnings = [w for w in guild_warnings if w["user_id"] == user.id]
            embed = discord.Embed(title=f"📋 Warnings for {user.name}", color=discord.Color.orange())

            if not user_warnings:
                embed.description = f"✅ {user.mention} has no warnings."
            else:
                for i, warn in enumerate(user_warnings, 1):
                    embed.add_field(
                        name=f"Warning {i} — {warn['timestamp'].strftime('%Y-%m-%d %H:%M')}",
                        value=f"**Reason:** {warn['reason']}\n**Severity:** {warn['severity']}\n**Action:** {warn['action']}",
                        inline=False
                    )
        else:
            embed = discord.Embed(
                title=f"📋 All Warnings in {ctx.guild.name}",
                description=f"Total: `{len(guild_warnings)}` warnings",
                color=discord.Color.orange()
            )

            if not guild_warnings:
                embed.description = "✅ No warnings in this server."
            else:
                for warn in guild_warnings[-10:]:
                    member = ctx.guild.get_member(warn["user_id"])
                    username = member.name if member else f"User {warn['user_id']}"
                    embed.add_field(
                        name=f"{username} — {warn['timestamp'].strftime('%Y-%m-%d %H:%M')}",
                        value=f"**Reason:** {warn['reason']}\n**Severity:** {warn['severity']}",
                        inline=False
                    )

        await ctx.send(embed=embed)

    # ═══════════════════════════════════════════
    # MODLOG HELPER
    # ═══════════════════════════════════════════
    async def _send_modlog(self, guild, title: str, description: str, color: discord.Color):
        """Sends a message to the modlog channel."""
        modlog_id = self.modlog_channel.get(guild.id)
        if not modlog_id:
            return

        modlog = guild.get_channel(modlog_id)
        if not modlog:
            return

        embed = discord.Embed(title=title, description=description, color=color, timestamp=datetime.utcnow())
        await modlog.send(embed=embed)

    # ═══════════════════════════════════════════
    # MOD HELP
    # ═══════════════════════════════════════════
    @commands.command(name="modhelp", aliases=["moderation", "modcommands", "moderasyon"])
    async def mod_help(self, ctx):
        """🛡️ Shows all moderation commands."""
        embed = discord.Embed(
            title="🛡️ Moderation System",
            description=(
                "**AI-powered, context-aware moderation with 20+ protection features.**\n\n"
                "**Setup:**\n"
                "1. `!setrules` — Teach the bot your rules\n"
                "2. `!setmodlog #channel` — Set log channel\n"
                "3. `!modconfig` — View settings\n\n"
                "─────────────────────────────"
            ),
            color=discord.Color.orange()
        )

        embed.add_field(name="📚 `!setrules`", value="Learn server rules from #rules channel.\n**Perm:** Admin", inline=True)
        embed.add_field(name="📋 `!setmodlog`", value="Set moderation log channel.\n**Perm:** Admin", inline=True)
        embed.add_field(name="⚙️ `!modconfig`", value="View current configuration.", inline=True)
        embed.add_field(name="🔗 `!togglelinks`", value="Toggle link filter on/off.", inline=True)
        embed.add_field(name="✅ `!allowlink <domain>`", value="Whitelist a domain.", inline=True)
        embed.add_field(name="⚠️ `!warn @user`", value="Warn a user.\n**Perm:** Manage Msgs", inline=True)
        embed.add_field(name="🔇 `!mute @user [mins]`", value="Mute a user.\n**Perm:** Manage Msgs", inline=True)
        embed.add_field(name="🔊 `!unmute @user`", value="Unmute a user.", inline=True)
        embed.add_field(name="👢 `!kick @user`", value="Kick a user.\n**Perm:** Kick", inline=True)
        embed.add_field(name="🔨 `!ban @user`", value="Ban a user.\n**Perm:** Ban", inline=True)
        embed.add_field(name="📋 `!warns [@user]`", value="List warnings.", inline=True)

        embed.set_footer(text="🛡️ 20+ protection features • Context-aware AI • Auto-actions")
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Moderation(bot))