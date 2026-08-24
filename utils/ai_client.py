# utils/ai_client.py - AI Router System
# Routes each task to the best AI model available.
# Chat (frequent) -> Groq (free) > NVIDIA > Gemini > OpenAI
# Special tasks (document, video, image) -> NVIDIA > Groq > Gemini > OpenAI

import logging
import config

logger = logging.getLogger("MimarBot.AIClient")

# ---------- AI CLIENTS ----------
nvidia_client = None
groq_client = None
gemini_client = None
openai_client = None

# ---------- NVIDIA (Primary - Best Quality for Special Tasks) ----------
if config.NVIDIA_API_KEY:
    try:
        from openai import AsyncOpenAI
        nvidia_client = AsyncOpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=config.NVIDIA_API_KEY
        )
        logger.info("✅ NVIDIA API ready. Models: DeepSeek V4 Pro, Stable Diffusion XL")
    except ImportError:
        logger.warning("openai library not installed. Run: pip install openai")
    except Exception as e:
        logger.error(f"NVIDIA init error: {e}")

# ---------- GROQ (Free - Primary for Chat) ----------
if config.GROQ_API_KEY:
    try:
        from groq import AsyncGroq
        groq_client = AsyncGroq(api_key=config.GROQ_API_KEY)
        logger.info("✅ Groq API ready (free). Model: Llama 3.1 8B - Used for chat & moderation")
    except ImportError:
        logger.warning("groq library not installed. Run: pip install groq")
    except Exception as e:
        logger.error(f"Groq init error: {e}")

# ---------- GEMINI (Free - Backup) ----------
if config.GEMINI_API_KEY:
    try:
        from google import genai
        gemini_client = genai.Client(api_key=config.GEMINI_API_KEY)
        logger.info("✅ Gemini API ready (free). Model: gemini-1.5-flash - Backup only")
    except ImportError:
        logger.warning("google-genai library not installed. Run: pip install google-genai")
    except Exception as e:
        logger.error(f"Gemini init error: {e}")

# ---------- OPENAI (Paid - Backup) ----------
if config.OPENAI_API_KEY:
    try:
        openai_client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)
        logger.info("✅ OpenAI API ready. Model: gpt-3.5-turbo - Backup only")
    except ImportError:
        logger.warning("openai library not installed. Run: pip install openai")
    except Exception as e:
        logger.error(f"OpenAI init error: {e}")

# ---------- CHECK ----------
if not any([nvidia_client, groq_client, gemini_client, openai_client]):
    logger.critical("❌ NO AI SERVICE ACTIVE! Add at least one API key to your .env file.")

# ==========================================
# TASK-SPECIFIC AI FUNCTIONS
# ==========================================

async def chat(prompt: str, system_instruction: str = None) -> str:
    """
    General chat & code generation (used frequently).
    Uses: Groq (free) > NVIDIA > Gemini > OpenAI
    """
    if groq_client:
        return await _groq_llama(prompt, system_instruction)
    elif nvidia_client:
        return await _nvidia_deepseek(prompt, system_instruction)
    elif gemini_client:
        return await _gemini_flash(prompt, system_instruction)
    elif openai_client:
        return await _openai_gpt(prompt, system_instruction)
    return "❌ No AI service available."

async def generate_document(prompt: str, doc_type: str = "report") -> str:
    """
    Document generation (reports, analysis, summaries) - used occasionally.
    Uses: NVIDIA DeepSeek V4 Pro (16K tokens) > Groq > Gemini
    """
    system_instruction = f"You are a professional {doc_type} writer. Output well-structured, detailed content with headings and bullet points where appropriate."
    
    if nvidia_client:
        return await _nvidia_deepseek(prompt, system_instruction)
    elif groq_client:
        return await _groq_llama(prompt, system_instruction)
    elif gemini_client:
        return await _gemini_flash(prompt, system_instruction)
    return "❌ No AI service available for document generation."

async def analyze_web_results(search_results: list, user_query: str) -> str:
    """
    Analyzes and synthesizes web search results - used frequently.
    Uses: Groq (free) > NVIDIA > Gemini
    """
    results_text = "\n\n".join([
        f"Title: {r['title']}\nLink: {r['link']}\nSnippet: {r['snippet']}"
        for r in search_results
    ])
    
    prompt = f"""User query: {user_query}

Web search results:
{results_text}

Synthesize these results into a clear, informative answer. Include relevant links as sources."""
    
    if groq_client:
        return await _groq_llama(prompt, "You are a research assistant. Synthesize web results clearly with sources.")
    elif nvidia_client:
        return await _nvidia_deepseek(prompt, "You are a research assistant. Synthesize web results clearly with sources.")
    elif gemini_client:
        return await _gemini_flash(prompt, "You are a research assistant. Synthesize web results clearly with sources.")
    return "❌ No AI service available for web analysis."

