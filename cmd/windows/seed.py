import sys
import os
import random
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from datetime import datetime
from internal.domain.context import Context, ContextState, ContextLifecycle, ContextMetrics, ContextIntelligence
from internal.domain.knowledge import Artifact
from internal.storage.sqlite_repo import SQLiteRepo
from internal.storage.kuzu_repo import KuzuRepo
from internal.storage.lance_repo import LanceRepo

def run_seed():
    print("Initializing ContextAI V3 Storage Layer...")
    
    # Init DBs
    sqlite = SQLiteRepo('sqlite:///v3_metadata.db')
    kuzu_db = KuzuRepo('./v3_graph')
    lance_db = LanceRepo('./v3_vector')
    
    # 1. Create Domain Models
    ctx = Context(
        id="ctx_001",
        name="Google Internship 2026",
        state=ContextState.GROWING,
        intelligence=ContextIntelligence(
            summary="Preparing for SWE internship interview.",
            goals=["Practice graphs", "Update resume"]
        )
    )
    
    resume_ko = Artifact(
        id="ko_resume_1",
        source_connector="local_fs",
        external_id="file_123",
        created_at=datetime.utcnow(),
        metadata={"path": "C:/Documents/Resume.pdf"},
        filename="Resume.pdf",
        mime_type="application/pdf",
        content="I am a software engineer...",
        file_size=1024
    )
    
    # 2. Save to SQLite (Metadata)
    print("Saving Context to SQLite...")
    sqlite.save_context(ctx.model_dump())
    
    # 3. Save to Kuzu (Graph)
    print("Saving Nodes and Edges to Kuzu...")
    kuzu_db.save_context_node(ctx.id, ctx.name, ctx.state.value)
    kuzu_db.save_ko_node(resume_ko.id, "Artifact", resume_ko.source_connector, resume_ko.metadata)
    kuzu_db.link_ko_to_context(resume_ko.id, ctx.id)
    
    # 4. Save to LanceDB (Vectors)
    print("Saving Embeddings to LanceDB...")
    dummy_vector = [random.random() for _ in range(128)]
    lance_db.save_embedding(resume_ko.id, resume_ko.content, dummy_vector)
    
    # Clean up
    kuzu_db.close()
    print("Seed complete! Hybrid storage layer is fully operational.")

if __name__ == "__main__":
    run_seed()
