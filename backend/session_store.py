"""Session State Store and Event Streaming Queue."""

import asyncio
import logging
from typing import Dict, Optional, Any, List
from datetime import datetime, timezone

from backend.models.dashboard import DashboardPayload
from backend.models.paper import Paper
from backend.security.registry import SessionPaperRegistry
from backend.security.citation_firewall import CitationFirewall

logger = logging.getLogger("SessionStore")


class ResearchSession:
    """Represents a live research investigation session."""

    def __init__(self, session_id: str, query: str = ""):
        self.session_id: str = session_id
        self.query: str = query
        self.created_at: str = datetime.now(timezone.utc).isoformat()
        self.registry: SessionPaperRegistry = SessionPaperRegistry(session_id)
        self.firewall: CitationFirewall = CitationFirewall(self.registry)
        self.payload: Optional[DashboardPayload] = None
        self.status: str = "initialized"
        self.status_message: str = "Session initialized"
        self.mode: str = "orchestrate"
        self.events_queue: asyncio.Queue = asyncio.Queue()

    async def emit_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Enqueue real-time event for SSE delivery."""
        payload = {
            "type": event_type,
            "session_id": self.session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": data
        }
        await self.events_queue.put(payload)


class SessionStore:
    """In-memory store of all active sessions."""

    def __init__(self):
        self._sessions: Dict[str, ResearchSession] = {}

    def get_or_create(self, session_id: str, query: str = "") -> ResearchSession:
        """Retrieve existing session or create a new one."""
        if session_id not in self._sessions:
            self._sessions[session_id] = ResearchSession(session_id=session_id, query=query)
        elif query and not self._sessions[session_id].query:
            self._sessions[session_id].query = query
        return self._sessions[session_id]

    def get(self, session_id: str) -> Optional[ResearchSession]:
        """Get an existing session."""
        return self._sessions.get(session_id)

    def list_sessions(self) -> List[str]:
        """List active session IDs."""
        return list(self._sessions.keys())


# Singleton session store
session_store = SessionStore()
