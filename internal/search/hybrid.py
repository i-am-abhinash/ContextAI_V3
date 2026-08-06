from internal.ai.orchestrator import AIOrchestrator
from internal.storage.kuzu_repo import KuzuRepo
from internal.storage.lance_repo import LanceRepo
from internal.engine.ontology import OntologyEngine

class HybridSearchEngine:
    def __init__(self, ai: AIOrchestrator, kuzu_db: KuzuRepo, lance_db: LanceRepo, ontology: OntologyEngine):
        self.ai = ai
        self.kuzu = kuzu_db
        self.lance = lance_db
        self.ontology = ontology
        
    async def search(self, query: str) -> dict:
        print(f"[HybridSearch] Initializing intent-aware search for: '{query}'")
        
        # 1. Intent & Ontology Expansion
        expanded_keywords = []
        if "internship" in query.lower():
            expanded_keywords.extend(self.ontology.get_ancestors("Internship"))
            print(f"[HybridSearch] Ontology expanded 'Internship' -> {expanded_keywords}")
            
        final_results = []
        seen_ids = set()
        
        # 2. Keyword/Metadata Retrieval (Graph Search)
        print(f"[HybridSearch] Executing exact metadata match for: '{query}'")
        keyword_q = "MATCH (k:KnowledgeObject) WHERE lower(k.metadata) CONTAINS lower($query) RETURN k.id, k.type, k.metadata, k.source LIMIT 10"
        try:
            kw_res = self.kuzu.conn.execute(keyword_q, {"query": query})
            while kw_res.has_next():
                row = kw_res.get_next()
                ko_id = row[0]
                ko_type = row[1]
                
                title = "Unknown Document"
                date = "Recently"
                import json
                try:
                    meta = json.loads(row[2])
                    title = meta.get('subject', meta.get('title', meta.get('filename', row[3])))
                    date = meta.get('date', "Recently")
                except:
                    title = row[3]
                    
                # Query Kuzu for the context
                ctx_q = "MATCH (k:KnowledgeObject {id: $id})-[:BELONGS_TO]->(c:Context) RETURN c.id AS cid, c.name AS cname"
                res = self.kuzu.conn.execute(ctx_q, {"id": ko_id})
                
                context_name = "Unknown Context"
                if res.has_next():
                    ctx_row = res.get_next()
                    context_name = ctx_row[1]
                    
                final_results.append({
                    "id": ko_id,
                    "type": "email" if ko_type == "email" else "file",
                    "title": title,
                    "date": date,
                    "context": f"Found via direct keyword match in '{context_name}'"
                })
                seen_ids.add(ko_id)
        except Exception as e:
            print(f"[HybridSearch] Keyword search error: {e}")
            
        # 3. Vector Retrieval (Semantic Search)
        print(f"[HybridSearch] Executing semantic search for: '{query}'")
        vector = await self.ai.generate_embedding(query)
        lance_results = self.lance.search(vector, limit=20)
        
        # 4. Graph Traversal for Vector Results (Context Retrieval)
        # For every semantically matched document, find its parent Context
        for ko in lance_results:
            ko_id = ko.get("id")
            
            # Skip if we already got this item from the keyword search or earlier in the vector search
            if ko_id in seen_ids:
                continue
            seen_ids.add(ko_id)
                
            text = ko.get("text")
            
            # Fetch metadata from Kuzu to populate title/type/date
            meta_q = "MATCH (k:KnowledgeObject {id: $id}) RETURN k.type, k.metadata, k.source"
            meta_res = self.kuzu.conn.execute(meta_q, {"id": ko_id})
            
            ko_type = "file"
            title = "Unknown Document"
            date = "Recently"
            if meta_res.has_next():
                row = meta_res.get_next()
                ko_type = row[0]
                import json
                try:
                    meta = json.loads(row[1])
                    title = meta.get('subject', meta.get('title', meta.get('filename', row[2])))
                    date = meta.get('date', "Recently")
                except:
                    title = row[2]
            
            # Query Kuzu for the context
            q = "MATCH (k:KnowledgeObject {id: $id})-[:BELONGS_TO]->(c:Context) RETURN c.id AS cid, c.name AS cname"
            res = self.kuzu.conn.execute(q, {"id": ko_id})
            
            context_name = "Unknown Context"
            if res.has_next():
                row = res.get_next()
                context_name = row[1]
                
            final_results.append({
                "id": ko_id,
                "type": "email" if ko_type == "email" else "file",
                "title": title,
                "date": date,
                "context": f"Found via semantic match in '{context_name}': {text[:80]}..."
            })
            
        return {
            "query": query,
            "expanded_intents": expanded_keywords,
            "results": final_results
        }
