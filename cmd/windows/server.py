import sys
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()
import json
from typing import Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pydantic import BaseModel
from contextlib import asynccontextmanager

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
from internal.search.hybrid import HybridSearchEngine
from internal.plugins.fs_watcher import FSWatcherConnector
from internal.plugins.email_connector import EmailConnector
from internal.plugins.llm import LocalLLMConnector

# Global instances
bus = EventBus()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(BASE_DIR)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

sqlite_db = SQLiteRepo(f'sqlite:///{os.path.join(DATA_DIR, "v3_metadata.db")}')
kuzu_db = KuzuRepo(os.path.join(DATA_DIR, "v3_graph_v3"))
try:
    kuzu_db.conn.execute("MATCH (c:Context) WHERE c.id STARTS WITH 'ctx_auto_' DETACH DELETE c")
    print("Cleaned up old ctx_auto contexts from Kuzu.")
except Exception as e:
    print(f"Failed to cleanup ctx_auto: {e}")
    
lance_db = LanceRepo(os.path.join(DATA_DIR, "v3_vector_v2"))
ai = AIOrchestrator()
ontology = OntologyEngine()
llm = LocalLLMConnector()

# Initialize Engines
rel_engine = RelationshipEngine(bus, kuzu_db, lance_db, ai)
evo_engine = ContextEvolutionEngine(bus, sqlite_db, kuzu_db)
reasoning_engine = ReasoningEngine(bus, ontology)
notif_engine = NotificationEngine(bus)
search_engine = HybridSearchEngine(ai, kuzu_db, lance_db, ontology)
sync_engine = SyncEngine(bus, sqlite_db, kuzu_db)

active_websockets = []
fs_plugin = None
fs_task = None
email_plugin = None
email_task = None

async def run_email_watcher():
    global email_plugin
    if not email_plugin or not email_plugin.service:
        return
        
    async for normalized_ko in email_plugin.watch():
        print(f"\n[Gateway] Yielded real normalized payload from EmailConnector: {normalized_ko['id']}")
        kuzu_db.save_ko_node(
            normalized_ko['id'], 
            normalized_ko['type'], 
            normalized_ko['source_connector'], 
            normalized_ko['metadata'],
            normalized_ko.get('external_id', ''),
            normalized_ko.get('importance_score', 0.0)
        )
        await bus.publish(DomainEvent(
            name="KnowledgeObjectDiscovered",
            payload={"ko_id": normalized_ko['id'], "content": normalized_ko['content'], "type": normalized_ko['type']}
        ))

async def run_fs_watcher(path: str):
    global fs_plugin
    fs_plugin = FSWatcherConnector(watch_dir=path)
    await fs_plugin.connect({})
    
    print(f"[Gateway] FSWatcher running on {path}")
    async for normalized_ko in fs_plugin.watch():
        print(f"\n[Gateway] Yielded real normalized payload from FS Watcher: {normalized_ko['id']}")
        kuzu_db.save_ko_node(
            normalized_ko["id"],
            normalized_ko["type"],
            normalized_ko.get("source_connector", "unknown"),
            normalized_ko.get("metadata", {}),
            normalized_ko.get('external_id', ''),
            normalized_ko.get('importance_score', 0.0)
        )
        await bus.publish(DomainEvent(
            name="KnowledgeObjectDiscovered",
            payload={"ko_id": normalized_ko['id'], "content": normalized_ko['content'], "type": normalized_ko['type']}
        ))

async def broadcast_ws_event(event: DomainEvent):
    for ws in active_websockets:
        try:
            await ws.send_json({"event": event.name, "payload": event.payload})
        except:
            pass

