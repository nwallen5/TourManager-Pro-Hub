# TourManager Pro Hub

A self-contained local web app for learning tour/production management fundamentals, framed for people transitioning from hospital operations backgrounds.

## Run it

```bash
cd TourManager-Pro-Hub
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:8000

## What's inside

- `app.py` — FastAPI backend: serves the UI, exposes `/api/modules` (knowledge base) and `/api/chat` (rule-based Tour Manager mentor).
- `data/knowledge_base.json` — 4 learning modules (Anatomy of a Tour, The Advance, Financials & Settlement, Day of Show), each with Industry Jargon, Pro-Tip, and Hospitality Parallel callouts.
- `templates/index.html` — single-page Tailwind + Alpine.js frontend: Learning Modules, a Day Sheet Generator, a Box Office Settlement Calculator, and the Mentor Chat.

No API keys or external services required — the chatbot uses a local keyword-matching fallback loop over the same knowledge base.
