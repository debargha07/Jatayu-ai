import asyncio
import json
from typing import Dict, Any, AsyncGenerator
import logging

logger = logging.getLogger(__name__)

class EventBroadcaster:
    """Pub/sub event broadcaster for Server-Sent Events (SSE) streaming."""
    def __init__(self):
        self._listeners: Dict[str, list[asyncio.Queue]] = {}

    def subscribe(self, project_id: str) -> asyncio.Queue:
        queue = asyncio.Queue()
        if project_id not in self._listeners:
            self._listeners[project_id] = []
        self._listeners[project_id].append(queue)
        return queue

    def unsubscribe(self, project_id: str, queue: asyncio.Queue):
        if project_id in self._listeners and queue in self._listeners[project_id]:
            self._listeners[project_id].remove(queue)
            if not self._listeners[project_id]:
                del self._listeners[project_id]

    async def broadcast(self, project_id: str, event_data: Dict[str, Any]):
        """Publish event to all subscribers of this project."""
        if project_id in self._listeners:
            for q in self._listeners[project_id]:
                await q.put(event_data)

broadcaster = EventBroadcaster()