@asynccontextmanager
async def lifespan(app: FastAPI):
    global fs_task, email_task, email_plugin
    # Hook into event bus to broadcast interesting events to UI
    def on_event(evt: DomainEvent):
        if evt.name in ["ContextEvolved", "NotificationRequired"]:
            asyncio.create_task(broadcast_ws_event(evt))
            
    bus.subscribe("ContextEvolved", on_event)
    bus.subscribe("NotificationRequired", on_event)
    
    # Load folders from DB
    global watched_folders_list
    watched_folders_list = sqlite_db.get_folders()
    
    # Only start fs_watcher if we have folders
    for folder in watched_folders_list:
        fs_task = asyncio.create_task(run_fs_watcher(folder))
        
    # Load Gmail token
    token_json = sqlite_db.get_value("gmail_token")
    token_data = json.loads(token_json) if token_json else None
    
    # Initialize Email Connector
    client_id = os.environ.get("GOOGLE_CLIENT_ID")
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")
    
    email_plugin = EmailConnector(token_data=token_data, client_id=client_id, client_secret=client_secret)
    success = await email_plugin.connect()
    
    if success:
        email_task = asyncio.create_task(run_email_watcher())
    
    yield
    
    if fs_task:
        fs_task.cancel()
        
    if email_plugin:
        await email_plugin.disconnect()
    if email_task:
        email_task.cancel()

