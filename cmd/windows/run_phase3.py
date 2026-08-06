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
from internal.search.hybrid import HybridSearchEngine
import json

async def run_pipeline():
    print("Initializing ContextAI V3 Phase 3 (Reasoning & Search)...")
    
    # 1. Initialize Storage
    sqlite = SQLiteRepo('sqlite:///v3_metadata.db')
    kuzu_db = KuzuRepo('./v3_graph')
    lance_db = LanceRepo('./v3_vector')
    
    # 2. Initialize Core Bus & AI
    bus = EventBus()
    ai = AIOrchestrator()
    ontology = OntologyEngine()
    
    # 3. Initialize Engines
    reasoning_engine = ReasoningEngine(bus, ontology)
    notif_engine = NotificationEngine(bus)
    search_engine = HybridSearchEngine(ai, kuzu_db, lance_db, ontology)
    
    print("\n--- SIMULATING REASONING RULE TRIGGER ---")
    # Simulate a Context evolving by receiving an OfferLetter
    await bus.publish(DomainEvent(
        name="ContextEvolved",
        payload={"context_id": "ctx_001", "state": "GROWING"}
    ))
    
    # Wait for the async events (Reasoning -> Notification) to propagate
    await asyncio.sleep(1)
    
    print("\n--- SIMULATING HYBRID INTENT SEARCH ---")
    results = await search_engine.search("Find my Google internship offer letter")
    print(json.dumps(results, indent=2))
    
    # Clean up
    kuzu_db.close()
    print("\nPhase 3 execution complete! Reasoning triggered a notification, and Search returned explainable graph results.")

if __name__ == "__main__":
    asyncio.run(run_pipeline())
