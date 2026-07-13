"""
TourManager-Pro-Hub
A self-contained local web app that teaches touring/production management
fundamentals and frames them against transferable hospital-operations skills.

Run with:  python app.py
Then open: http://127.0.0.1:8000
"""

import json
import random
import re
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "knowledge_base.json"

app = FastAPI(title="TourManager-Pro-Hub")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

with open(DATA_PATH, "r", encoding="utf-8") as f:
    KNOWLEDGE_BASE = json.load(f)


# ---------------------------------------------------------------------------
# Chat endpoint — rule-based Tour Manager mentor fallback loop.
# No external API key is required, so the app stays fully self-contained
# and works offline. If you later want to wire in a real LLM, swap the body
# of generate_reply() for an API call and keep the same request/response shape.
# ---------------------------------------------------------------------------

class ChatMessage(BaseModel):
    message: str


MENTOR_INTRO = (
    "Hey — I've been out on the road as a Tour Manager for a long time, so ask me "
    "anything about advancing shows, riders, settlement, or day-of-show chaos. "
    "I'll always explain the jargon as I go."
)

GLOSSARY_TRIGGERS = {
    "rider": (
        "A 'rider' is actually two different documents people mix up constantly: "
        "the TECHNICAL rider (sound, lighting, power, backline needs) and the "
        "HOSPITALITY rider (backstage food/drink/comfort requests). When someone "
        "just says 'the rider,' always clarify which one — mixing them up is a classic "
        "rookie mistake."
    ),
    "advance": (
        "'Advancing' a show means calling ahead of time to confirm every logistical "
        "detail with the local promoter — load-in, parking, tech needs, hospitality — "
        "before you ever arrive. Think of it as your pre-op checklist, just for a stage. "
        "Good advancing is 90% of what makes a show day feel calm instead of chaotic."
    ),
    "settlement": (
        "'Settlement' is the after-show meeting where you reconcile ticket sales, "
        "approved expenses, and taxes with the venue/promoter to land on the final "
        "artist payout — usually done at midnight, in a back office, sometimes with cash "
        "on the table. Always run your own math ahead of time. Never just take their number."
    ),
    "curfew": (
        "'Curfew' is the hard legal cutoff for amplified sound, usually driven by a city "
        "noise ordinance or the venue's operating license. Blow past it and you can trigger "
        "real fines. You always work the whole day backward from curfew, the same way you'd "
        "work a schedule backward from a mandated OR block end-time."
    ),
    "per diem": (
        "'Per diem' is a fixed daily cash allowance for food/incidentals given to touring "
        "crew and band members. It's basically identical to per-diem reimbursement policy "
        "in a hospital setting — you're just handing out cash on the bus instead of routing it "
        "through payroll."
    ),
    "radius clause": (
        "A 'radius clause' restricts the artist from playing another show within a set "
        "distance and time window of a booked venue, protecting that promoter's ticket sales. "
        "Track every one of these in a master sheet — a missed radius clause can burn a "
        "promoter relationship for years."
    ),
    "coi": (
        "A COI is a Certificate of Insurance — proof of liability coverage that most venues "
        "require before they'll let you load in, usually naming the venue as 'additional "
        "insured.' It's basically liability credentialing for a stage instead of an OR. Get it "
        "sent proactively, don't wait to be asked."
    ),
    "day sheet": (
        "A 'day sheet' is the finalized, hour-by-hour schedule for one specific show day — "
        "load-in, soundcheck, doors, set time, curfew — distributed to the whole touring party "
        "so nobody has to ask 'wait, what time is doors again?' Try building one in the "
        "Module 9 lab."
    ),
    "carnet": (
        "An ATA Carnet is an international customs document that lets you bring instruments, "
        "audio gear, and stage props across borders temporarily without paying import duty, as "
        "long as everything you bring in also leaves again. It starts with a manifest itemizing "
        "every piece of gear. Apply weeks ahead — customs will reject a manifest that doesn't "
        "match what's actually in the truck."
    ),
    "iatse": (
        "IATSE (International Alliance of Theatrical Stage Employees) is the main stagehand "
        "labor union in North American live entertainment. In larger venues, local crew are "
        "often IATSE members, which means specific rules around call times, meal breaks, and "
        "overtime that you have to budget for, not negotiate away."
    ),
    "crew call": (
        "A 'crew call' is the scheduled arrival time for local or touring crew, and also the "
        "document listing who's needed when. Stagger your calls instead of bringing everyone in "
        "at once — a full crew standing around during load-in just means you're paying people to wait."
    ),
    "stage plot": (
        "A 'stage plot' is a diagram showing where each musician and piece of gear sits "
        "onstage. It's paired with an 'input list' that maps every mic/instrument to a "
        "console channel — basically an OR setup diagram, but for a stage."
    ),
    "merch": (
        "Venues usually take a cut of on-site merchandise sales — commonly an '80/20 split' "
        "(80% artist / 20% venue). Negotiate this in writing before the tour starts; midnight "
        "with a cash box in front of you is the worst time to argue percentages."
    ),
    "load-in": (
        "'Load-in' is moving all the gear off the trucks/trailers and onto the stage per the "
        "stage plot, usually first thing on show day. Walk the load-in path yourself before "
        "gear starts moving — one locked door can cost you an hour."
    ),
    "load-out": (
        "'Load-out' is breaking everything back down and reloading it after the show, in "
        "reverse order of load-in — usually happening at the same time you're heading into "
        "settlement. Assign roles ahead of time or it turns into 1am chaos."
    ),
    "versus deal": (
        "A 'versus deal' (written 'vs.') pays the artist the GREATER of a flat guarantee OR a "
        "percentage of the door — e.g., '$2,000 vs. 85% of net.' It's functionally identical to "
        "a managed-care contract paying the greater of a per-diem rate or a percentage of "
        "billed charges."
    ),
}

