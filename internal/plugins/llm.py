import aiohttp
import json
import asyncio
from typing import AsyncGenerator

class LocalLLMConnector:
    """
    Interfaces with a local Ollama instance (http://localhost:11434).
    If Ollama is not running, falls back to a simulated Mock Mode.
    """
    def __init__(self, host: str = "http://localhost:11434"):
        self.host = host
        self._mock_mode = False

    async def _check_ollama(self) -> bool:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.host}/api/tags", timeout=2) as resp:
                    return resp.status == 200
        except Exception:
            return False

    async def generate_stream(self, prompt: str, model: str = "llama3") -> AsyncGenerator[str, None]:
        """
        Streams a response from the LLM. Yields markdown text chunks.
        """
        import os
        is_ollama_available = await self._check_ollama()
        
        if not is_ollama_available:
            if os.environ.get("CONTEXTAI_MOCK_LLM") == "1":
                self._mock_mode = True
                print("[LocalLLMConnector] Ollama unreachable. Using MOCK MODE for LLM streaming.")
                async for chunk in self._mock_stream_generator(prompt):
                    yield chunk
                return
            else:
                yield "Error: Local LLM (Ollama) is not running. Please start Ollama or set CONTEXTAI_MOCK_LLM=1 to use mock mode."
                return
            
        # Real Ollama generation
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": model,
                    "prompt": prompt,
                    "stream": True
                }
                async with session.post(f"{self.host}/api/generate", json=payload) as resp:
                    if resp.status != 200:
                        yield f"Error: Ollama returned status {resp.status}"
                        return
                        
                    async for line in resp.content:
                        if line:
                            data = json.loads(line.decode('utf-8'))
                            if "response" in data:
                                yield data["response"]
                            if data.get("done"):
                                break
        except Exception as e:
            print(f"[LocalLLMConnector] LLM Error: {e}")
            yield "Sorry, there was an error communicating with the local LLM."

    async def _mock_stream_generator(self, prompt: str) -> AsyncGenerator[str, None]:
        """Simulates a fast LLM typing out a response."""
        simulated_response = """
Based on the emergent context graph, I found **1 highly connected cluster** related to your query.

Here is what we know:
- **Project Titan** is currently a major priority.
- According to a recent email from *Sundar Pichai*, **Tim Cook** is launching a new Apple headset in **Cupertino** next week.
- This closely links to 3 other internal documents regarding competitor analysis.

Would you like me to draft a summary report on the potential market impact of this headset release?
"""
        # Simulate thinking delay
        await asyncio.sleep(1.0)
        
        # Stream word by word
        words = simulated_response.split(" ")
        for i, word in enumerate(words):
            # preserve spaces correctly
            chunk = word + (" " if i < len(words) - 1 else "")
            # simulate variable typing speed (5-30ms per token)
            await asyncio.sleep(0.02)
            yield chunk

    async def generate_json(self, prompt: str, model: str = "llama3") -> dict:
        """
        Requests structured JSON from the LLM.
        """
        import os
        import json
        is_ollama_available = await self._check_ollama()
        
        if not is_ollama_available:
            if os.environ.get("CONTEXTAI_MOCK_LLM") == "1":
                return {"is_opportunity": True, "type": "Mock Opportunity", "company": "Mock Inc", "importance": 8}
            else:
                return {}
                
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                }
                async with session.post(f"{self.host}/api/generate", json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        response_text = data.get("response", "{}")
                        try:
                            return json.loads(response_text)
                        except:
                            return {}
        except Exception as e:
            print(f"[LocalLLMConnector] JSON Error: {e}")
            
        return {}
