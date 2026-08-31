import os
import hashlib
import asyncio
from typing import AsyncGenerator, Dict, Any
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pkg.plugins.sdk import Connector
import PyPDF2
from internal.storage.sqlite_repo import SQLiteRepo
from concurrent.futures import ThreadPoolExecutor

SUPPORTED_EXTS = ('.txt', '.pdf', '.md', '.py', '.js', '.ts', '.jsx', '.tsx', '.json', '.csv', '.html', '.css')

def _compute_file_hash_sync(file_path: str) -> str:
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

class FileHandler(FileSystemEventHandler):
    def __init__(self, loop, queue):
        self.loop = loop
        self.queue = queue
        
    def on_created(self, event):
        if event.is_directory:
            return
        if event.src_path.lower().endswith(SUPPORTED_EXTS):
            print(f"[FSWatcher] New file detected: {event.src_path}")
            asyncio.run_coroutine_threadsafe(self.queue.put(event.src_path), self.loop)
            
    def on_modified(self, event):
        if event.is_directory:
            return
        if event.src_path.lower().endswith(SUPPORTED_EXTS):
            print(f"[FSWatcher] File modified: {event.src_path}")
            asyncio.run_coroutine_threadsafe(self.queue.put(event.src_path), self.loop)

class FSWatcherConnector(Connector):
    def __init__(self, watch_dir: str):
        self.watch_dir = watch_dir
        self.observer = Observer()
        self.queue = asyncio.Queue()
        self.db = SQLiteRepo('sqlite:///contextai.db')
        self.thread_pool = ThreadPoolExecutor(max_workers=4)
        
    async def connect(self, auth_credentials: Dict[str, str]) -> bool:
        if not os.path.exists(self.watch_dir):
            os.makedirs(self.watch_dir)
        print(f"[FSWatcher] Connected and bound to directory: {self.watch_dir}")
        return True

    async def sync(self, since_timestamp: float) -> AsyncGenerator[Dict[str, Any], None]:
        yield {}

    async def watch(self) -> AsyncGenerator[Dict[str, Any], None]:
        print(f"[FSWatcher] Doing initial sweep of directory: {self.watch_dir}")
        for root, _, files in os.walk(self.watch_dir):
            for file in files:
                if file.lower().endswith(SUPPORTED_EXTS):
                    file_path = os.path.join(root, file)
                    ko_id = f"ko_fs_{hashlib.md5(file_path.encode()).hexdigest()[:8]}"
                        
                    try:
                        raw_payload = await asyncio.get_running_loop().run_in_executor(
                            self.thread_pool, self._extract_file, file_path)
                            
                        current_hash = raw_payload["content_hash"]
                        if self.db.get_value(f"fs_hash_{ko_id}") == current_hash:
                            continue
                            
                        existing_dup = self.db.get_value(f"fs_dup_{current_hash}")
                        if existing_dup and existing_dup != ko_id:
                            print(f"[FSWatcher] Duplicate detected! {file_path} is identical to {existing_dup}")
                            
                        self.db.set_value(f"fs_hash_{ko_id}", current_hash)
                        self.db.set_value(f"fs_dup_{current_hash}", ko_id)
                        
                        yield self.normalize(raw_payload, ko_id)
                    except Exception as e:
                        print(f"[FSWatcher] Error extracting existing file {file_path}: {e}")
                        
        print("[FSWatcher] Starting background directory observer...")
        event_handler = FileHandler(asyncio.get_running_loop(), self.queue)
        self.observer.schedule(event_handler, self.watch_dir, recursive=True)
        self.observer.start()
        
        try:
            while True:
                file_path = await self.queue.get()
                await asyncio.sleep(0.5)
                
                try:
                    ko_id = f"ko_fs_{hashlib.md5(file_path.encode()).hexdigest()[:8]}"
                        
                    raw_payload = await asyncio.get_running_loop().run_in_executor(
                            self.thread_pool, self._extract_file, file_path)
                            
                    current_hash = raw_payload["content_hash"]
                    if self.db.get_value(f"fs_hash_{ko_id}") == current_hash:
                        continue
                        
                    existing_dup = self.db.get_value(f"fs_dup_{current_hash}")
                    if existing_dup and existing_dup != ko_id:
                        print(f"[FSWatcher] Duplicate detected! {file_path} is identical to {existing_dup}")
                        
                    self.db.set_value(f"fs_hash_{ko_id}", current_hash)
                    self.db.set_value(f"fs_dup_{current_hash}", ko_id)
                    
                    yield self.normalize(raw_payload, ko_id)
                except Exception as e:
                    print(f"[FSWatcher] Error extracting file {file_path}: {e}")
        finally:
            self.observer.stop()
            self.observer.join()

    def _extract_file(self, file_path: str) -> dict:
        ext = file_path.lower().split('.')[-1]
        content = ""
        
        if ext in ['pdf']:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        content += text + "\n"
        else:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                pass
                
        content_hash = _compute_file_hash_sync(file_path)
        stat = os.stat(file_path)
                        
        return {
            "path": file_path,
            "size": stat.st_size,
            "mtime": stat.st_mtime,
            "content": content,
            "content_hash": content_hash
        }

    def normalize(self, raw_payload: Any, ko_id: str) -> Dict[str, Any]:
        return {
            "id": ko_id,
            "type": "Artifact",
            "source_connector": "local_fs",
            "external_id": raw_payload["path"],
            "metadata": {
                "title": os.path.basename(raw_payload["path"]),
                "path": raw_payload["path"],
                "size": raw_payload["size"],
                "mtime": raw_payload["mtime"],
                "content_hash": raw_payload["content_hash"]
            },
            "content": raw_payload["content"]
        }

    async def disconnect(self) -> None:
        self.observer.stop()
        self.observer.join()
        print("[FSWatcher] Disconnected.")
