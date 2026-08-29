"""WebSocket handler for real-time progress updates."""

from fastapi import WebSocket, WebSocketDisconnect
import logging
import json
import asyncio
from datetime import datetime

logger = logging.getLogger(__name__)

# Store active WebSocket connections per session
active_connections: dict = {}


async def handle_progress_connection(websocket: WebSocket, session_id: str):
    """Handle WebSocket connection for flashing progress."""
    await websocket.accept()
    logger.info(f"WebSocket connected for session {session_id}")

    if session_id not in active_connections:
        active_connections[session_id] = []

    active_connections[session_id].append(websocket)

    try:
        from app.api.flashing import flashing_sessions

        while True:
            # Send progress updates every second
            await asyncio.sleep(1)

            if session_id in flashing_sessions:
                session = flashing_sessions[session_id]
                progress_data = {
                    "session_id": session_id,
                    "status": session.get("status", "unknown"),
                    "stage": session.get("stage", ""),
                    "progress": session.get("progress", 0),
                    "message": session.get("message", ""),
                    "timestamp": datetime.now().isoformat(),
                }

                try:
                    await websocket.send_json(progress_data)
                except Exception as e:
                    logger.error(f"Error sending progress update: {e}")
                    break

                # Stop if session completed or failed
                if session.get("status") in ["completed", "failed", "cancelled"]:
                    await websocket.send_json({
                        **progress_data,
                        "message": "Connection closing...",
                    })
                    break
            else:
                # Session not found, send error and close
                await websocket.send_json({
                    "session_id": session_id,
                    "status": "error",
                    "message": "Session not found",
                    "timestamp": datetime.now().isoformat(),
                })
                break

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for session {session_id}")
    except Exception as e:
        logger.error(f"Error in WebSocket handler: {e}")
    finally:
        # Clean up connection
        if session_id in active_connections:
            active_connections[session_id].remove(websocket)
            if not active_connections[session_id]:
                del active_connections[session_id]


async def broadcast_progress(session_id: str, data: dict):
    """Broadcast progress update to all connected clients for a session."""
    if session_id not in active_connections:
        return

    disconnected_clients = []
    for connection in active_connections[session_id]:
        try:
            await connection.send_json(data)
        except Exception as e:
            logger.error(f"Error broadcasting to client: {e}")
            disconnected_clients.append(connection)

    # Remove disconnected clients
    for client in disconnected_clients:
        if session_id in active_connections:
            active_connections[session_id].remove(client)