app = FastAPI(title="ContextAI V3 Engine API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow Vite UI
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SearchQuery(BaseModel):
    query: str

@app.get("/api/contexts")
async def get_contexts():
    """Retrieve all emergent contexts by querying Kuzu Graph DB."""
    # Query Kuzu for all nodes of label Context
    query = "MATCH (c:Context) RETURN c;"
    try:
        results = kuzu_db.conn.execute(query)
        contexts = []
        while results.has_next():
            row = results.get_next()
            node = row[0]
            # Convert kuzu node object to dict
            ctx_data = {
                "id": node.get('id', 'Unknown'),
                "name": node.get('id', 'Unknown'), # Fallback if we don't have a specific name
                "state": node.get('state', 'UNKNOWN')
            }
            contexts.append(ctx_data)
        
        # Format names to look pretty for the UI
        for c in contexts:
            c["name"] = f"Emergent {c['id'][:8]}" if c["id"].startswith("ctx_") else c["id"]
            
        # Fetch some recent activity for Dashboard's "What Matters Now"
        recent_query = "MATCH (k:KnowledgeObject) RETURN k LIMIT 5;"
        recent_res = kuzu_db.conn.execute(recent_query)
        today = []
        while recent_res.has_next():
            row = recent_res.get_next()
            node = row[0]
            import json
            try:
                meta = json.loads(node.get('metadata', '{}'))
            except:
                meta = {}
            today.append({
                "id": node.get('id', ''),
                "title": meta.get('subject', meta.get('title', meta.get('filename', node.get('source', 'Document')))),
                "type": node.get('type', 'file'),
                "time": "Just now",
                "project": "Workspace Engine",
                "action": "View"
            })
            
        # Basic opportunity detection: search graph for emails sorted by importance
        upcoming = []
        seen_titles = set()
        opp_query = "MATCH (k:KnowledgeObject) WHERE k.type = 'Email' AND k.importance_score > 0.0 RETURN k ORDER BY k.importance_score DESC LIMIT 20"
        try:
            opp_res = kuzu_db.conn.execute(opp_query)
            
            while opp_res.has_next() and len(upcoming) < 5:
                row = opp_res.get_next()
                node = row[0]
                meta = json.loads(node.get('metadata', '{}'))
                title = meta.get('subject', 'Detected Opportunity')
                
                if title in seen_titles:
                    continue
                seen_titles.add(title)
                
                upcoming.append({
                    "id": node.get('id', ''),
                    "title": title,
                    "type": "opportunity",
                    "time": "Soon",
                    "project": "Workspace Engine",
                    "action": "Review",
                    "importance_score": node.get('importance_score', 0.0),
                    "external_id": node.get('external_id', '')
                })
        except Exception as e:
            pass
            
        return {"contexts": contexts, "today": today, "upcoming": upcoming, "flagged": []}
    except Exception as e:
        print(f"Failed to fetch contexts: {e}")
        return {"contexts": [], "today": [], "upcoming": [], "flagged": []}

class ContextRequest(BaseModel):
    name: str

@app.post("/api/contexts")
async def create_context(req: ContextRequest):
    """Manually create a new workspace/context."""
    import uuid
    ctx_id = f"ctx_manual_{str(uuid.uuid4())[:8]}"
    try:
        kuzu_db.save_context_node(ctx_id, req.name, "MANUAL")
        return {"status": "success", "id": ctx_id, "name": req.name}
    except Exception as e:
        print(f"Failed to create context: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    """Retrieve items for a specific emergent context."""
    query = "MATCH (k:KnowledgeObject)-[:BELONGS_TO]->(c:Context {id: $id}) RETURN k;"
    try:
        results = kuzu_db.conn.execute(query, {"id": project_id})
        items = []
        while results.has_next():
            row = results.get_next()
            node = row[0]
            # Parse metadata
            import json
            try:
                meta = json.loads(node.get('metadata', '{}'))
            except:
                meta = {}
            
            item = {
                "id": node.get('id', ''),
                "type": node.get('type', 'file'),
                "title": meta.get('subject', meta.get('title', meta.get('filename', node.get('source', 'Unknown Document')))),
                "date": meta.get('date', "Recently"),
                "context": f"Matched into semantic cluster {project_id[:8]}"
            }
            # Adjust type for the frontend
            if item["type"] == "email":
                pass
            else:
                item["type"] = "file"
                
            items.append(item)
            
        project_name = f"Emergent {project_id[:8]}" if project_id.startswith("ctx_") else project_id
        return {"project": {"id": project_id, "name": project_name}, "items": items}
    except Exception as e:
        print(f"Failed to fetch project {project_id}: {e}")
        return {"project": None, "items": []}

class OpenUrlRequest(BaseModel):
    url: str

@app.post("/api/open-url")
async def open_url(req: OpenUrlRequest):
    import webbrowser
    webbrowser.open(req.url)
    return {"status": "ok"}

@app.get("/api/cleanup")
async def get_cleanup():
    """Return items suggested for cleanup (true content duplicates)."""
    try:
        query = "MATCH (k:KnowledgeObject) WHERE k.type = 'Artifact' RETURN k.id, k.external_id, k.metadata;"
        results = kuzu_db.conn.execute(query)
        hash_map = {}
        
        while results.has_next():
            row = results.get_next()
            ko_id, path, meta_str = row[0], row[1], row[2]
            try:
                meta = json.loads(meta_str)
            except:
                continue
                
            content_hash = meta.get("content_hash")
            if not content_hash:
                continue
                
            if content_hash not in hash_map:
                hash_map[content_hash] = []
                
            hash_map[content_hash].append({
                "ko_id": ko_id,
                "path": path,
                "size": meta.get("size", 0),
                "mtime": meta.get("mtime", 0)
            })
            
        items = []
        group_id = 0
        for h, files in hash_map.items():
            if len(files) > 1:
                items.append({
                    "id": f"group_{group_id}",
                    "hash": h,
                    "type": "duplicate_group",
                    "title": f"Duplicate Content: {len(files)} files",
                    "copies": files
                })
                group_id += 1
                
        return {"items": items}
    except Exception as e:
        print(f"Failed cleanup query: {e}")
        return {"items": []}

class CleanupAction(BaseModel):
    ko_ids: list[str]

import shutil
import os

@app.post("/api/cleanup/keep")
async def cleanup_keep(req: CleanupAction):
    # 'Keep' just ignores them from the UI, but in a real app might mark them in DB.
    return {"status": "ok"}

@app.post("/api/cleanup/archive")
async def cleanup_archive(req: CleanupAction):
    archive_dir = os.path.join(DATA_DIR, "archive")
    os.makedirs(archive_dir, exist_ok=True)
    
    for ko_id in req.ko_ids:
        query = "MATCH (k:KnowledgeObject {id: $id}) RETURN k.external_id"
        res = kuzu_db.conn.execute(query, {"id": ko_id})
        if res.has_next():
            path = res.get_next()[0]
            if os.path.exists(path):
                filename = os.path.basename(path)
                dest = os.path.join(archive_dir, f"{ko_id}_{filename}")
                try:
                    shutil.move(path, dest)
                except Exception as e:
                    print(f"Failed to move {path} to archive: {e}")
                    
        # Remove from Graph
        kuzu_db.conn.execute("MATCH (k:KnowledgeObject {id: $id}) DETACH DELETE k", {"id": ko_id})
    return {"status": "ok"}

@app.post("/api/cleanup/delete")
async def cleanup_delete(req: CleanupAction):
    for ko_id in req.ko_ids:
        query = "MATCH (k:KnowledgeObject {id: $id}) RETURN k.external_id"
        res = kuzu_db.conn.execute(query, {"id": ko_id})
        if res.has_next():
            path = res.get_next()[0]
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception as e:
                    print(f"Failed to delete {path}: {e}")
                    
        # Remove from Graph
        kuzu_db.conn.execute("MATCH (k:KnowledgeObject {id: $id}) DETACH DELETE k", {"id": ko_id})
    return {"status": "ok"}

@app.post("/api/search")
async def search(req: SearchQuery):
    """Execute Intent-Aware Hybrid Search."""
    results = await search_engine.search(req.query)
    return results

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "v3"}

class ChatRequest(BaseModel):
    query: str
    context_id: Optional[str] = None

@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    """
    Takes a user query, optionally scopes it to a context_id,
    performs a hybrid search for relevant context, constructs a prompt,
    and streams the LLM response back.
    """
    # 1. Fetch relevant context
    results = await search_engine.search(req.query)
    
    # Extract text from results to form context
    context_texts = []
    for r in results.get("results", [])[:3]:
        context_texts.append(f"Source: {r.get('title')}\nContent: {r.get('context')}")
    
    context_str = "\n\n".join(context_texts) if context_texts else "No context found."
    
    prompt = f"User Query: {req.query}\nContext ID: {req.context_id}\n\nRelevant Information:\n{context_str}\n\nPlease analyze."
    
    # 2. Return a streaming response
    return StreamingResponse(
        ai.generate_stream(prompt),
        media_type="text/event-stream"
    )

@app.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_websockets.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_websockets.remove(websocket)

watched_folders_list = []

@app.post("/api/sync")
async def trigger_sync():
    """Trigger a manual sync."""
    # In a real app this would trigger background workers
    return {"status": "success"}

@app.get("/api/sync/progress")
async def get_sync_progress():
    """Get the progress of the current sync."""
    # We don't have a real progress tracker, so we return idle
    return {"status": "idle", "current": 0, "total": 0}

@app.get("/api/connections")
async def get_connections():
    is_connected = False
    if email_plugin and getattr(email_plugin, "_running", False):
        is_connected = True
    elif email_plugin and getattr(email_plugin, "service", None):
        is_connected = True
    return {
        "gmail_connected": is_connected,
        "watched_folders": watched_folders_list
    }

class FolderRequest(BaseModel):
    path: str

@app.post("/api/folders")
async def add_folder(req: FolderRequest):
    if req.path not in watched_folders_list:
        watched_folders_list.append(req.path)
        sqlite_db.add_folder(req.path)
        # Start a new watcher for this folder
        asyncio.create_task(run_fs_watcher(req.path))
    return {"status": "success", "folders": watched_folders_list}

@app.delete("/api/folders")
async def remove_folder(req: FolderRequest):
    if req.path in watched_folders_list:
        watched_folders_list.remove(req.path)
        sqlite_db.remove_folder(req.path)
        # In a full implementation, we would cancel the corresponding FSWatcher task
    return {"status": "success", "folders": watched_folders_list}

@app.post("/api/auth/gmail/connect")
async def connect_gmail():
    global email_task, email_plugin
    
    if email_task:
        email_task.cancel()
        
    # Email plugin already instantiated in lifespan with ID/Secret
    success = await email_plugin.connect()
    
    if not success:
        return {"status": "error", "message": "Failed to connect or authorize via Google OAuth2."}
        
    # Save token for next startup
    token_json = email_plugin.get_token_json()
    if token_json:
        sqlite_db.set_value("gmail_token", token_json)
        
    email_task = asyncio.create_task(run_email_watcher())
    return {"status": "success"}

@app.post("/api/auth/gmail/disconnect")
async def disconnect_gmail():
    global email_plugin
    if email_plugin:
        await email_plugin.disconnect()
        sqlite_db.delete_value("gmail_token")
    return {"status": "success"}



if __name__ == "__main__":
    print("Starting ContextAI V3 Engine API on port 8000...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
