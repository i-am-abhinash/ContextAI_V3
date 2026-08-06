import asyncio
from typing import Callable, Dict, List, Any
from pydantic import BaseModel

class DomainEvent(BaseModel):
    name: str
    payload: Dict[str, Any]

class EventBus:
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_name: str, callback: Callable):
        if event_name not in self._subscribers:
            self._subscribers[event_name] = []
        self._subscribers[event_name].append(callback)

    async def publish(self, event: DomainEvent):
        print(f"[EventBus] Emitting event: {event.name}")
        if event.name in self._subscribers:
            for callback in self._subscribers[event.name]:
                if asyncio.iscoroutinefunction(callback):
                    await callback(event)
                else:
                    callback(event)