async def summarize_video(video_url: str) -> str:
    """
    Summarizes YouTube videos - used occasionally.
    Uses: NVIDIA DeepSeek V4 Pro (16K tokens) > Groq > Gemini
    """
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        if "v=" in video_url:
            video_id = video_url.split("v=")[1].split("&")[0]
        elif "youtu.be/" in video_url:
            video_id = video_url.split("youtu.be/")[1].split("?")[0]
        else:
            return "❌ Invalid YouTube link."

        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['tr', 'en'])
        full_text = " ".join([entry['text'] for entry in transcript])

        if len(full_text) > 15000:
            full_text = full_text[:15000] + "..."

        prompt = f"Summarize this YouTube video transcript in detail with bullet points:\n\n{full_text}"
        
        if nvidia_client:
            return f"📺 **Video Summary (DeepSeek V4 Pro)**\n\n{await _nvidia_deepseek(prompt, 'You are a professional video summarizer.')}"
        elif groq_client:
            return f"📺 **Video Summary (Llama 3.1)**\n\n{await _groq_llama(prompt, 'You are a professional video summarizer.')}"
        elif gemini_client:
            return f"📺 **Video Summary (Gemini)**\n\n{await _gemini_flash(prompt, 'You are a professional video summarizer.')}"
        
        return "❌ No AI service available for video summarization."

    except Exception as e:
        logger.error(f"YouTube error: {e}")
        return f"❌ Could not summarize video: {str(e)}"

async def moderate_content(message_content: str, rules: str) -> dict:
    """
    AI-powered content moderation - runs continuously.
    Uses: Groq (free, fast) > NVIDIA > Gemini
    Returns: {"violation": bool, "reason": str}
    """
    prompt = f"""Server Rules:
{rules}

User Message:
{message_content}

Analyze if this message violates any server rules. Consider context, not just keywords.
Reply in JSON format ONLY:
{{"violation": true/false, "reason": "explanation if violation, otherwise empty"}}"""
    
    try:
        import json
        
        if groq_client:
            response = await _groq_llama(prompt, "You are a content moderator. Output ONLY valid JSON.")
        elif nvidia_client:
            response = await _nvidia_deepseek(prompt, "You are a content moderator. Output ONLY valid JSON.")
        elif gemini_client:
            response = await _gemini_flash(prompt, "You are a content moderator. Output ONLY valid JSON.")
        else:
            return {"violation": False, "reason": "No AI service available"}
        
        # Parse JSON response
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        
        return json.loads(response.strip())
    except Exception as e:
        logger.error(f"Moderation parse error: {e}")
        return {"violation": False, "reason": "Moderation check failed"}

async def generate_image(prompt: str) -> str:
    """
    Generates images using NVIDIA Stable Diffusion XL - used occasionally.
    Returns: URL of generated image or error message.
    """
    if not nvidia_client:
        return "❌ Image generation requires NVIDIA API key. Add NVIDIA_API_KEY to .env file."
    
    try:
        import aiohttp
        
        headers = {
            "Authorization": f"Bearer {config.NVIDIA_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "stabilityai/stable-diffusion-xl",
            "prompt": prompt,
            "negative_prompt": "blurry, low quality, distorted, ugly",
            "width": 1024,
            "height": 1024,
            "num_outputs": 1
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://integrate.api.nvidia.com/v1/images/generations",
                headers=headers,
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["data"][0]["url"]
                else:
                    error = await response.text()
                    logger.error(f"Image generation error: {error}")
                    return f"❌ Image generation failed."
    except Exception as e:
        logger.error(f"Image generation error: {e}")
        return f"❌ Image generation error: {str(e)}"

# ==========================================
# LOW-LEVEL API CALLS
# ==========================================

async def _nvidia_deepseek(prompt: str, system_instruction: str = None) -> str:
    """NVIDIA DeepSeek V4 Pro (16K tokens, best quality)"""
    try:
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        response = await nvidia_client.chat.completions.create(
            model="deepseek-ai/deepseek-v4-pro",
            messages=messages,
            temperature=0.7,
            top_p=0.95,
            max_tokens=16384,
            extra_body={"chat_template_kwargs": {"thinking": False}},
            stream=False
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"NVIDIA DeepSeek error: {e}")
        return f"❌ NVIDIA DeepSeek error: {str(e)}"

async def _groq_llama(prompt: str, system_instruction: str = None) -> str:
    """Groq Llama 3.1 8B (free, fast)"""
    try:
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        response = await groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            max_tokens=2000,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Groq error: {e}")
        return f"❌ Groq error: {str(e)}"

async def _gemini_flash(prompt: str, system_instruction: str = None) -> str:
    """Gemini 1.5 Flash (free)"""
    try:
        contents = []
        if system_instruction:
            contents.append(f"[System]: {system_instruction}\n\n[User]: {prompt}")
        else:
            contents.append(prompt)
        
        response = gemini_client.models.generate_content(
            model="gemini-1.5-flash",
            contents=contents
        )
        return response.text
    except Exception as e:
        logger.error(f"Gemini error: {e}")
        return f"❌ Gemini error: {str(e)}"

async def _openai_gpt(prompt: str, system_instruction: str = None) -> str:
    """OpenAI GPT-3.5 Turbo (paid)"""
    try:
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        response = await openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=2000
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"OpenAI error: {e}")
        return f"❌ OpenAI error: {str(e)}"