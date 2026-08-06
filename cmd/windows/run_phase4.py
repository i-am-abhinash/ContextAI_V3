import sys
import os
import asyncio
import time

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from internal.domain.events.bus import EventBus, DomainEvent
from internal.storage.sqlite_repo import SQLiteRepo
from internal.storage.kuzu_repo import KuzuRepo
from internal.engine.sync import SyncEngine
from internal.plugins.mock_fs import MockFSConnector

async def run_pipeline():
    print("Initializing ContextAI V3 Phase 4 (Sync Engine & Plugin SDK)...")
    
    # 1. Initialize DBs & Bus
    sqlite = SQLiteRepo('sqlite:///v3_metadata.db')
    kuzu_db = KuzuRepo('./v3_graph')
    bus = EventBus()
    
    # 2. Initialize Engines
    sync_engine = SyncEngine(bus, sqlite, kuzu_db)
    
    # 3. Initialize Plugin
    fs_plugin = MockFSConnector()
    await fs_plugin.connect({})
    
    print("\n--- SIMULATING PLUGIN WATCH INGESTION ---")
    # Plugin watches and yields a normalized KO
    async for normalized_ko in fs_plugin.watch():
        print(f"[PluginRunner] Received normalized payload from MockFS: {normalized_ko['id']}")
        await bus.publish(DomainEvent(
            name="KnowledgeObjectDiscovered",
            payload={"ko_id": normalized_ko['id'], "content": normalized_ko['content']}
        ))
        break # Just read one event for testing
        
    print("\n--- SIMULATING DOWNSTREAM SYNC (Windows -> Android) ---")
    # Simulate a context evolving which triggers the downstream sync preparation
    await bus.publish(DomainEvent(
        name="ContextEvolved",
        payload={"context_id": "ctx_002", "state": "MERGED"}
    ))
    
    # Let events propagate
    await asyncio.sleep(1)
    
    print("\n--- SIMULATING UPSTREAM CRDT ACTION (Android -> Windows) ---")
    # Simulate an Android client reconnecting and pushing a completed task action from the past
    past_timestamp = time.time() - 3600 # 1 hour ago
    await sync_engine.handle_upstream_crdt_action(
        action_id="act_555",
        action_type="TaskCompleted",
        timestamp=past_timestamp,
        data={"task_id": "task_123"}
    )
    
    # Simulate Android pushing an older conflict action
    very_past_timestamp = time.time() - 7200
    await sync_engine.handle_upstream_crdt_action(
        action_id="act_555", # Same action ID
        action_type="TaskUncompleted", # Conflicting older action
        timestamp=very_past_timestamp,
        data={"task_id": "task_123"}
    )
    
    await fs_plugin.disconnect()
    kuzu_db.close()
    print("\nPhase 4 execution complete! Sync delta pushed down, and CRDT conflicts resolved upstream.")

if __name__ == "__main__":
    asyncio.run(run_pipeline())
