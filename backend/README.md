# DoxSpher AI Chatbot — Python Backend
## Powered by FastAPI + Groq (LLaMA 3.3 70B)

---

## 📁 Files in this folder

| File | Purpose |
|---|---|
| `main.py` | FastAPI server — the chatbot brain |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for your API key |
| `chatbot_script_for_html.html` | Drop-in replacement `<script>` for your HTML page |

---

## 🚀 Setup & Run (Step by Step)

### Step 1 — Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 2 — Set your Groq API Key

**Option A — Environment variable (recommended):**
```bash
# macOS / Linux
export GROQ_API_KEY=your_groq_api_key_here

# Windows (Command Prompt)
set GROQ_API_KEY=your_groq_api_key_here
```

**Option B — .env file:**
```bash
cp .env.example .env
# Then edit .env and paste your key
```

Get a free Groq key at: https://console.groq.com

### Step 3 — Start the server

```bash
uvicorn main:app --reload --port 8000
```

Server runs at: **http://localhost:8000**

Visit http://localhost:8000/docs for the interactive API docs.

---

## 🌐 Integrate with your HTML page

1. Open your HTML file.
2. Find the existing `<script>` block that contains `GROQ_API_KEY`.
3. **Delete that entire `<script>` block.**
4. Copy the contents of `chatbot_script_for_html.html` and paste it in the same place.
5. Make sure `BACKEND_URL` at the top of the script matches where your server is running:
   - Local dev → `http://localhost:8000/chat`
   - Deployed  → `https://your-domain.com/chat`

---

## ☁️ Deploying to a Server (free options)

### Render.com (Recommended — free tier)
1. Push this folder to a GitHub repo.
2. Go to https://render.com → New Web Service → connect your repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port 10000`
5. Add environment variable: `GROQ_API_KEY = your_key`
6. Copy the Render URL and update `BACKEND_URL` in your HTML.

### Railway.app
1. Connect your GitHub repo at https://railway.app
2. Add `GROQ_API_KEY` in the environment variables tab.
3. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

---

## 🔒 Production Security Tip

In `main.py`, update the CORS origins from `"*"` to your actual domain:

```python
allow_origins=["https://your-actual-domain.com"]
```

---

## 🧪 Test the API manually

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "What is DoxSpher?"}]}'
```

Expected response:
```json
{
  "reply": "DoxSpher is India's premier Healthcare Management Ecosystem...",
  "model": "llama-3.3-70b-versatile"
}
```