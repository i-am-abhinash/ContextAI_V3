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
        
        # Helper to fetch context and append result
        def append_result(ko_id, ko_type, row_meta, row_source, text_snippet, matched_via):
            title = "Unknown Document"
            date = "Recently"
            import json
            try:
                meta = json.loads(row_meta)
                title = meta.get('subject', meta.get('title', meta.get('filename', row_source)))
                date = meta.get('date', "Recently")
                if not row_source and meta.get('path'):
                    row_source = meta.get('path')
            except:
                title = row_source or "Unknown Document"
                
            ctx_q = "MATCH (k:KnowledgeObject {id: $id})-[:BELONGS_TO]->(c:Context) RETURN c.id AS cid, c.name AS cname"
            res = self.kuzu.conn.execute(ctx_q, {"id": ko_id})
            context_name = "Unknown Context"
            context_id = None
            if res.has_next():
                row = res.get_next()
                context_id = row[0]
                context_name = row[1]
                
            priority = 0 if matched_via == "filename" else (1 if matched_via == "content" else 2)
                
            final_results.append({
                "id": ko_id,
                "type": "email" if ko_type == "email" else "file",
                "title": title,
                "date": date,
                "context_id": context_id,
                "context_name": context_name,
                "snippet": text_snippet[:120].strip() + "..." if text_snippet and text_snippet.strip() else "",
                "matched_via": matched_via,
                "priority": priority,
                "source": row_source # Keep absolute path handy for the UI
            })
            seen_ids.add(ko_id)

        # 2a. Filename Retrieval (Graph Search on external_id)
        print(f"[HybridSearch] Executing exact filename match for: '{query}'")
        filename_q = "MATCH (k:KnowledgeObject) WHERE lower(k.external_id) CONTAINS lower($query) RETURN k.id, k.type, k.metadata, k.external_id LIMIT 10"
        try:
            fn_res = self.kuzu.conn.execute(filename_q, {"query": query})
            while fn_res.has_next():
                row = fn_res.get_next()
                append_result(row[0], row[1], row[2], row[3], "", "filename")
        except Exception as e:
            print(f"[HybridSearch] Filename search error: {e}")

        # 2b. Keyword/Metadata Retrieval (Graph Search)
        print(f"[HybridSearch] Executing exact metadata match for: '{query}'")
        keyword_q = "MATCH (k:KnowledgeObject) WHERE lower(k.metadata) CONTAINS lower($query) RETURN k.id, k.type, k.metadata, k.external_id LIMIT 10"
        try:
            kw_res = self.kuzu.conn.execute(keyword_q, {"query": query})
            while kw_res.has_next():
                row = kw_res.get_next()
                if row[0] not in seen_ids:
                    append_result(row[0], row[1], row[2], row[3], "", "content")
        except Exception as e:
            print(f"[HybridSearch] Keyword search error: {e}")
            
        # 3. Vector Retrieval (Semantic Search)
        print(f"[HybridSearch] Executing semantic search for: '{query}'")
        vector = await self.ai.generate_embedding(query)
        # Limit to top 5 and filter out weak matches to reduce irrelevant noise
        lance_results = self.lance.search(vector, limit=5)
        lance_results = [r for r in lance_results if r.get("_distance", 0) < 1.1]
        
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
            meta_q = "MATCH (k:KnowledgeObject {id: $id}) RETURN k.type, k.metadata, k.external_id"
            meta_res = self.kuzu.conn.execute(meta_q, {"id": ko_id})
            
            if meta_res.has_next():
                row = meta_res.get_next()
                append_result(ko_id, row[0], row[1], row[2], text, "semantic")
                
        # Post-process: roll up results into Contexts
        aggregated_results = []
        context_map = {}
        
        for r in final_results:
            cid = r.get("context_id")
            if cid:
                if cid not in context_map:
                    count_q = "MATCH (k:KnowledgeObject)-[:BELONGS_TO]->(c:Context {id: $cid}) RETURN count(k)"
                    count_res = self.kuzu.conn.execute(count_q, {"cid": cid})
                    total_items = count_res.get_next()[0] if count_res.has_next() else 1
                    
                    context_map[cid] = {
                        "id": cid,
                        "type": "context",
                        "title": r.get("context_name"),
                        "date": "Workspace",
                        "snippet": f"Unified Workspace containing {total_items} related items.",
                        "matched_via": "Context Match",
                        "priority": -1, # Contexts always show first
                        "matched_items": []
                    }
                    aggregated_results.append(context_map[cid])
                context_map[cid]["matched_items"].append(r["title"])
            else:
                aggregated_results.append(r)
                
        aggregated_results.sort(key=lambda x: x["priority"])
            
        return {
            "query": query,
            "expanded_intents": expanded_keywords,
            "results": aggregated_results
        }
