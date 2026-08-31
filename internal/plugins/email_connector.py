import os
import json
import uuid
import asyncio
from typing import AsyncGenerator, Dict, Any
from pkg.plugins.sdk import Connector
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import webbrowser

class WindowsForcedBrowser(webbrowser.BaseBrowser):
    def open(self, url, new=0, autoraise=True):
        print(f"OAUTH_URL: {url}", flush=True)
        import os
        try:
            os.startfile(url)
        except Exception as e:
            print(f"os.startfile failed: {e}")
            import subprocess
            safe_url = url.replace('&', '^&')
            subprocess.Popen(f'cmd /c start "" "{safe_url}"', shell=True)
        return True

webbrowser.register('forced_windows', None, WindowsForcedBrowser())

SCOPES = ['https://www.googleapis.com/auth/gmail.modify', 'https://www.googleapis.com/auth/gmail.readonly']

class EmailConnector(Connector):
    def __init__(self, token_data: dict = None, client_id: str = None, client_secret: str = None):
        self.creds = None
        self._running = False
        self.service = None
        self.client_id = client_id
        self.client_secret = client_secret
        from internal.storage.sqlite_repo import SQLiteRepo
        self.db = SQLiteRepo('sqlite:///contextai.db')
        
        if token_data:
            try:
                self.creds = Credentials.from_authorized_user_info(token_data, SCOPES)
            except Exception as e:
                print(f"[EmailConnector] Error loading initial token: {e}")

    async def connect(self, auth_credentials: Dict[str, str] = None) -> bool:
        try:
            return await asyncio.to_thread(self._connect_sync)
        except Exception as e:
            print(f"[EmailConnector] Connection failed: {e}")
            return False

    def _connect_sync(self) -> bool:
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                print("[EmailConnector] Token expired, refreshing...")
                try:
                    self.creds.refresh(Request())
                except Exception as e:
                    print(f"[EmailConnector] Refresh failed: {e}")
                    self.creds = None
            else:
                print("[EmailConnector] Starting OAuth browser flow...")
                if not self.client_id or not self.client_secret or self.client_id.startswith("your_"):
                    print("[EmailConnector] Error: Missing valid GOOGLE_CLIENT_ID or GOOGLE_CLIENT_SECRET in .env")
                    return False
                    
                client_config = {
                    "installed": {
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": ["http://localhost"]
                    }
                }
                flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
                webbrowser.get('forced_windows')
                self.creds = flow.run_local_server(port=0, browser='forced_windows')

        if self.creds and self.creds.valid:
            self.service = build('gmail', 'v1', credentials=self.creds)
            return True
        return False

    def get_token_json(self) -> str:
        if self.creds:
            return self.creds.to_json()
        return None

    async def sync(self, since_timestamp: float) -> AsyncGenerator[Dict[str, Any], None]:
        yield {}

    async def watch(self) -> AsyncGenerator[Dict[str, Any], None]:
        print("[EmailConnector] Starting background Gmail API observer...")
        self._running = True
        
        try:
            while self._running:
                messages = await asyncio.to_thread(self._poll_unseen)
                for msg_data in messages:
                    yield self.normalize(msg_data)
                await asyncio.sleep(10)
        except asyncio.CancelledError:
            pass
        finally:
            await self.disconnect()

    def _calculate_base_importance(self, subject: str, snippet: str, headers: list, labels: list, thread_messages: int) -> float:
        score = 0.2 # Base baseline
        
        text = (subject + " " + snippet).lower()
        
        # 1. Spam check (hard negative)
        spam_keywords = ["lottery", "winner", "claim your prize", "prince", "crypto giveaway", "click here to claim", "viagra", "invest now"]
        if any(kw in text for kw in spam_keywords):
            return 0.0
            
        # 2. Urgency keywords
        urgency_keywords = ["due", "asap", "urgent", "deadline", "action required"]
        if any(kw in text for kw in urgency_keywords):
            score += 0.3
            
        # 3. Unread status
        if "UNREAD" in labels:
            score += 0.1
            
        # 4. To vs Cc
        to_header = next((h['value'].lower() for h in headers if h['name'].lower() == 'to'), '')
        # Assuming our user's email is partially in the 'to' header if it's direct
        # In a real app we'd compare against our own email address, but we can assume if there are many emails it's a mass blast.
        if ',' not in to_header:
            # Looks like a direct email
            score += 0.2
            
        # 5. Thread reply count
        if thread_messages > 1:
            score += min(0.2, 0.05 * thread_messages) # Cap at +0.2 for long threads
            
        return min(0.9, score) # Cap base score at 0.9. Context linking will push it to 1.0!

    def _poll_unseen(self):
        messages = []
        if not self.service:
            return messages
            
        try:
            results = self.service.users().messages().list(userId='me', q="in:inbox is:unread", maxResults=10).execute()
            messages_list = results.get('messages', [])
            
            for msg_meta in messages_list:
                msg_id = msg_meta['id']
                
                if self.db.get_value(f"processed_email_{msg_id}"):
                    continue
                    
                txt = self.service.users().messages().get(userId='me', id=msg_id, format='full').execute()
                
                payload = txt.get('payload', {})
                headers = payload.get('headers', [])
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
                snippet = txt.get('snippet', '')
                labels = txt.get('labelIds', [])
                
                # Fetch thread to get reply count
                thread_id = txt.get('threadId')
                thread_messages = 1
                if thread_id:
                    try:
                        thread = self.service.users().threads().get(userId='me', id=thread_id, format='minimal').execute()
                        thread_messages = len(thread.get('messages', []))
                    except:
                        pass
                
                importance = self._calculate_base_importance(subject, snippet, headers, labels, thread_messages)
                
                messages.append({
                    "subject": subject,
                    "from": sender,
                    "body": snippet,
                    "msg_id": msg_id,
                    "importance": importance
                })
                
                self.db.set_value(f"processed_email_{msg_id}", "1")
                
        except Exception as e:
            print(f"[EmailConnector] Error polling Gmail API: {e}")
            try:
                self._connect_sync()
            except:
                pass
                
        return messages

    def normalize(self, raw_payload: Any) -> Dict[str, Any]:
        import hashlib
        # Generate a deterministic ID based on the message ID to prevent duplicates if the local DB state is lost
        deterministic_id = hashlib.md5(raw_payload["msg_id"].encode()).hexdigest()[:8]
        return {
            "id": f"ko_email_{deterministic_id}",
            "type": "Email",
            "source_connector": "gmail_api",
            "external_id": raw_payload["msg_id"],
            "importance_score": raw_payload["importance"],
            "metadata": {
                "subject": raw_payload["subject"],
                "from": raw_payload["from"]
            },
            "content": f"Subject: {raw_payload['subject']}\nFrom: {raw_payload['from']}\n\n{raw_payload['body']}"
        }

    async def disconnect(self) -> None:
        self._running = False
        print("[EmailConnector] Disconnected.")
