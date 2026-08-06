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

SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

class EmailConnector(Connector):
    """
    Watches an inbox for new unread emails using the Gmail API (OAuth2) 
    and yields them as KnowledgeObjects.
    """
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
                webbrowser.get('forced_windows') # Ensure our browser is available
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

    def _poll_unseen(self):
        messages = []
        if not self.service:
            return messages
            
        try:
            # Fetch 10 most recent emails from the inbox
            results = self.service.users().messages().list(userId='me', q="in:inbox", maxResults=10).execute()
            messages_list = results.get('messages', [])
            
            for msg_meta in messages_list:
                msg_id = msg_meta['id']
                
                # Check if we've already processed this email
                if self.db.get_value(f"processed_email_{msg_id}"):
                    continue
                    
                txt = self.service.users().messages().get(userId='me', id=msg_id, format='full').execute()
                
                headers = txt['payload'].get('headers', [])
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
                snippet = txt.get('snippet', '')
                
                messages.append({
                    "subject": subject,
                    "from": sender,
                    "body": snippet,
                    "msg_id": msg_id
                })
                
                # Mark as processed in our local database so we don't process it again
                self.db.set_value(f"processed_email_{msg_id}", "1")
                
        except Exception as e:
            print(f"[EmailConnector] Error polling Gmail API: {e}")
            try:
                self._connect_sync()
            except:
                pass
                
        return messages

    def normalize(self, raw_payload: Any) -> Dict[str, Any]:
        return {
            "id": f"ko_email_{str(uuid.uuid4())[:8]}",
            "type": "Email",
            "source_connector": "gmail_api",
            "external_id": raw_payload["msg_id"],
            "metadata": {
                "subject": raw_payload["subject"],
                "from": raw_payload["from"]
            },
            "content": f"Subject: {raw_payload['subject']}\nFrom: {raw_payload['from']}\n\n{raw_payload['body']}"
        }

    async def disconnect(self) -> None:
        self._running = False
        print("[EmailConnector] Disconnected.")
