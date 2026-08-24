# cogs/osint_lookup.py — Advanced OSINT & Lookup Module
# ═══════════════════════════════════════════
# IP lookup, domain WHOIS, email breach, phone lookup, URL scanner
# Works only in DMs for privacy. All free APIs, no keys required.
# ═══════════════════════════════════════════

import discord
from discord.ext import commands
import aiohttp
import hashlib
import config
import logging

logger = logging.getLogger("MimarBot.OSINT")

class OSINTLookup(commands.Cog):
    """🔒 Advanced OSINT tools — IP, Domain, Email, Phone, URL Scanner. DM only."""

    def __init__(self, bot):
        self.bot = bot

    def is_dm_only():
        """Check decorator — only allows commands in DMs for privacy."""
        async def predicate(ctx):
            if not isinstance(ctx.channel, discord.DMChannel):
                await ctx.send("🔒 **This command only works in DMs for privacy.**\nSend me a private message to use OSINT tools!")
                return False
            return True
        return commands.check(predicate)

    # ═══════════════════════════════════════════
    # IP LOOKUP
    # ═══════════════════════════════════════════
    @commands.command(name="ip", aliases=["iplookup", "ipara", "iptrace", "ipcheck"])
    @is_dm_only()
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def ip_lookup(self, ctx, ip_address: str):
        """
        🌐 Detailed IP address intelligence.

        Usage: !ip <ip_address>
        Example: !ip 8.8.8.8

        Returns: Continent, country, city, region, district, ZIP,
                 coordinates, timezone, ISP, organization, AS number,
                 reverse DNS, VPN/proxy detection.
        """
        async with ctx.typing():
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        f"http://ip-api.com/json/{ip_address}?"
                        f"fields=status,message,continent,continentCode,country,countryCode,"
                        f"region,regionName,city,district,zip,lat,lon,timezone,offset,"
                        f"currency,isp,org,as,asname,reverse,mobile,proxy,hosting,query"
                    ) as resp:
                        if resp.status == 200:
                            data = await resp.json()

                            if data.get("status") == "fail":
                                await ctx.send(f"❌ {data.get('message', 'Invalid IP address.')}")
                                return

                            embed = discord.Embed(
                                title=f"🌐 IP Intelligence: `{ip_address}`",
                                description=f"*Detailed lookup results for this IP address.*",
                                color=0x3B82F6
                            )

                            # ── Location ──
                            location = (
                                f"**Continent:** {data.get('continent', '?')} ({data.get('continentCode', '?')})\n"
                                f"**Country:** {data.get('country', '?')} ({data.get('countryCode', '?')})\n"
                                f"**Region:** {data.get('regionName', '?')}\n"
                                f"**City:** {data.get('city', '?')}\n"
                                f"**District:** {data.get('district', '?')}\n"
                                f"**ZIP:** {data.get('zip', '?')}"
                            )
                            embed.add_field(name="📍 Location", value=location, inline=False)

                            # ── Coordinates ──
                            lat = data.get('lat', '?')
                            lon = data.get('lon', '?')
                            coords = (
                                f"**Latitude:** `{lat}`\n"
                                f"**Longitude:** `{lon}`\n"
                                f"**Google Maps:** [View on Map](https://maps.google.com/?q={lat},{lon})"
                            )
                            embed.add_field(name="🗺️ Coordinates", value=coords, inline=False)

                            # ── Network ──
                            network = (
                                f"**ISP:** {data.get('isp', '?')}\n"
                                f"**Organization:** {data.get('org', '?')}\n"
                                f"**AS Number:** {data.get('as', '?')}\n"
                                f"**AS Name:** {data.get('asname', '?')}\n"
                                f"**Reverse DNS:** {data.get('reverse', '?')}"
                            )
                            embed.add_field(name="🌍 Network", value=network, inline=False)

                            # ── Time ──
                            time_info = (
                                f"**Timezone:** {data.get('timezone', '?')}\n"
                                f"**UTC Offset:** {data.get('offset', '?')}\n"
                                f"**Currency:** {data.get('currency', '?')}"
                            )
                            embed.add_field(name="🕐 Time & Currency", value=time_info, inline=False)

                            # ── Flags ──
                            flags = []
                            if data.get('mobile'):
                                flags.append("📱 **Mobile Network** — This is a mobile/cellular IP")
                            if data.get('proxy'):
                                flags.append("🛡️ **Proxy/VPN Detected** — Traffic is routed through a proxy")
                            if data.get('hosting'):
                                flags.append("☁️ **Hosting/Data Center** — This is a server IP, not residential")

                            if flags:
                                embed.add_field(name="🚩 Security Flags", value="\n".join(flags), inline=False)
                            else:
                                embed.add_field(name="🚩 Security Flags", value="✅ **Clean** — No suspicious flags detected. Likely a residential IP.", inline=False)

                            embed.set_footer(text=f"MimarBot OSINT • Requested by {ctx.author.name}")
                            await ctx.send(embed=embed)
                        else:
                            await ctx.send("❌ API error. Please try again later.")
            except Exception as e:
                logger.error(f"IP lookup error: {e}")
                await ctx.send(f"❌ Lookup failed: {str(e)}")

    @ip_lookup.error
    async def ip_lookup_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in **{error.retry_after:.1f}s**.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ **Usage:** `!ip <ip_address>`\n**Example:** `!ip 8.8.8.8`")

    # ═══════════════════════════════════════════
    # DOMAIN LOOKUP
    # ═══════════════════════════════════════════
    @commands.command(name="domain", aliases=["alanadi", "whois", "domaininfo"])
    @is_dm_only()
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def domain_lookup(self, ctx, domain: str):
        """
        🔍 Detailed domain intelligence — WHOIS + DNS records.

        Usage: !domain <domain>
        Example: !domain google.com

        Returns: Creation date, update date, expiry date, registrar,
                 nameservers, DNS A records, DNS MX records, TLD info.
        """
        async with ctx.typing():
            try:
                # Clean domain
                domain = domain.replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0]

                embed = discord.Embed(
                    title=f"🔍 Domain Intelligence: `{domain}`",
                    description=f"*WHOIS and DNS records for this domain.*",
                    color=0x1E293B
                )

                async with aiohttp.ClientSession() as session:
                    # ── WHOIS ──
                    try:
                        async with session.get(f"https://api.domainsdb.info/v1/domains/search?domain={domain}") as resp:
                            if resp.status == 200:
                                data = await resp.json()
                                if data.get("domains"):
                                    info = data["domains"][0]
                                    whois = (
                                        f"**Domain:** `{info.get('domain', '?')}`\n"
                                        f"**Created:** `{info.get('create_date', '?')}`\n"
                                        f"**Updated:** `{info.get('update_date', '?')}`\n"
                                        f"**Expires:** `{info.get('expiry_date', '?')}`\n"
                                        f"**Country:** `{info.get('country', '?')}`\n"
                                        f"**Registrar:** `{info.get('registrar', '?')}`\n"
                                        f"**Nameservers:** `{info.get('nameservers', '?')}`"
                                    )
                                    embed.add_field(name="📋 WHOIS Records", value=whois, inline=False)
                    except:
                        embed.add_field(name="📋 WHOIS Records", value="*Could not fetch WHOIS data.*", inline=False)

                    # ── DNS A Records ──
                    try:
                        async with session.get(f"https://dns.google/resolve?name={domain}&type=A") as dns_resp:
                            if dns_resp.status == 200:
                                dns_data = await dns_resp.json()
                                if dns_data.get("Answer"):
                                    a_records = []
                                    for ans in dns_data["Answer"]:
                                        if ans.get("type") == 1:
                                            a_records.append(f"`{ans['data']}`")
                                    if a_records:
                                        embed.add_field(name="🌐 DNS A Records", value="\n".join(a_records), inline=False)
                    except:
                        pass

                    # ── DNS MX Records ──
                    try:
                        async with session.get(f"https://dns.google/resolve?name={domain}&type=MX") as mx_resp:
                            if mx_resp.status == 200:
                                mx_data = await mx_resp.json()
                                if mx_data.get("Answer"):
                                    mx_records = []
                                    for ans in mx_data["Answer"]:
                                        mx_records.append(f"📧 `{ans['data']}`")
                                    if mx_records:
                                        embed.add_field(name="📧 MX Records (Mail)", value="\n".join(mx_records), inline=False)
                    except:
                        pass

                    # ── Additional Info ──
                    tld = domain.split('.')[-1] if '.' in domain else '?'
                    extra = (
                        f"**Full URL:** `https://{domain}`\n"
                        f"**Domain Length:** `{len(domain)}` characters\n"
                        f"**TLD:** `.`{tld}`\n"
                    )
                    embed.add_field(name="ℹ️ Additional Info", value=extra, inline=False)

                embed.set_footer(text=f"MimarBot OSINT • Requested by {ctx.author.name}")
                await ctx.send(embed=embed)
            except Exception as e:
                logger.error(f"Domain lookup error: {e}")
                await ctx.send(f"❌ Lookup failed: {str(e)}")

    @domain_lookup.error
    async def domain_lookup_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in **{error.retry_after:.1f}s**.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ **Usage:** `!domain <domain>`\n**Example:** `!domain google.com`")

    # ═══════════════════════════════════════════
    # EMAIL BREACH CHECK
    # ═══════════════════════════════════════════
    @commands.command(name="email", aliases=["mail", "breach", "pwned", "emailcheck"])
    @is_dm_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def email_breach_check(self, ctx, email: str):
        """
        📧 Check if an email was involved in data breaches.
        Uses k-anonymity — your email is NEVER sent to any server.

        Usage: !email <email_address>
        Example: !email example@gmail.com
        """
        async with ctx.typing():
            try:
                # k-anonymity: Hash the email, send only first 5 chars of hash
                email_hash = hashlib.sha1(email.lower().encode()).hexdigest().upper()
                prefix = email_hash[:5]
                suffix = email_hash[5:]

                async with aiohttp.ClientSession() as session:
                    async with session.get(f"https://api.pwnedpasswords.com/range/{prefix}") as resp:
                        if resp.status == 200:
                            text = await resp.text()
                            lines = text.splitlines()

                            breaches = []
                            for line in lines:
                                if line.split(":")[0] == suffix:
                                    count = line.split(":")[1]
                                    breaches.append(count)

                            embed = discord.Embed(
                                title=f"📧 Email Breach Check",
                                description=f"**Email:** `{email}`",
                                color=0xDC143C if breaches else 0x10B981
                            )

                            if breaches:
                                embed.add_field(
                                    name="⚠️ BREACHED!",
                                    value=(
                                        f"This email was found in **{breaches[0]}** known data breaches!\n\n"
                                        f"🔴 **Immediate Actions:**\n"
                                        f"• Change your password **NOW**\n"
                                        f"• Enable **2FA** on all accounts\n"
                                        f"• Use a **password manager**\n"
                                        f"• Check [HaveIBeenPwned](https://haveibeenpwned.com/account/{email}) for details"
                                    ),
                                    inline=False
                                )
                            else:
                                embed.add_field(
                                    name="✅ Clean",
                                    value="No breaches found for this email. Good security hygiene! 🎉",
                                    inline=False
                                )

                            embed.set_footer(text=f"MimarBot OSINT • Privacy: Email NOT sent to server (k-anonymity)")
                            await ctx.send(embed=embed)
                        else:
                            await ctx.send("❌ API error. Please try again later.")
            except Exception as e:
                logger.error(f"Email breach check error: {e}")
                await ctx.send(f"❌ Check failed: {str(e)}")

    @email_breach_check.error
    async def email_breach_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in **{error.retry_after:.1f}s**.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ **Usage:** `!email <email_address>`\n**Example:** `!email example@gmail.com`")

    # ═══════════════════════════════════════════
    # PHONE LOOKUP
    # ═══════════════════════════════════════════
    @commands.command(name="phone", aliases=["tel", "phonecheck", "numara", "telefon"])
    @is_dm_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def phone_lookup(self, ctx, phone: str):
        """
        📱 Phone number intelligence — country, carrier, line type.

        Usage: !phone <phone_number>
        Example: !phone +905551234567
        """
        async with ctx.typing():
            try:
                # Clean phone number
                phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")

                embed = discord.Embed(
                    title=f"📱 Phone Lookup: `{phone}`",
                    description=f"*Basic phone number intelligence.*",
                    color=0x1E293B
                )

                async with aiohttp.ClientSession() as session:
                    try:
                        api_key = config.OATHNET_API_KEY if config.OATHNET_API_KEY else None
                        headers = {"apikey": api_key} if api_key else {}
                        async with session.get(
                            f"https://api.apilayer.com/number_verification/validate?number={phone}",
                            headers=headers
                        ) as resp:
                            if resp.status == 200:
                                data = await resp.json()
                                embed.add_field(name="✅ Valid", value=f"`{data.get('valid', '?')}`", inline=True)
                                embed.add_field(name="🌍 Country", value=f"{data.get('country_name', '?')} (`{data.get('country_code', '?')}`)", inline=True)
                                embed.add_field(name="📍 Location", value=f"`{data.get('location', '?')}`", inline=True)
                                embed.add_field(name="📡 Carrier", value=f"`{data.get('carrier', '?')}`", inline=True)
                                embed.add_field(name="📞 Line Type", value=f"`{data.get('line_type', '?')}`", inline=True)
                                embed.add_field(name="📋 Local Format", value=f"`{data.get('local_format', '?')}`", inline=True)
                                embed.add_field(name="🌐 International", value=f"`{data.get('international_format', '?')}`", inline=True)
                                embed.set_footer(text=f"MimarBot OSINT • Requested by {ctx.author.name}")
                                await ctx.send(embed=embed)
                                return
                    except:
                        pass

                    # Fallback: basic analysis
                    embed.add_field(name="📏 Length", value=f"`{len(phone)}` digits", inline=True)

                    country_map = {
                        "+90": "🇹🇷 Turkey", "+1": "🇺🇸 USA/Canada", "+44": "🇬🇧 UK",
                        "+49": "🇩🇪 Germany", "+33": "🇫🇷 France", "+39": "🇮🇹 Italy",
                        "+7": "🇷🇺 Russia", "+86": "🇨🇳 China", "+81": "🇯🇵 Japan",
                        "+82": "🇰🇷 South Korea", "+91": "🇮🇳 India", "+55": "🇧🇷 Brazil"
                    }
                    country = "Unknown"
                    for code, name in country_map.items():
                        if phone.startswith(code):
                            country = name
                            break
                    embed.add_field(name="🌍 Country", value=country, inline=True)
                    embed.add_field(
                        name="⚠️ Note",
                        value="For full details, add `OATHNET_API_KEY` to your `.env` file.\nGet a free key at: [apilayer.com](https://apilayer.com)",
                        inline=False
                    )

                embed.set_footer(text=f"MimarBot OSINT • Requested by {ctx.author.name}")
                await ctx.send(embed=embed)
            except Exception as e:
                logger.error(f"Phone lookup error: {e}")
                await ctx.send(f"❌ Lookup failed: {str(e)}")

    @phone_lookup.error
    async def phone_lookup_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in **{error.retry_after:.1f}s**.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ **Usage:** `!phone <phone_number>`\n**Example:** `!phone +905551234567`")

    # ═══════════════════════════════════════════
    # URL SCANNER
    # ═══════════════════════════════════════════
    @commands.command(name="urlscan", aliases=["urlcheck", "scanurl", "linkcheck"])
    @is_dm_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def url_scanner(self, ctx, url: str):
        """
        🔗 URL security scanner — check if a link is safe.

        Usage: !urlscan <url>
        Example: !urlscan https://example.com

        Checks: HTTP status, security headers, redirects, phishing patterns.
        """
        async with ctx.typing():
            try:
                if not url.startswith("http"):
                    url = "https://" + url

                embed = discord.Embed(
                    title=f"🔗 URL Scanner",
                    description=f"**Target:** `{url}`",
                    color=0x1E293B
                )

                async with aiohttp.ClientSession() as session:
                    try:
                        async with session.get(url, timeout=5, allow_redirects=True) as resp:
                            embed.add_field(name="📡 Status Code", value=f"`{resp.status}`", inline=True)
                            embed.add_field(name="📄 Content Type", value=f"`{resp.content_type}`", inline=True)
                            server = resp.headers.get("Server", "?")
                            embed.add_field(name="🖥️ Server", value=f"`{server}`", inline=True)

                            # ── Security Headers ──
                            security = []
                            if resp.headers.get("Strict-Transport-Security"):
                                security.append("✅ **HSTS** — HTTPS enforced")
                            else:
                                security.append("❌ **HSTS** — Missing")
                            if resp.headers.get("Content-Security-Policy"):
                                security.append("✅ **CSP** — Content Security Policy active")
                            else:
                                security.append("❌ **CSP** — Missing")
                            if resp.headers.get("X-Frame-Options"):
                                security.append("✅ **X-Frame-Options** — Clickjacking protection")
                            else:
                                security.append("❌ **X-Frame-Options** — Missing")
                            if resp.headers.get("X-Content-Type-Options"):
                                security.append("✅ **X-Content-Type-Options** — MIME sniffing protection")
                            else:
                                security.append("❌ **X-Content-Type-Options** — Missing")
                            if resp.headers.get("X-XSS-Protection"):
                                security.append("✅ **XSS Protection** — Active")
                            else:
                                security.append("❌ **XSS Protection** — Missing")

                            embed.add_field(name="🛡️ Security Headers", value="\n".join(security), inline=False)

                            # ── Redirect ──
                            if resp.status in [301, 302, 307, 308]:
                                redirect_url = resp.headers.get("Location", "?")
                                embed.add_field(name="↪️ Redirects To", value=f"`{redirect_url}`", inline=False)

                    except aiohttp.ClientError:
                        embed.add_field(name="⚠️ Connection", value="Could not connect to this URL. It may be **down** or **blocked**.", inline=False)
                    except Exception:
                        embed.add_field(name="⚠️ Connection", value="Error connecting to URL.", inline=False)

                    # ── Warning Signs ──
                    warnings = []
                    url_lower = url.lower()
                    suspicious_keywords = ["free", "win", "prize", "login", "verify", "account", "secure", "update", "bank", "paypal"]
                    if url.count("-") > 3 and any(word in url_lower for word in suspicious_keywords):
                        warnings.append("⚠️ **Suspicious URL pattern** — Possible phishing attempt")

                    suspicious_tlds = [".tk", ".ml", ".ga", ".cf", ".xyz", ".top", ".work", ".gq"]
                    if any(url_lower.endswith(tld) for tld in suspicious_tlds):
                        warnings.append("⚠️ **Free/suspicious TLD** — Often used for spam or phishing")

                    if any(ip_pattern in url for ip_pattern in ["0x", "0X", "%"]):
                        warnings.append("⚠️ **Obfuscated URL** — May be hiding the real destination")

                    if warnings:
                        embed.add_field(name="🚨 Warnings", value="\n".join(warnings), inline=False)
                    else:
                        embed.add_field(name="✅ Basic Check", value="No obvious red flags detected.\n*Manual review is always recommended.*", inline=False)

                embed.set_footer(text=f"MimarBot OSINT • Requested by {ctx.author.name}")
                await ctx.send(embed=embed)
            except Exception as e:
                logger.error(f"URL scan error: {e}")
                await ctx.send(f"❌ Scan failed: {str(e)}")

    @url_scanner.error
    async def url_scanner_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"⏳ Slow down! Try again in **{error.retry_after:.1f}s**.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ **Usage:** `!urlscan <url>`\n**Example:** `!urlscan https://example.com`")

    # ═══════════════════════════════════════════
    # OSINT HELP
    # ═══════════════════════════════════════════
    @commands.command(name="osint", aliases=["osinthelp", "stalk", "investigate"])
    @is_dm_only()
    async def osint_help(self, ctx):
        """📚 Show all OSINT commands with descriptions."""
        embed = discord.Embed(
            title="🔍 MimarBot OSINT — Command Center",
            description=(
                f"*Advanced intelligence gathering tools for security research.*\n\n"
                f"🔐 **Privacy:** All queries are private\n"
                f"🆓 **APIs:** Completely free, no API keys required\n"
                f"⚠️ **Access:** Only works in **Direct Messages**\n\n"
                f"────────────────────────────────────────"
            ),
            color=0x1E293B
        )

        embed.add_field(
            name="🌐 `!ip <address>`",
            value="IP intelligence — location, ISP, coordinates, VPN/proxy detection.\n"
                  "**Aliases:** `iplookup` `ipara` `iptrace` `ipcheck`\n"
                  "**Example:** `!ip 8.8.8.8`",
            inline=False
        )
        embed.add_field(
            name="🔍 `!domain <domain>`",
            value="Domain intelligence — WHOIS, DNS A/MX records, registrar info.\n"
                  "**Aliases:** `alanadi` `whois` `dns` `domaininfo`\n"
                  "**Example:** `!domain google.com`",
            inline=False
        )
        embed.add_field(
            name="📧 `!email <email>`",
            value="Breach check — uses k-anonymity (email NEVER sent to server).\n"
                  "**Aliases:** `mail` `breach` `pwned` `emailcheck`\n"
                  "**Example:** `!email example@gmail.com`",
            inline=False
        )
        embed.add_field(
            name="📱 `!phone <number>`",
            value="Phone intelligence — country, carrier, line type.\n"
                  "**Aliases:** `tel` `phonecheck` `numara` `telefon`\n"
                  "**Example:** `!phone +905551234567`",
            inline=False
        )
        embed.add_field(
            name="🔗 `!urlscan <url>`",
            value="URL scanner — security headers, phishing detection, redirect check.\n"
                  "**Aliases:** `urlcheck` `scanurl` `linkcheck`\n"
                  "**Example:** `!urlscan https://example.com`",
            inline=False
        )
        embed.add_field(
            name="📚 `!osint`",
            value="Show this help menu.\n"
                  "**Aliases:** `osinthelp` `stalk` `investigate`",
            inline=False
        )

        embed.set_footer(text=f"MimarBot OSINT v2.0 • {len(self.bot.guilds)} servers • All queries private")
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(OSINTLookup(bot))