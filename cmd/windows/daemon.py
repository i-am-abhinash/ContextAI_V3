import sys
import os
import asyncio

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from internal.domain.events.bus import EventBus, DomainEvent
from internal.storage.sqlite_repo import SQLiteRepo
from internal.storage.kuzu_repo import KuzuRepo
from internal.storage.lance_repo import LanceRepo
from internal.ai.orchestrator import AIOrchestrator
from internal.engine.ontology import OntologyEngine
from internal.engine.reasoning import ReasoningEngine
from internal.engine.notifications import NotificationEngine
from internal.engine.relationship import RelationshipEngine
from internal.engine.context_evolution import ContextEvolutionEngine
from internal.engine.sync import SyncEngine

from internal.plugins.fs_watcher import FSWatcherConnector

async def run_daemon():
    print("Initializing ContextAI V3 Ingestion Daemon...")
    
    # 1. Initialize Storage
    sqlite = SQLiteRepo('sqlite:///v3_metadata.db')
    kuzu_db = KuzuRepo('./v3_graph')
    lance_db = LanceRepo('./v3_vector')
    
    # 2. Initialize Core Bus & AI
    bus = EventBus()
    ai = AIOrchestrator()
    ontology = OntologyEngine()
    
    # 3. Initialize Engines
    rel_engine = RelationshipEngine(bus, kuzu_db, lance_db, ai)
    evo_engine = ContextEvolutionEngine(bus, sqlite, kuzu_db)
    reasoning_engine = ReasoningEngine(bus, ontology)
    notif_engine = NotificationEngine(bus)
    sync_engine = SyncEngine(bus, sqlite, kuzu_db)
    
    # 4. Initialize Real Connectors
    dropzone_path = r"D:\ContextAI_Dropzone"
    fs_plugin = FSWatcherConnector(watch_dir=dropzone_path)
    
    await fs_plugin.connect({})
    
    print("\n--- INGESTION GATEWAY ACTIVE ---")
    print(f"Drop any .txt, .md, or .pdf file into {dropzone_path} to see it ingested live.")
    
    # Start watching asynchronously
    async for normalized_ko in fs_plugin.watch():
        print(f"\n[IngestionGateway] Yielded real normalized payload from FS Watcher: {normalized_ko['id']}")
        
        # Manually save the KO node to Kuzu (Normally handled by a persistence layer, but we do it here)
        kuzu_db.save_ko_node(
            normalized_ko['id'], 
            normalized_ko['type'], 
            normalized_ko['source_connector'], 
            normalized_ko['metadata']
        )
        
        # Publish the discovery event to trigger the entire pipeline
        await bus.publish(DomainEvent(
            name="KnowledgeObjectDiscovered",
            payload={"ko_id": normalized_ko['id'], "content": normalized_ko['content']}
        ))

if __name__ == "__main__":
    try:
        asyncio.run(run_daemon())
    except KeyboardInterrupt:
        print("\nDaemon shutting down...")
