from internal.domain.events.bus import EventBus, DomainEvent
from internal.ai.orchestrator import AIOrchestrator
from internal.storage.kuzu_repo import KuzuRepo
from internal.storage.lance_repo import LanceRepo

class RelationshipEngine:
    def __init__(self, event_bus: EventBus, kuzu_db: KuzuRepo, lance_db: LanceRepo, ai: AIOrchestrator):
        self.bus = event_bus
        self.kuzu = kuzu_db
        self.lance = lance_db
        self.ai = ai
        
        # Subscribe to new KO discoveries
        self.bus.subscribe("KnowledgeObjectDiscovered", self.on_ko_discovered)

    async def on_ko_discovered(self, event: DomainEvent):
        ko_id = event.payload["ko_id"]
        content = event.payload.get("content", "")
        
        print(f"[RelationshipEngine] Processing newly discovered KO: {ko_id}")
        
        # 1. Generate Embedding
        vector = await self.ai.generate_embedding(content)
        self.lance.save_embedding(ko_id, content, vector)
        
        # 1.5 Extract Entities and link in Graph
        extraction = await self.ai.extract_entities(content)
        for ent in extraction.get("entities", []):
            try:
                entity_name = ent["name"]
                entity_label = ent["label"]
                # Clean up entity string for ID (remove spaces/special chars)
                ent_id = f"ent_{''.join(e for e in entity_name if e.isalnum()).lower()}"
                if ent_id == "ent_":
                    # If it was entirely special characters (like emojis), fallback to a hash
                    import hashlib
                    ent_id = f"ent_{hashlib.md5(entity_name.encode()).hexdigest()[:8]}"
                
                # Merge the Entity node
                q_node = "MERGE (e:Entity {id: $ent_id}) SET e.name = $name, e.label = $label"
                self.kuzu.conn.execute(q_node, {"ent_id": ent_id, "name": entity_name, "label": entity_label})
                
                # Merge the relationship from KO to Entity
                q_rel = "MATCH (k:KnowledgeObject {id: $ko_id}), (e:Entity {id: $ent_id}) MERGE (k)-[:REFERENCES]->(e)"
                self.kuzu.conn.execute(q_rel, {"ko_id": ko_id, "ent_id": ent_id})
                
                safe_name = entity_name.encode('cp1252', 'replace').decode('cp1252')
                print(f"[RelationshipEngine] Extracted and linked Entity: {safe_name} ({entity_label})")
            except Exception as e:
                safe_name = ent["name"].encode('cp1252', 'replace').decode('cp1252') if isinstance(ent, dict) else str(ent)
                print(f"[RelationshipEngine] Failed to link entity {safe_name}: {e}")
        
        # 1.8 Opportunity Detection for Emails
        if event.payload.get("type", "Unknown") == "Email":
            opp = await self.ai.extract_opportunity(content)
            if opp:
                import json
                query = "MATCH (k:KnowledgeObject {id: $ko_id}) RETURN k.metadata"
                res = self.kuzu.conn.execute(query, {"ko_id": ko_id})
                if res.has_next():
                    meta_str = res.get_next()[0]
                    try:
                        meta = json.loads(meta_str)
                    except:
                        meta = {}
                    meta["opportunity"] = opp
                    
                    upd_query = """
                    MATCH (k:KnowledgeObject {id: $ko_id})
                    SET k.metadata = $meta, k.importance_score = $score
                    """
                    score = min(1.0, opp.get("importance", 5) / 10.0)
                    self.kuzu.conn.execute(upd_query, {"ko_id": ko_id, "meta": json.dumps(meta), "score": score})

        # 1.9 Email Trust Analysis
        if event.payload.get("type", "Unknown") == "Email":
            import json
            import re
            
            query = "MATCH (k:KnowledgeObject {id: $ko_id}) RETURN k.metadata"
            res = self.kuzu.conn.execute(query, {"ko_id": ko_id})
            if res.has_next():
                meta_str = res.get_next()[0]
                try:
                    meta = json.loads(meta_str)
                except:
                    meta = {}
                
                sender_raw = meta.get("from", "")
                if sender_raw:
                    email_match = re.search(r'<([^>]+)>', sender_raw)
                    sender_email = email_match.group(1).lower() if email_match else sender_raw.lower()
                    
                    sender_safe = sender_email.replace('"', '').replace("'", "")
                    if sender_safe:
                        history_query = f"""
                        MATCH (k:KnowledgeObject)
                        WHERE k.type = 'Email' AND k.id <> $ko_id AND lower(k.metadata) CONTAINS '{sender_safe}'
                        RETURN count(k)
                        """
                        hist_res = self.kuzu.conn.execute(history_query, {"ko_id": ko_id})
                        past_count = hist_res.get_next()[0] if hist_res.has_next() else 0
                        
                        is_new_sender = (past_count == 0)
                        
                        content_lower = content.lower()
                        urgent_kws = ["urgent", "action required", "immediate", "deadline", "asap"]
                        finance_kws = ["invoice", "wire transfer", "password", "crypto", "bank account", "payment"]
                        
                        has_urgency = any(kw in content_lower for kw in urgent_kws)
                        has_finance = any(kw in content_lower for kw in finance_kws)
                        link_count = content_lower.count("http://") + content_lower.count("https://")
                        
                        is_suspicious = is_new_sender and (has_urgency or has_finance or link_count > 2)
                        
                        if is_suspicious:
                            print(f"[TrustAnalysis] ⚠️ Suspicious Email flagged from: {sender_raw}")
                            meta["trust_warning"] = "⚠️ Suspicious Email: New sender + unusual request."
                            upd_query = "MATCH (k:KnowledgeObject {id: $ko_id}) SET k.metadata = $meta"
                            self.kuzu.conn.execute(upd_query, {"ko_id": ko_id, "meta": json.dumps(meta)})

        # 2. Vector Search for Semantic Similarity
        similar_kos = self.lance.search(vector, limit=3)
        
        related_ids = []
        for result in similar_kos:
            # result might contain self, skip it
            if result.get("id") != ko_id:
                related_ids.append(result.get("id"))
                
                # 3. Create structural relationship in Graph DB
                # In a real app, we'd execute a MERGE related_to query
                print(f"[RelationshipEngine] Inferred semantic relationship: {ko_id} <-> {result.get('id')}")
        
        # 4. Emit RelationshipInferred event
        if related_ids:
            ko_type = event.payload.get("type", "Unknown")
            await self.bus.publish(DomainEvent(
                name="RelationshipInferred",
                payload={"source_ko": ko_id, "source_type": ko_type, "related_kos": related_ids, "entities": extraction.get("entities", [])}
            ))
