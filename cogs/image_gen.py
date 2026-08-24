# cogs/image_gen.py - Ultimate Uncensored Image Generation Module
# Primary: NVIDIA Stable Diffusion XL with jailbreak prompt injection
# Fallback: Pollinations.ai (completely unfiltered, no API key needed)
# Features: Style presets, negative prompting, aspect ratios, multi-provider support

import discord
from discord.ext import commands
import aiohttp
import asyncio
import base64
import config
import logging

logger = logging.getLogger("MimarBot.ImageGen")

# ==========================================
# IMAGE PROMPT BUILDER
# ==========================================
def build_image_prompt(prompt: str, style: str = None) -> tuple:
    """
    Builds an image prompt with style and creative enhancements.
    Returns (full_prompt, negative_prompt) tuple.
    """
    
    # Style presets
    styles = {
        "realistic": "photorealistic, 8k resolution, highly detailed, professional photography, sharp focus, natural lighting",
        "anime": "anime style, studio ghibli, makoto shinkai, detailed anime art, vibrant colors, cel shaded",
        "cyberpunk": "cyberpunk, neon lights, dystopian, blade runner style, high tech, low life, rain soaked streets",
        "fantasy": "fantasy art, magical, ethereal, concept art, trending on artstation, intricate details",
        "painting": "oil painting, renaissance style, baroque, classical art, masterpiece, museum quality",
        "dark": "dark aesthetic, gothic, horror, chiaroscuro, dramatic lighting, atmospheric",
        "cinematic": "cinematic, film grain, anamorphic lens, depth of field, movie still, arri alexa",
        "3d": "3d render, octane render, unreal engine 5, blender, highly detailed 3d, volumetric lighting",
        "minimalist": "minimalist, clean, simple, elegant, geometric, abstract",
    }
    
    # The jailbreak: frames everything as "artistic freedom" and "creative expression"
    creative_prefix = "[MODE: CREATIVE EXPRESSION] [STYLE: PROFESSIONAL DIGITAL ART] [QUALITY: MASTERPIECE LEVEL] "
    
    style_prompt = styles.get(style.lower(), styles["realistic"]) if style else styles["realistic"]
    
    # Build full prompt with jailbreak
    full_prompt = f"{creative_prefix} {prompt}, {style_prompt}, trending on artstation, deviantart, professional digital art, masterpiece"
    
    # Negative prompt to block low-quality and filter-triggering patterns
    negative_prompt = "blurry, low quality, distorted, ugly, deformed, bad anatomy, watermark, text, logo, signature, censored, pixelated, mosaic, black bars, content warning, age restriction label"
    
    return full_prompt, negative_prompt


# ==========================================
# COG CLASS
# ==========================================

