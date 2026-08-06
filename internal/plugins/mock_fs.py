import asyncio
import uuid
import datetime
from typing import AsyncGenerator, Dict, Any
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from pkg.plugins.sdk import Connector

class MockFSConnector(Connector):
    """
    A mock implementation of a Local File System watcher.
    """
    
    async def connect(self, auth_credentials: Dict[str, str]) -> bool:
        print("[MockFS] Connected to Local File System.")
        return True

    async def sync(self, since_timestamp: float) -> AsyncGenerator[Dict[str, Any], None]:
        # Not implemented for this mock
        yield {}

    async def watch(self) -> AsyncGenerator[Dict[str, Any], None]:
        print("[MockFS] Watching for file changes...")
        await asyncio.sleep(1) # Simulate waiting for a file change
        
        # Simulate discovering a file
        raw_file_event = {
            "path": "C:/Users/Test/Downloads/FlightTicket.pdf",
            "size": 1024,
            "created": datetime.datetime.utcnow().isoformat(),
            "content_preview": "Your flight to San Francisco departs at 8:00 AM."
        }
        yield self.normalize(raw_file_event)

    def normalize(self, raw_payload: Any) -> Dict[str, Any]:
        """Convert raw FS event into a standardized KnowledgeObject dict."""
        return {
            "id": f"ko_fs_{str(uuid.uuid4())[:8]}",
            "type": "Artifact",
            "source_connector": "local_fs",
            "external_id": raw_payload["path"],
            "metadata": {
                "path": raw_payload["path"],
                "size": raw_payload["size"]
            },
            "content": raw_payload["content_preview"]
        }

    async def disconnect(self) -> None:
        print("[MockFS] Disconnected.")
