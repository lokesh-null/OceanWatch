"""
OceanWatch — FastAPI Application Entry Point

Production-grade ocean hazard reporting platform backend.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import auth, reports, alerts, responses, analytics, precautions, notifications, search, users, health
from app.config.settings import get_settings
from app.database.session import close_db, init_db
from app.middleware.logging_middleware import RequestLoggingMiddleware
from app.middleware.rate_limiter import RateLimiterMiddleware
from app.realtime.websocket_manager import ws_manager
from app.realtime.events import WSEventType, create_ws_event
from app.utils.security import decode_token

settings = get_settings()

# ── Logging Configuration ────────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("oceanwatch")


# ── Lifespan ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    logger.info(f"🌊 {settings.APP_NAME} v{settings.APP_VERSION} starting...")
    logger.info(f"   Environment: {settings.ENVIRONMENT}")
    logger.info(f"   Debug: {settings.DEBUG}")

    # Initialize database
    await init_db()
    logger.info("   Database initialized ✓")

    # Create media directory
    import os
    os.makedirs(settings.LOCAL_MEDIA_DIR, exist_ok=True)
    logger.info("   Media storage ready ✓")

    logger.info(f"🌊 {settings.APP_NAME} ready! Listening for hazard reports...")

    yield

    # Shutdown
    logger.info(f"🌊 {settings.APP_NAME} shutting down...")
    await close_db()
    logger.info("   Database connections closed ✓")


# ── Application Factory ──────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Crowdsourced Ocean Hazard Reporting Platform — "
        "Real-time incident management, authority validation, and response coordination."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ── Middleware Stack ─────────────────────────────────────────────────────

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-Response-Time", "X-RateLimit-Limit", "X-RateLimit-Remaining"],
)

# Rate Limiting
app.add_middleware(RateLimiterMiddleware)

# Request Logging
app.add_middleware(RequestLoggingMiddleware)

# ── API Routes ───────────────────────────────────────────────────────────
API_PREFIX = settings.API_PREFIX

app.include_router(health.router)
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(reports.router, prefix=API_PREFIX)
app.include_router(alerts.router, prefix=API_PREFIX)
app.include_router(responses.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)
app.include_router(precautions.router, prefix=API_PREFIX)
app.include_router(notifications.router, prefix=API_PREFIX)
app.include_router(search.router, prefix=API_PREFIX)
app.include_router(users.router, prefix=API_PREFIX)

# ── Static Media Files ───────────────────────────────────────────────────
try:
    app.mount("/media", StaticFiles(directory=settings.LOCAL_MEDIA_DIR), name="media")
except Exception:
    pass  # Directory might not exist yet at import time


# ── WebSocket Endpoint ───────────────────────────────────────────────────
@app.websocket("/ws/{token}")
async def websocket_endpoint(websocket: WebSocket, token: str):
    """
    WebSocket connection for real-time updates.
    Authenticates via JWT token in the URL path.
    """
    # Validate token
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid token")
        return

    user_id = payload.get("sub")
    role = payload.get("role")

    if not user_id:
        await websocket.close(code=4001, reason="Invalid token")
        return

    # Connect
    await ws_manager.connect(websocket, user_id)

    # Join role-based rooms
    ws_manager.join_room(user_id, f"role:{role}")
    if role == "response_team":
        ws_manager.join_room(user_id, "response_teams")
    if role in ("authority", "admin"):
        ws_manager.join_room(user_id, "authorities")

    # Send acknowledgment
    ack = create_ws_event(WSEventType.CONNECTION_ACK, {
        "user_id": user_id,
        "role": role,
        "active_connections": ws_manager.active_count,
    })
    await ws_manager.send_personal(user_id, ack)

    try:
        while True:
            # Listen for client messages (e.g., room subscriptions)
            data = await websocket.receive_json()
            action = data.get("action")

            if action == "join_room":
                room = data.get("room")
                if room:
                    ws_manager.join_room(user_id, room)
            elif action == "leave_room":
                room = data.get("room")
                if room:
                    ws_manager.leave_room(user_id, room)
            elif action == "ping":
                await ws_manager.send_personal(user_id, {"event": "pong"})

    except WebSocketDisconnect:
        ws_manager.disconnect(user_id)
    except Exception:
        ws_manager.disconnect(user_id)
