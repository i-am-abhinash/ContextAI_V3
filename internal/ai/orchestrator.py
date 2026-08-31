import json
import asyncio
import spacy
from sentence_transformers import SentenceTransformer

class AIOrchestrator:
    def __init__(self):
        print("[AIOrchestrator] Loading spaCy NLP model (en_core_web_sm)...")
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("[AIOrchestrator] Model not found. Did you run 'python -m spacy download en_core_web_sm'?")
            raise
            
        print("[AIOrchestrator] Loading SentenceTransformer (all-MiniLM-L6-v2)...")
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')

    async def extract_entities(self, text: str) -> dict:
        """
        True Local NLP implementation of entity extraction using spaCy.
        """
        print("[AIOrchestrator] Extracting entities using spaCy...")
        # Since spacy is CPU bound, we offload to an executor to avoid blocking the asyncio event loop
        loop = asyncio.get_running_loop()
        doc = await loop.run_in_executor(None, self.nlp, text[:10000]) # limit text length for performance
        
        entities = []
        for ent in doc.ents:
            # We are interested in Persons, Organizations, and Locations
            if ent.label_ in ["PERSON", "ORG", "GPE", "LOC", "PRODUCT", "EVENT"]:
                if not any(e["name"] == ent.text for e in entities):
                    entities.append({"name": ent.text, "label": ent.label_})
                    
        return {
            "entities": entities,
            "summary": f"Extracted {len(entities)} named entities.",
            "confidence": 0.85
        }

    async def generate_embedding(self, text: str) -> list[float]:
        """
        True Local Embedding generation using SentenceTransformers.
        Returns a 384-dimensional vector.
        """
        print("[AIOrchestrator] Generating 384-dim embedding...")
        loop = asyncio.get_running_loop()
        # Encode returns a numpy array, we convert to python list
        embedding = await loop.run_in_executor(None, self.encoder.encode, text[:2000])
        return embedding.tolist()

    async def extract_opportunity(self, text: str) -> dict:
        """
        Detects if the text contains a structured opportunity.
        """
        text_lower = text.lower()
        keywords = ["internship", "interview", "offer", "deadline", "opportunity", "application", "contract", "meeting", "invoice", "job"]
        
        if not any(kw in text_lower for kw in keywords):
            return None
            
        print("[AIOrchestrator] Fast filter passed. Extracting opportunity via LLM...")
        
        prompt = f"""
        Analyze the following text and determine if it represents a professional opportunity (like a job, internship, meeting, or contract).
        If it does, extract the details into a JSON object with this exact schema:
        {{
            "is_opportunity": true,
            "type": "string (e.g. Internship, Job Offer, Meeting)",
            "company": "string (the organization involved)",
            "importance": int (1-10)
        }}
        If it does not, return {{"is_opportunity": false}}.
        
        Text:
        {text[:2000]}
        """
        
        from internal.plugins.llm import LocalLLMConnector
        llm = LocalLLMConnector()
        
        result = await llm.generate_json(prompt)
        if result and result.get("is_opportunity"):
            print(f"[AIOrchestrator] Opportunity extracted: {result}")
            return result
        return None
