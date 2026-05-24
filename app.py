"""
AI Shorts Script Generator - Backend
Flask server with OpenRouter API integration
"""

import os
import json
import re
import logging
import time
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")
CORS(app)

# ── OpenRouter Config ─────────────────────────────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openrouter/free"

MAX_TOKENS = 1500       # increased to prevent cutoff
TEMPERATURE = 0.75
MAX_RETRIES = 3         # auto-retry on empty/broken response

# ── Categories ────────────────────────────────────────────────────────────────
CATEGORIES = {
    "tech":          {"emoji": "💻", "tone": "informative, fast-paced, curiosity-driven"},
    "education":     {"emoji": "📚", "tone": "clear, engaging, relatable, mind-expanding"},
    "motivation":    {"emoji": "🔥", "tone": "high-energy, inspiring, emotional, punchy"},
    "gaming":        {"emoji": "🎮", "tone": "hype, energetic, community-focused, fun"},
    "business":      {"emoji": "💼", "tone": "actionable, authoritative, value-packed"},
    "health":        {"emoji": "💪", "tone": "encouraging, science-backed, practical"},
    "comedy":        {"emoji": "😂", "tone": "witty, unexpected, self-aware, punchy"},
    "sports":        {"emoji": "⚽", "tone": "exciting, passionate, competitive, vivid"},
    "entertainment": {"emoji": "🎬", "tone": "dramatic, trending, pop-culture savvy"},
}

PLATFORMS = {
    "youtube_shorts": {"name": "YouTube Shorts", "max_seconds": 60,  "word_target": "80-100"},
    "tiktok":         {"name": "TikTok",          "max_seconds": 60,  "word_target": "80-100"},
    "reels":          {"name": "Instagram Reels", "max_seconds": 90,  "word_target": "90-120"},
}

# ── Prompt builder ────────────────────────────────────────────────────────────
def build_prompt(topic: str, category: str, platform: str, tone_override: str) -> str:
    cat  = CATEGORIES.get(category, CATEGORIES["tech"])
    plat = PLATFORMS.get(platform, PLATFORMS["youtube_shorts"])
    tone = tone_override.strip() if tone_override else cat["tone"]

    return f"""You are a short-video scriptwriter. Write a script for a {plat["name"]} video ({plat["word_target"]} spoken words max).

Topic: {topic}
Category: {category.upper()} {cat["emoji"]}
Tone: {tone}

Respond with ONLY a JSON object. No markdown. No explanation. Just raw JSON like this:

{{"title":"video title here","hook":"opening line here","script":"full script here","cta":"call to action here","hashtags":["tag1","tag2","tag3","tag4","tag5"],"estimated_duration":"45 seconds","pro_tip":"one production tip here"}}

Keep each field short. Script must be under {plat["word_target"]} words. Hook is one punchy sentence. CTA is one sentence. Title under 60 chars."""


# ── OpenRouter call with retry ────────────────────────────────────────────────
def call_openrouter(prompt: str) -> dict:
    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.startswith("your_"):
        raise ValueError("OpenRouter API key not configured. Add it to your .env file.")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "AI Shorts Script Generator",
    }

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": MAX_TOKENS,
        "temperature": TEMPERATURE,
    }

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(f"OpenRouter call attempt {attempt}/{MAX_RETRIES}")
            resp = requests.post(OPENROUTER_BASE_URL, headers=headers, json=payload, timeout=60)
            resp.raise_for_status()

            data = resp.json()
            raw  = data["choices"][0]["message"].get("content") or ""

            if not raw.strip():
                logger.warning(f"Attempt {attempt}: empty response, retrying...")
                time.sleep(1)
                continue

            logger.info(f"Raw response (first 200 chars): {raw[:200]}")

            # ── Try to extract valid JSON ─────────────────────────────────
            # 1. Direct parse
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                pass

            # 2. Strip markdown fences
            cleaned = re.sub(r"```(?:json)?", "", raw).strip().strip("`").strip()
            try:
                return json.loads(cleaned)
            except json.JSONDecodeError:
                pass

            # 3. Extract first {...} block
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if match:
                try:
                    return json.loads(match.group())
                except json.JSONDecodeError:
                    pass

            # 4. Fix truncated JSON by closing open strings/braces
            fixed = fix_truncated_json(cleaned)
            if fixed:
                try:
                    return json.loads(fixed)
                except json.JSONDecodeError:
                    pass

            logger.warning(f"Attempt {attempt}: could not parse JSON, retrying...")
            last_error = f"Could not parse model response: {raw[:300]}"
            time.sleep(1)

        except requests.exceptions.HTTPError as e:
            raise e
        except Exception as e:
            last_error = str(e)
            logger.warning(f"Attempt {attempt} failed: {e}")
            time.sleep(1)

    raise ValueError(last_error or "All retry attempts failed. Please try again.")


