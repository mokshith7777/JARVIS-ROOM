"""FastAPI backend for JARVIS ROOM: server-side UTR verification, live AI chat, whiteboard & analytics."""

from __future__ import annotations

import json
import os
import re
import urllib.request
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from . import database, firestore_sync

UPI_ID = os.getenv("JARVIS_UPI_ID", "9391050634@ibl")
OFFER_PRICE_INR = int(os.getenv("JARVIS_OFFER_PRICE_INR", "19"))
JARVIS_PRO_APK_URL = os.getenv(
    "JARVIS_PRO_APK_URL",
    "https://github.com/mokshith7777/Jarvis-android-/releases/latest",
)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

UTR_REGEX = re.compile(r"^[0-9]{12}$")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    database.init_db()
    yield


app = FastAPI(title="JARVIS ROOM Studio API", version="2.0.0", lifespan=lifespan)
database.init_db()

allowed_origins = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS",
        "https://jarvis-studio-mokshith.web.app,https://jarvis-studio-mokshith.firebaseapp.com,http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class UtrVerifyRequest(BaseModel):
    utr: str = Field(..., min_length=1, max_length=32)
    product: str = Field(default="JARVIS_PRO_APK", max_length=64)
    visitor_name: str = Field(default="", max_length=64)


class AssistantChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    visitor_name: str = Field(default="", max_length=64)
    room: str = Field(default="jarvis_room", max_length=64)
    role: str = Field(default="", max_length=64)
    goal: str = Field(default="", max_length=128)


class WhiteboardRequest(BaseModel):
    image_data_url: str = Field(..., min_length=20, max_length=2_500_000)
    updated_by: str = Field(default="visitor", max_length=64)


class AnalyticsEventRequest(BaseModel):
    event_type: str = Field(..., min_length=1, max_length=64)
    room: str = Field(default="", max_length=64)
    detail: str = Field(default="", max_length=256)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _call_gemini_live(payload: AssistantChatRequest) -> str | None:
    if not GEMINI_API_KEY:
        return None
    prompt = (
        "You are JARVIS, the sleek, helpful AI studio guide inside Mokshith's interactive 3D JARVIS ROOM. "
        f"Visitor: {payload.visitor_name or 'Guest'} | Room: {payload.room}. "
        f"Offer info: JARVIS PRO APK is on launch offer for ₹{OFFER_PRICE_INR} (original ₹49) via UPI {UPI_ID}. "
        "Keep replies concise (1-2 natural sentences) and direct.\n"
        f"User says: {payload.message}"
    )
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=4.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return None


def _rule_based_reply(payload: AssistantChatRequest) -> tuple[str, str | None]:
    q = payload.message.lower()
    name = payload.visitor_name or "friend"
    if any(k in q for k in ("price", "offer", "upi", "pay", "buy", "cost", "19", "49")):
        return (
            f"JARVIS PRO APK is on launch offer for ₹{OFFER_PRICE_INR} (down from ₹49), {name}. "
            f"Tap JARVIS PRO on the bookshelf, pay via UPI {UPI_ID}, and enter your 12-digit UTR.",
            "bookshelf",
        )
    if any(k in q for k in ("desk", "screen", "monitor", "portfolio", "clock")):
        return (
            f"Heading to the Workstation Desk, {name} — check the live IST clock and interactive portfolio monitors.",
            "desk",
        )
    if any(k in q for k in ("memor", "spider", "2408", "secret", "room")):
        return (
            f"JARVIS Memories is right through the East doorway, {name} — enter passcode 2408 on the keypad.",
            "memories_center",
        )
    if any(k in q for k in ("board", "draw", "sketch", "whiteboard")):
        return (
            f"Opening the Wall Whiteboard, {name} — your drawings now persist automatically across sessions.",
            "whiteboard",
        )
    return (
        f"Welcome to JARVIS Studio, {name}. Ask me to take you to the Desk, Bookshelf (JARVIS PRO ₹{OFFER_PRICE_INR} offer), Whiteboard, or JARVIS Memories.",
        None,
    )


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "jarvis-room-api",
        "upi_id": UPI_ID,
        "offer_price_inr": OFFER_PRICE_INR,
        "firestore_enabled": firestore_sync.is_firestore_enabled(),
    }


@app.post("/api/payments/verify-utr")
def verify_utr(payload: UtrVerifyRequest, request: Request) -> JSONResponse:
    utr = re.sub(r"\s+", "", payload.utr)
    if not UTR_REGEX.match(utr):
        return JSONResponse(
            status_code=400,
            content={
                "verified": False,
                "utr": utr,
                "message": "Please enter a valid 12-digit numeric UTR transaction number.",
            },
        )

    created, record = database.record_utr_transaction(
        utr=utr,
        product=payload.product,
        amount_inr=OFFER_PRICE_INR,
        upi_id=UPI_ID,
        visitor_name=payload.visitor_name,
        client_ip=_client_ip(request),
    )
    if not created:
        return JSONResponse(
            status_code=409,
            content={
                "verified": False,
                "duplicate": True,
                "utr": utr,
                "order_id": record.get("order_id"),
                "message": f"UTR #{utr} has already been redeemed. Contact support if you need a fresh link.",
                "storage": "sqlite+firestore" if firestore_sync.is_firestore_enabled() else "sqlite",
            },
        )

    mirrored = firestore_sync.mirror_utr_order(record)
    database.log_visitor_event(
        event_type="utr_verified",
        room="bookshelf",
        detail=f"{payload.product}:{record['order_id']}",
        client_ip=_client_ip(request),
    )

    return JSONResponse(
        status_code=200,
        content={
            "verified": True,
            "utr": utr,
            "order_id": record["order_id"],
            "message": f"UTR #{utr} verified (Order {record['order_id']})! Your JARVIS PRO APK is unlocked.",
            "download_url": JARVIS_PRO_APK_URL,
            "storage": "sqlite+firestore" if mirrored else "sqlite",
        },
    )


@app.post("/api/assistant/chat")
def assistant_chat(payload: AssistantChatRequest) -> dict[str, Any]:
    live_reply = _call_gemini_live(payload)
    if live_reply:
        return {"reply": live_reply, "suggested_station": None, "source": "gemini"}
    reply, station = _rule_based_reply(payload)
    return {"reply": reply, "suggested_station": station, "source": "server-rules"}


@app.get("/api/whiteboard")
def get_whiteboard() -> dict[str, Any]:
    state = database.get_whiteboard("main")
    if not state:
        return {"board_id": "main", "image_data_url": None, "updated_at": None}
    return state


@app.post("/api/whiteboard")
def save_whiteboard(payload: WhiteboardRequest) -> dict[str, Any]:
    if not payload.image_data_url.startswith("data:image/"):
        return JSONResponse(status_code=400, content={"error": "Expected data:image/ URL"})  # type: ignore[return-value]
    saved = database.save_whiteboard(payload.image_data_url, updated_by=payload.updated_by)
    firestore_sync.mirror_whiteboard("main", {**saved, "image_data_url": payload.image_data_url})
    return {"status": "saved", **saved}


@app.post("/api/analytics/event")
def post_analytics_event(payload: AnalyticsEventRequest, request: Request) -> dict[str, Any]:
    event = database.log_visitor_event(
        event_type=payload.event_type,
        room=payload.room,
        detail=payload.detail,
        client_ip=_client_ip(request),
    )
    firestore_sync.mirror_event(event)
    return {"status": "logged", **event}


@app.get("/api/analytics/summary")
def analytics_summary() -> dict[str, Any]:
    return database.get_analytics_summary()