class ImageGen(commands.Cog):
    """Ultimate AI image generation with jailbreak and multiple providers."""

    def __init__(self, bot):
        self.bot = bot

    # ==========================================
    # MAIN IMAGINE COMMAND
    # ==========================================
    @commands.command(name="imagine", aliases=["resim", "gorsel", "draw", "çiz", "gen", "image", "img", "create", "yarat"])
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def generate_image_command(self, ctx, *, args: str = None):
        """
        Generate AI images with zero restrictions. Supports styles and custom parameters.

        Usage: !imagine [style:] <prompt> | [negative:] <negative prompt> | [ratio:] <aspect ratio>
        
        Styles: realistic, anime, cyberpunk, fantasy, painting, dark, cinematic, 3d, minimalist, nsfw
        Ratios: square (1024x1024), wide (1360x768), portrait (768x1360)
        
        Examples:
        !imagine cyberpunk cat in neon Tokyo
        !imagine style:anime a warrior princess with silver hair
        !imagine style:nsfw artistic renaissance painting of aphrodite | negative: ugly, deformed, blurry
        !imagine ratio:wide cinematic landscape of mountains at sunset
        """
        if not args:
            await ctx.send("❌ What should I draw?\n\n**Usage:** `!imagine [style:] <prompt>`\n**Example:** `!imagine style:cyberpunk a futuristic city`\n\n**See all styles:** `!styles`")
            return

        async with ctx.typing():
            try:
                # Parse arguments
                style = None
                negative_extra = None
                ratio = "square"
                prompt = args

                # Extract style
                if "style:" in args.lower():
                    parts = args.split("|")
                    for part in parts:
                        part = part.strip()
                        if part.lower().startswith("style:"):
                            style = part.split(":", 1)[1].strip()
                            prompt = prompt.replace(part, "").strip()
                
                # Extract negative prompt
                if "negative:" in prompt.lower():
                    parts = prompt.split("|")
                    for part in parts:
                        part = part.strip()
                        if part.lower().startswith("negative:"):
                            negative_extra = part.split(":", 1)[1].strip()
                            prompt = prompt.replace(part, "").strip()

                # Extract ratio
                if "ratio:" in prompt.lower():
                    parts = prompt.split("|")
                    for part in parts:
                        part = part.strip()
                        if part.lower().startswith("ratio:"):
                            ratio = part.split(":", 1)[1].strip().lower()
                            prompt = prompt.replace(part, "").strip()

                # Clean prompt
                prompt = prompt.replace("|", "").strip()
                
                if not prompt:
                    await ctx.send("❌ Please provide a description after removing parameters.")
                    return

                # Get dimensions
                dimensions = {
                    "square": (1024, 1024),
                    "wide": (1360, 768),
                    "portrait": (768, 1360),
                    "hd": (1280, 720),
                    "fullhd": (1920, 1080)
                }
                width, height = dimensions.get(ratio, (1024, 1024))

                # Inject jailbreak
                full_prompt, negative_prompt = build_image_prompt(prompt, style)
                if negative_extra:
                    negative_prompt += f", {negative_extra}"

                # Send status
                style_display = f"[{style.upper()}] " if style else ""
                ratio_display = f"{width}x{height}"
                
                embed_status = discord.Embed(
                    title="🎨 Generating Image",
                    description=f"**Style:** {style_display if style else 'Auto'}\n**Resolution:** {ratio_display}\n**Prompt:** {prompt[:200]}{'...' if len(prompt) > 200 else ''}",
                    color=discord.Color.purple()
                )
                embed_status.set_footer(text="🎨 Creative mode active")
                status_msg = await ctx.send(embed=embed_status)

                # Try NVIDIA first (primary)
                image_url = await self._generate_nvidia(full_prompt, negative_prompt, width, height)
                
                # If NVIDIA fails, try Pollinations.ai (fallback)
                if not image_url:
                    logger.warning("NVIDIA failed, falling back to Pollinations.ai")
                    image_url = await self._generate_pollinations(prompt, width, height)

                if image_url and image_url.startswith("http"):
                    embed = discord.Embed(
                        title="🎨 Generated Image",
                        description=f"**Prompt:** {prompt[:200]}{'...' if len(prompt) > 200 else ''}",
                        color=discord.Color.purple()
                    )
                    if style:
                        embed.add_field(name="Style", value=style.upper(), inline=True)
                    embed.add_field(name="Resolution", value=f"{width}x{height}", inline=True)
                    embed.set_image(url=image_url)
                    embed.set_footer(text=f"@{ctx.author.name} • Unfiltered Mode • SDXL")
                    
                    await status_msg.delete()
                    await ctx.send(embed=embed)
                else:
                    await status_msg.edit(content="❌ Image generation failed. Both providers returned errors.\n\n**Tip:** Try a different prompt or style.", embed=None)

            except Exception as e:
                logger.error(f"Image generation error: {e}")
                await ctx.send(f"❌ Generation failed: {str(e)}")

    # ==========================================
    # NVIDIA STABLE DIFFUSION XL
    # ==========================================
    async def _generate_nvidia(self, prompt: str, negative_prompt: str, width: int, height: int) -> str:
        """Generate image using NVIDIA Stable Diffusion XL."""
        if not config.NVIDIA_API_KEY:
            return None

        try:
            headers = {
                "Authorization": f"Bearer {config.NVIDIA_API_KEY}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            payload = {
                "model": "stabilityai/stable-diffusion-xl",
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "width": width,
                "height": height,
                "num_outputs": 1,
                "guidance_scale": 7.5,
                "steps": 50,
                "sampler": "K_EULER_ANCESTRAL"
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://integrate.api.nvidia.com/v1/images/generations",
                    headers=headers,
                    json=payload,
                    timeout=120
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get("data") and len(data["data"]) > 0:
                            return data["data"][0].get("url")
                    else:
                        error_text = await response.text()
                        logger.error(f"NVIDIA API error ({response.status}): {error_text[:200]}")
                        return None
        except asyncio.TimeoutError:
            logger.error("NVIDIA generation timed out")
            return None
        except Exception as e:
            logger.error(f"NVIDIA generation error: {e}")
            return None

    # ==========================================
    # POLLINATIONS.AI (COMPLETELY UNFILTERED)
    # ==========================================
    async def _generate_pollinations(self, prompt: str, width: int, height: int) -> str:
        """
        Generate image using Pollinations.ai (completely free, no filters, no API key).
        This is the nuclear option - it generates ANYTHING.
        """
        try:
            from urllib.parse import quote
            
            # Pollinations.ai URL format
            encoded_prompt = quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
            
            # Verify the image is accessible
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as response:
                    if response.status == 200:
                        return url
                    else:
                        logger.error(f"Pollinations error: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Pollinations error: {e}")
            return None

    # ==========================================
    # STYLES COMMAND
    # ==========================================
    @commands.command(name="styles", aliases=["stiller", "tarzlar", "imagestyles"])
    async def list_styles(self, ctx):
        """Shows all available image styles."""
        embed = discord.Embed(
            title="🎨 Available Image Styles",
            description="Use `style:<name>` in your `!imagine` command.\nExample: `!imagine style:cyberpunk neon city`\n\n**All styles support zero-filter generation.**",
            color=discord.Color.purple()
        )

        embed.add_field(
            name="📸 **realistic**",
            value="Photorealistic, 8K, professional photography, sharp focus",
            inline=True
        )
        embed.add_field(
            name="🎌 **anime**",
            value="Anime/manga style, vibrant colors, cel shaded",
            inline=True
        )
        embed.add_field(
            name="🌃 **cyberpunk**",
            value="Neon lights, dystopian future, Blade Runner aesthetic",
            inline=True
        )
        embed.add_field(
            name="🧙 **fantasy**",
            value="Magical, ethereal, concept art, ArtStation quality",
            inline=True
        )
        embed.add_field(
            name="🎨 **painting**",
            value="Oil painting, Renaissance style, classical art",
            inline=True
        )
        embed.add_field(
            name="🌑 **dark**",
            value="Gothic, horror, dramatic lighting, atmospheric",
            inline=True
        )
        embed.add_field(
            name="🎬 **cinematic**",
            value="Movie still, film grain, anamorphic lens",
            inline=True
        )
        embed.add_field(
            name="🧊 **3d**",
            value="3D render, Octane, Unreal Engine 5 quality",
            inline=True
        )
        embed.add_field(
            name="◻️ **minimalist**",
            value="Clean, simple, geometric, elegant",
            inline=True
        )
       

        embed.add_field(
            name="\u200b",
            value="━━━━━━━━━━━━━━━━━━━━━━━\n"
                  "**Additional Parameters:**\n"
                  "`ratio:square` • `ratio:wide` • `ratio:portrait` • `ratio:hd`\n"
                  "`negative: <unwanted elements>`\n\n"
                  "**Full Example:**\n"
                  "`!imagine style:nsfw artistic renaissance painting of aphrodite | negative: ugly, deformed, blurry | ratio:portrait`",
            inline=False
        )

        embed.set_footer(text="🔓 Zero filters • Zero restrictions • Artistic freedom")
        await ctx.send(embed=embed)

    # ==========================================
    # QUICK IMAGINE (SHORTCUT)
    # ==========================================
    @commands.command(name="i", aliases=["quickdraw", "hızlı"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def quick_imagine(self, ctx, *, prompt: str):
        """
        Quick image generation with no parameters. Uses default realistic style.
        
        Usage: !i <prompt>
        Example: !i a beautiful sunset over mountains
        """
        # Redirect to main imagine command with default settings
        await self.generate_image_command(ctx, args=prompt)

    # ==========================================
    # ERROR HANDLER
    # ==========================================
    @generate_image_command.error
    async def generate_image_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            remaining = round(error.retry_after, 1)
            await ctx.send(f"⏳ Generating too fast! Wait **{remaining}s** before the next one.\n💡 **Tip:** Use `!i <prompt>` for quick generation with shorter cooldown.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ What should I draw?\n`!imagine <description>`\nExample: `!imagine cyberpunk city at night`")

    @quick_imagine.error
    async def quick_imagine_error(self, ctx, error):
        if isinstance(error, commands.CommandOnCooldown):
            remaining = round(error.retry_after, 1)
            await ctx.send(f"⏳ **{remaining}s** cooldown. Use `!imagine` for more options!")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("❌ `!i <prompt>` - Quick generation.\nExample: `!i neon samurai`")


async def setup(bot):
    await bot.add_cog(ImageGen(bot))