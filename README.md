# ⚡ ShortsAI — AI Shorts Script Generator
### Complete Setup Guide for VS Code

Generate viral-ready scripts for YouTube Shorts, TikTok & Instagram Reels using the OpenRouter API.

---

## 📁 Project Structure

```
ai-shorts-generator/
├── app.py                  ← Flask backend (all API logic lives here)
├── requirements.txt        ← Python dependencies
├── .env                    ← Your API keys (NEVER commit this)
├── templates/
│   └── index.html          ← Main HTML frontend
└── static/
    ├── css/
    │   └── style.css       ← All styles
    └── js/
        └── app.js          ← Frontend logic
```

---

## 🚀 Step-by-Step Setup

### Step 1 — Install Prerequisites

Make sure you have these installed:
- **Python 3.10+** → https://www.python.org/downloads/
- **VS Code** → https://code.visualstudio.com/
- **VS Code Python Extension** → Search "Python" by Microsoft in VS Code Extensions

---

### Step 2 — Open Project in VS Code

```bash
# Option A: Open from terminal
code /path/to/ai-shorts-generator

# Option B: File → Open Folder → select ai-shorts-generator
```

---

### Step 3 — Create Virtual Environment

Open the **VS Code Terminal** (`Ctrl+` `` ` `` or `View → Terminal`):

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

**Select the venv interpreter in VS Code:**
1. Press `Ctrl+Shift+P`
2. Type "Python: Select Interpreter"
3. Choose the one that says `venv` (e.g., `./venv/bin/python`)

---

### Step 4 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs: Flask, Flask-CORS, requests, python-dotenv.

---

### Step 5 — Get Your OpenRouter API Key

1. Go to **https://openrouter.ai/keys**
2. Create a free account
3. Click **"Create Key"**
4. Copy the key (starts with `sk-or-...`)

> 💡 **Free tier**: OpenRouter provides free credits. The app uses `meta-llama/llama-3.3-8b-instruct:free` by default. No credit card needed.

---

### Step 6 — Configure Environment Variables

Edit the `.env` file in the project root:

```env
OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
FLASK_SECRET_KEY=any-random-string-you-choose
FLASK_DEBUG=True
FLASK_PORT=5000
```

> ⚠️ **Never commit `.env` to Git.** Add `.env` to your `.gitignore`.

---

### Step 7 — Run the App

```bash
python app.py
```

You should see:
```
INFO  Starting AI Shorts Generator on http://localhost:5000
 * Running on http://0.0.0.0:5000
```

---

### Step 8 — Open in Browser

Go to: **http://localhost:5000**

The sidebar will show a green "API connected" dot if your key is valid. ✅

---

## 🎯 How to Use

1. **Select Platform** in the sidebar — YouTube Shorts, TikTok, or Reels
2. **Select Category** — Tech, Education, Gaming, etc.
3. **(Optional) Add a Custom Tone** — e.g., "sarcastic and punchy"
4. **Type your topic** in the chat bar (or click a quick prompt)
5. **Press Enter** or click the send button ➤
6. **Copy sections** with the copy buttons — Hook, Script, CTA, Hashtags, or All

---

## 🔌 API Details

### Endpoint: `POST /api/generate`

**Request body:**
```json
{
  "topic": "5 Python tips nobody talks about",
  "category": "tech",
  "platform": "youtube_shorts",
  "tone_override": ""
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "title": "Python Secrets Nobody Teaches You",
    "hook": "Did you know Python has a built-in debugger nobody uses?",
    "script": "Full spoken script with [B-ROLL: ...] stage directions...",
    "cta": "Follow for more Python tips dropped weekly.",
    "hashtags": ["#Python", "#CodingTips", "#TechTok", "..."],
    "estimated_duration": "45 seconds",
    "pro_tip": "Shoot in portrait mode and add captions — 80% of viewers watch on mute."
  },
  "meta": {
    "category": "tech",
    "platform": "YouTube Shorts",
    "model": "meta-llama/llama-3.3-8b-instruct:free"
  }
}
```

### Other endpoints:
| Endpoint | Description |
|---|---|
| `GET /api/health` | Check if API key is configured |
| `GET /api/categories` | List all supported categories |
| `GET /api/platforms` | List all supported platforms |

---

## 🔄 Changing the AI Model

In `app.py`, line 27:
```python
MODEL = "meta-llama/llama-3.3-8b-instruct:free"  # Change this
```

Popular OpenRouter models:
```python
# Free models
"meta-llama/llama-3.3-8b-instruct:free"
"google/gemma-3-27b-it:free"
"deepseek/deepseek-r1:free"

# Paid (better quality)
"anthropic/claude-3.5-haiku"
"openai/gpt-4o-mini"
"google/gemini-flash-1.5"
```

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` with venv active |
| "API key missing" (yellow dot) | Check `.env` has correct key without quotes around it |
| `ConnectionRefusedError` in browser | Make sure `python app.py` is still running |
| "Could not parse JSON" error | Try again — free models occasionally return malformed JSON |
| Port 5000 in use | Change `FLASK_PORT=5001` in `.env` |
| Slow responses | Free tier models have rate limits — wait a few seconds |

---

## 🛡️ Security Notes

- The `.env` file stores your API key locally and is never sent to the browser
- The Flask backend proxies all API calls — your key is never exposed to frontend JS
- For production deployment, set `FLASK_DEBUG=False` and use a proper WSGI server (Gunicorn)

---

## 📦 Deploying to Production (Optional)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

Or deploy to **Railway**, **Render**, or **Fly.io** — just set the environment variables in their dashboards.

---

## ✅ Quick Checklist

- [ ] Python 3.10+ installed
- [ ] VS Code with Python extension installed
- [ ] Virtual environment created and activated
- [ ] `pip install -r requirements.txt` completed
- [ ] OpenRouter API key added to `.env`
- [ ] `python app.py` running
- [ ] http://localhost:5000 opens successfully
- [ ] Green "API connected" dot visible in sidebar

---

*Built with Flask + OpenRouter + Vanilla JS*