REASSURANCE_TRIGGERS = [
    "hospital", "nurse", "scared", "overwhelmed", "nervous", "imposter",
    "career change", "transition", "worried", "anxious", "qualified", "behind",
]

REASSURANCE_REPLIES = [
    (
        "I hear this a lot from people crossing over from healthcare ops, and here's the "
        "truth: you already run crisis management under real time pressure, coordinate "
        "dozens of moving parts across shifting schedules, and manage budgets and vendors "
        "under scrutiny. Touring is the same skill set with better parking passes. The "
        "vocabulary is new — the instincts aren't."
    ),
    (
        "A hospital practice manager who's handled short-staffed shifts, angry stakeholders, "
        "and a schedule that changes every hour has already survived worse than a delayed "
        "load-in. The learning curve here is terminology, not competence."
    ),
    (
        "Don't let the jargon fool you into thinking this is a different skill. Advancing a "
        "show is pre-op coordination. Settlement is billing reconciliation. Day-of-show is "
        "patient flow with a set time instead of a surgery time. You're translating, not "
        "starting over."
    ),
]

GENERIC_REPLIES = [
    "Good question — walk me through what part of the show day you're planning for, and "
    "I'll break down what actually needs to happen and in what order.",
    "That's a fair thing to be unsure about — nobody's born knowing what a 'versus deal' is. "
    "Ask me about any specific term and I'll define it plus tell you where it shows up on a "
    "real show day.",
    "Solid instinct to ask before you're standing in a venue trying to figure it out live. "
    "Give me a bit more detail on the situation and I'll give you the straight answer.",
]


def generate_reply(user_message: str) -> str:
    text = user_message.lower().strip()

    if not text:
        return MENTOR_INTRO

    if re.search(r"\b(hi|hello|hey)\b", text) and len(text) < 20:
        return MENTOR_INTRO

    for term, definition in GLOSSARY_TRIGGERS.items():
        if term in text:
            return definition

    if any(trigger in text for trigger in REASSURANCE_TRIGGERS):
        return random.choice(REASSURANCE_REPLIES)

    return random.choice(GENERIC_REPLIES)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "knowledge_base": KNOWLEDGE_BASE},
    )


@app.get("/api/modules")
async def get_modules():
    return KNOWLEDGE_BASE


@app.post("/api/chat")
async def chat(payload: ChatMessage):
    reply = generate_reply(payload.message)
    return {"reply": reply}


if __name__ == "__main__":
    import os

    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=False)
