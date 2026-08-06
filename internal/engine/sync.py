import time
import json
from internal.domain.events.bus import EventBus, DomainEvent
from internal.storage.sqlite_repo import SQLiteRepo
from internal.storage.kuzu_repo import KuzuRepo

class SyncEngine:
    """
    Manages the CRDT bridge between Windows and Android.
    - Windows -> Android: Unidirectional processed Context graph snapshots.
    - Android <-> Windows: Bidirectional LWW CRDT for User Actions (e.g. dismissing notifications).
    """
    def __init__(self, event_bus: EventBus, sqlite_db: SQLiteRepo, kuzu_db: KuzuRepo):
        self.bus = event_bus
        self.sqlite = sqlite_db
        self.kuzu = kuzu_db
        
        self.bus.subscribe("ContextEvolved", self.prepare_downstream_sync)
        
        # Simple local transaction log for LWW CRDT
        self.action_log = {} 

    async def prepare_downstream_sync(self, event: DomainEvent):
        """When a Context evolves, prepare a processed payload for Android."""
        context_id = event.payload["context_id"]
        print(f"[SyncEngine] Preparing downstream sync delta for Context: {context_id}")
        
        # In reality, query SQLite for Context metadata and Kuzu for KO summaries.
        # Create a clean, flat JSON payload for Android to consume without running graph algorithms.
        sync_payload = {
            "type": "CONTEXT_SNAPSHOT",
            "context_id": context_id,
            "timestamp": time.time(),
            "data": {
                "state": event.payload["state"],
                "graph_preview": "Contains highly connected Documents and Events."
            }
        }
        
        # In a production environment, this would be pushed via WebSocket to Android.
        print(f"[SyncEngine] >>> Payload ready for Android Sync: {json.dumps(sync_payload)}")

    async def handle_upstream_crdt_action(self, action_id: str, action_type: str, timestamp: float, data: dict):
        """
        Handle a CRDT User Action coming from Android (e.g. they completed a task while offline).
        Implements a simple Last-Write-Wins (LWW) resolver.
        """
        print(f"[SyncEngine] Received upstream action from Android: {action_type} (Timestamp: {timestamp})")
        
        existing_action = self.action_log.get(action_id)
        if not existing_action or timestamp > existing_action["timestamp"]:
            # LWW strategy: The newer timestamp wins
            self.action_log[action_id] = {
                "action_type": action_type,
                "timestamp": timestamp,
                "data": data
            }
            print(f"[SyncEngine] CRDT merged. Applied {action_type} successfully.")
            
            # Fire an internal event so Windows engines can react to Android user behavior
            await self.bus.publish(DomainEvent(
                name="UserActionSynced",
                payload={"action_type": action_type, "data": data}
            ))
        else:
            print(f"[SyncEngine] CRDT conflict resolved: Ignored stale upstream action (Local timestamp {existing_action['timestamp']} is newer).")
