"""Optional Firestore mirror for JARVIS ROOM backend.

When firebase-admin is installed and GOOGLE_APPLICATION_CREDENTIALS or
FIREBASE_SERVICE_ACCOUNT_JSON is configured, verified UTR orders, whiteboard
snapshots, and analytics events are mirrored to Cloud Firestore automatically.
"""

from __future__ import annotations

import json
import os
from typing import Any

_firestore_client: Any = None
_initialized = False


def _get_client() -> Any:
    global _firestore_client, _initialized
    if _initialized:
        return _firestore_client
    _initialized = True

    try:
        import firebase_admin  # type: ignore
        from firebase_admin import credentials, firestore  # type: ignore
    except Exception:
        return None

    try:
        if not firebase_admin._apps:
            sa_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
            cred_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            if sa_json:
                cred = credentials.Certificate(json.loads(sa_json))
                firebase_admin.initialize_app(cred)
            elif cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                return None
        _firestore_client = firestore.client()
    except Exception:
        _firestore_client = None
    return _firestore_client


def is_firestore_enabled() -> bool:
    return _get_client() is not None


def mirror_utr_order(record: dict[str, Any]) -> bool:
    client = _get_client()
    if client is None:
        return False
    try:
        client.collection("jarvis_utr_orders").document(record["utr"]).set(record)
        return True
    except Exception:
        return False


def mirror_whiteboard(board_id: str, payload: dict[str, Any]) -> bool:
    client = _get_client()
    if client is None:
        return False
    try:
        client.collection("jarvis_whiteboard").document(board_id).set(payload)
        return True
    except Exception:
        return False


def mirror_event(event: dict[str, Any]) -> bool:
    client = _get_client()
    if client is None:
        return False
    try:
        client.collection("jarvis_analytics").add(event)
        return True
    except Exception:
        return False
