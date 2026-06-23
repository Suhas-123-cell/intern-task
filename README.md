# AI Intern Task API

A production-quality REST API that exposes three AI-powered endpoints — text summarization, translation, and email generation — backed by the [Groq](https://groq.com) LLM (free tier). Built with FastAPI, Pydantic v2, and clean separation of concerns.

---

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/summarize` | Summarize a block of text |
| POST | `/translate` | Translate text into any language |
| POST | `/generate-email` | Generate a complete email (subject + body) |
| GET | `/health` | Liveness check |

---

## Setup

### 1. Clone and enter the project

```bash
git clone https://github.com/Suhas-123-cell/intern-task.git
cd intern-task
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and replace `your_groq_api_key_here` with your actual Groq API key.  
Get a free key at <https://console.groq.com>.

### 5. Start the server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

---

## Interactive docs

| UI | URL |
|----|-----|
| Swagger UI | <http://localhost:8000/docs> |
| ReDoc | <http://localhost:8000/redoc> |

---

## Example requests

### POST /summarize

```bash
curl -X POST http://localhost:8000/summarize \
  -H "Content-Type: application/json" \
  -d '{"text": "Artificial intelligence is transforming industries worldwide. From healthcare to finance, AI systems are automating complex decisions, improving accuracy, and reducing costs at scale.", "max_words": 30}'
```

**Response:**

```json
{
  "summary": "AI is transforming industries like healthcare and finance by automating decisions, improving accuracy, and reducing costs."
}
```

---

### POST /translate

```bash
curl -X POST http://localhost:8000/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, how are you?", "target_language": "Spanish"}'
```

**Response:**

```json
{
  "translated_text": "Hola, ¿cómo estás?",
  "target_language": "Spanish"
}
```

---

### POST /generate-email

```bash
curl -X POST http://localhost:8000/generate-email \
  -H "Content-Type: application/json" \
  -d '{
    "purpose": "apply for a software engineering internship",
    "tone": "professional",
    "recipient": "Hiring Manager",
    "key_points": ["3 years Python experience", "open-source contributor", "available immediately"]
  }'
```

**Response:**

```json
{
  "subject": "Application for Software Engineering Internship",
  "body": "Dear Hiring Manager,\n\nI am writing to express my strong interest in the software engineering internship position..."
}
```

---

## Project structure

```
ai-intern-task/
├── app/
│   ├── main.py          # FastAPI app, routers registered, global exception handlers
│   ├── schemas.py       # All Pydantic request/response models
│   ├── routers/
│   │   ├── summarize.py # POST /summarize
│   │   ├── translate.py # POST /translate
│   │   └── email.py     # POST /generate-email
│   ├── services/
│   │   └── llm.py       # LLM client wrapper — swap providers here only
│   └── core/
│       ├── config.py    # pydantic-settings: loads .env
│       └── logging.py   # Structured logging setup
├── .env.example         # Copy to .env and add your key
├── .gitignore
├── requirements.txt
└── README.md
```

### Key design decisions

- **Single LLM entry point** — every endpoint calls `services/llm.py:complete()`. Changing providers means editing one file.
- **Global exception handlers** — all errors return `{"error": "...", "detail": "..."}` JSON. Stack traces never reach the client.
- **Pydantic v2 everywhere** — all request bodies and responses are fully validated with rich field descriptions and examples.
- **Structured logging** — every incoming request and every LLM call is logged with timestamp, level, module, and relevant metadata.
