import sys
import os
import asyncio
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from internal.domain.events.bus import EventBus, DomainEvent
from internal.domain.knowledge import Artifact
from internal.storage.sqlite_repo import SQLiteRepo
from internal.storage.kuzu_repo import KuzuRepo
from internal.storage.lance_repo import LanceRepo
from internal.ai.orchestrator import AIOrchestrator
from internal.engine.relationship import RelationshipEngine
from internal.engine.context_evolution import ContextEvolutionEngine

async def run_pipeline():
    print("Initializing ContextAI V3 Phase 2 (Event-Driven Engines)...")
    
    # 1. Initialize Storage
    sqlite = SQLiteRepo('sqlite:///v3_metadata.db')
    kuzu_db = KuzuRepo('./v3_graph')
    lance_db = LanceRepo('./v3_vector')
    
    # 2. Initialize Core Bus & AI
    bus = EventBus()
    ai = AIOrchestrator()
    
    # 3. Initialize Engines (they auto-subscribe to the bus)
    rel_engine = RelationshipEngine(bus, kuzu_db, lance_db, ai)
    evo_engine = ContextEvolutionEngine(bus, sqlite, kuzu_db)
    
    print("\n--- SIMULATING FILE INGESTION ---")
    
    # Simulate the Ingestion Gateway discovering a new file and extracting it.
    mock_pdf = Artifact(
        id="ko_pdf_99",
        source_connector="local_fs",
        external_id="file_999",
        created_at=datetime.utcnow(),
        filename="OfferLetter.pdf",
        mime_type="application/pdf",
        content="Congratulations, we are offering you the Software Engineering Internship at Google.",
        file_size=2048
    )
    
    # Manually save the KO node to Kuzu (Normally done by Ingestion Engine)
    kuzu_db.save_ko_node(mock_pdf.id, "Artifact", mock_pdf.source_connector, mock_pdf.metadata)
    
    # Publish the discovery event
    await bus.publish(DomainEvent(
        name="KnowledgeObjectDiscovered",
        payload={"ko_id": mock_pdf.id, "content": mock_pdf.content}
    ))
    
    # Wait for the async events to propagate
    await asyncio.sleep(2)
    
    # Clean up
    kuzu_db.close()
    print("\nPhase 2 execution complete! Check output for event domino effect.")

if __name__ == "__main__":
    asyncio.run(run_pipeline())