def fix_truncated_json(text: str) -> str:
    """Best-effort repair of a truncated JSON string."""
    try:
        # Find the opening brace
        start = text.find("{")
        if start == -1:
            return ""
        text = text[start:]

        # Count open braces/brackets and unclosed strings
        result = []
        in_string = False
        escape_next = False
        open_braces = 0
        open_brackets = 0

        for ch in text:
            if escape_next:
                escape_next = False
                result.append(ch)
                continue
            if ch == "\\" and in_string:
                escape_next = True
                result.append(ch)
                continue
            if ch == '"':
                in_string = not in_string
            if not in_string:
                if ch == "{":
                    open_braces += 1
                elif ch == "}":
                    open_braces -= 1
                elif ch == "[":
                    open_brackets += 1
                elif ch == "]":
                    open_brackets -= 1
            result.append(ch)

        # Close anything left open
        if in_string:
            result.append('"')
        while open_brackets > 0:
            result.append("]")
            open_brackets -= 1
        while open_braces > 0:
            result.append("}")
            open_braces -= 1

        return "".join(result)
    except Exception:
        return ""


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate_script():
    try:
        body          = request.get_json(force=True) or {}
        topic         = (body.get("topic") or "").strip()
        category      = (body.get("category") or "tech").lower()
        platform      = (body.get("platform") or "youtube_shorts").lower()
        tone_override = body.get("tone_override", "")

        if not topic:
            return jsonify({"success": False, "error": "Topic is required."}), 400
        if len(topic) > 300:
            return jsonify({"success": False, "error": "Topic must be under 300 characters."}), 400
        if category not in CATEGORIES:
            return jsonify({"success": False, "error": f"Invalid category. Choose from: {', '.join(CATEGORIES)}"}), 400
        if platform not in PLATFORMS:
            return jsonify({"success": False, "error": f"Invalid platform. Choose from: {', '.join(PLATFORMS)}"}), 400

        prompt = build_prompt(topic, category, platform, tone_override)
        result = call_openrouter(prompt)

        # Normalise hashtags
        if isinstance(result.get("hashtags"), list):
            result["hashtags"] = ["#" + h.lstrip("#") for h in result["hashtags"]]

        return jsonify({
            "success": True,
            "data": result,
            "meta": {
                "category": category,
                "platform": PLATFORMS[platform]["name"],
                "model": MODEL,
            }
        })

    except ValueError as e:
        logger.warning(f"ValueError: {e}")
        return jsonify({"success": False, "error": str(e)}), 400
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response else 500
        msg = "OpenRouter API error"
        try:
            detail = e.response.json()
            msg = detail.get("error", {}).get("message", msg) if isinstance(detail.get("error"), dict) else str(detail)
        except Exception:
            pass
        logger.error(f"HTTP {status}: {msg}")
        return jsonify({"success": False, "error": f"API error ({status}): {msg}"}), status
    except requests.exceptions.ConnectionError:
        return jsonify({"success": False, "error": "Cannot reach OpenRouter. Check your internet connection."}), 503
    except requests.exceptions.Timeout:
        return jsonify({"success": False, "error": "Request timed out. Please try again."}), 504
    except Exception as e:
        logger.exception("Unexpected error")
        return jsonify({"success": False, "error": f"Server error: {str(e)}"}), 500


@app.route("/api/categories")
def get_categories():
    return jsonify({k: {"emoji": v["emoji"], "tone": v["tone"]} for k, v in CATEGORIES.items()})


@app.route("/api/platforms")
def get_platforms():
    return jsonify(PLATFORMS)


@app.route("/api/health")
def health():
    api_configured = bool(OPENROUTER_API_KEY and not OPENROUTER_API_KEY.startswith("your_"))
    return jsonify({"status": "ok", "api_configured": api_configured, "model": MODEL})


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port  = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    logger.info(f"Starting AI Shorts Generator on http://localhost:{port}")
    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.startswith("your_"):
        logger.warning("OPENROUTER_API_KEY not set - add it to .env before generating scripts.")
    app.run(debug=debug, host="0.0.0.0", port=port)
