import uuid
from internal.domain.events.bus import EventBus, DomainEvent
from internal.domain.context import Context, ContextState
from internal.storage.sqlite_repo import SQLiteRepo
from internal.storage.kuzu_repo import KuzuRepo

class ContextEvolutionEngine:
    def __init__(self, event_bus: EventBus, sqlite_db: SQLiteRepo, kuzu_db: KuzuRepo):
        self.bus = event_bus
        self.sqlite = sqlite_db
        self.kuzu = kuzu_db
        
        # Subscribe to new relationships
        self.bus.subscribe("RelationshipInferred", self.on_relationship_inferred)

    async def on_relationship_inferred(self, event: DomainEvent):
        source_ko = event.payload.get("source_ko")
        related_kos = event.payload.get("related_kos", [])
        entities = event.payload.get("entities", [])
        
        print(f"[ContextEvolution] Evaluating context evolution for {source_ko}...")
        
        entity_names = [e["name"] for e in entities] if entities else []
        candidates = {} # ctx_id -> {"name": ..., "semantic": 0, "entity": 0, "score": 0.0}
        
        # 1. Semantic Candidates
        if related_kos:
            q_sem = """
            MATCH (k:KnowledgeObject)-[:BELONGS_TO]->(c:Context)
            WHERE k.id IN $related_kos AND c.id STARTS WITH 'ctx_' AND NOT c.id STARTS WITH 'ctx_manual_'
            RETURN c.id, c.name, count(k) AS overlap
            """
            res_sem = self.kuzu.conn.execute(q_sem, {"related_kos": related_kos})
            while res_sem.has_next():
                row = res_sem.get_next()
                ctx_id, ctx_name, overlap = row[0], row[1], row[2]
                candidates[ctx_id] = {"name": ctx_name, "semantic": overlap, "entity": 0, "score": 0.0}
                
        # 2. Entity Candidates
        if entity_names:
            q_ent = """
            MATCH (c:Context)<-[:BELONGS_TO]-(k:KnowledgeObject)-[:REFERENCES]->(e:Entity)
            WHERE e.name IN $entity_names AND c.id STARTS WITH 'ctx_' AND NOT c.id STARTS WITH 'ctx_manual_'
            RETURN c.id, c.name, count(DISTINCT e.name) AS overlap
            """
            res_ent = self.kuzu.conn.execute(q_ent, {"entity_names": entity_names})
            while res_ent.has_next():
                row = res_ent.get_next()
                ctx_id, ctx_name, overlap = row[0], row[1], row[2]
                if ctx_id not in candidates:
                    candidates[ctx_id] = {"name": ctx_name, "semantic": 0, "entity": 0, "score": 0.0}
                candidates[ctx_id]["entity"] = overlap
                
        # 3. Calculate Confidence Score
        best_candidate = None
        best_score = 0.0
        
        for ctx_id, data in candidates.items():
            score = (data["semantic"] * 30.0) + (data["entity"] * 15.0)
            score = min(99.0, score)
            data["score"] = score
            
            if score > best_score:
                best_score = score
                best_candidate = ctx_id
                
        target_context_id = None
        
        if best_candidate and best_score >= 60.0:
            target_context_id = best_candidate
            print(f"[ContextEvolution] Match found: '{candidates[target_context_id]['name']}' — {best_score}% confidence.")
        else:
            print(f"[ContextEvolution] No strong match (highest {best_score}%). Attempting to create new context...")
            
            # 4. Fallback Creation
            cluster_kos = [source_ko] + related_kos
            query = """
            MATCH (k:KnowledgeObject)-[:REFERENCES]->(e:Entity)
            WHERE k.id IN $ko_list
            RETURN e.name, e.label, count(k) AS freq
            """
            results = self.kuzu.conn.execute(query, {"ko_list": cluster_kos})
            
            best_entity = None
            best_ent_score = -1
            best_freq = -1
            
            while results.has_next():
                row = results.get_next()
                e_name, e_label, freq = row[0], row[1], row[2]
                
                multiplier = 0.5
                if e_label in ["ORG", "PRODUCT", "EVENT"]:
                    multiplier = 2.0
                elif e_label in ["GPE", "LOC"]:
                    multiplier = 1.0
                    
                ent_score = freq * multiplier
                
                if ent_score > best_ent_score or (ent_score == best_ent_score and freq > best_freq):
                    best_ent_score = ent_score
                    best_freq = freq
                    best_entity = {"name": e_name, "label": e_label}
                    
            if not best_entity:
                print(f"[ContextEvolution] No shared entities found for cluster. Aborting workspace creation.")
                return
                
            if best_entity["label"] not in ["ORG", "PRODUCT", "EVENT", "GPE", "LOC"] and best_freq < 2:
                print(f"[ContextEvolution] Top entity '{best_entity['name']}' is too weak ({best_entity['label']}, freq {best_freq}). Aborting workspace creation.")
                return
                
            primary_entity_name = best_entity["name"]
            new_context_name = f"{primary_entity_name} Workspace"
            ent_safe = ''.join(e for e in primary_entity_name if e.isalnum()).lower()
            target_context_id = f"ctx_{ent_safe}"
            
            existing_ctx = self.sqlite.get_context(target_context_id)
            if not existing_ctx:
                from internal.domain.context import Context, ContextState
                ctx = Context(
                    id=target_context_id,
                    name=new_context_name,
                    state=ContextState.CREATED
                )
                print(f"[ContextEvolution] Spawning new Context: {target_context_id} ('{new_context_name}')")
                self.sqlite.save_context(ctx.model_dump())
                self.kuzu.save_context_node(ctx.id, ctx.name, ctx.state.value)
            else:
                print(f"[ContextEvolution] Reusing/Renaming existing Context: {target_context_id}")
                self.kuzu.conn.execute("MATCH (c:Context {id: $id}) SET c.name = $name", {"id": target_context_id, "name": new_context_name})
                if existing_ctx.get("name") != new_context_name:
                    existing_ctx["name"] = new_context_name
                    try:
                        from internal.domain.context import Context, ContextState
                        ctx = Context(
                            id=existing_ctx["id"],
                            name=existing_ctx["name"],
                            state=ContextState(existing_ctx["state"]) if isinstance(existing_ctx["state"], str) else existing_ctx["state"]
                        )
                        self.sqlite.save_context(ctx.model_dump())
                    except:
                        pass
        
        # Link the KOs to the target context
        cluster_kos_to_link = [source_ko] + related_kos
        for ko in cluster_kos_to_link:
            self.kuzu.link_ko_to_context(ko, target_context_id)
            
        from internal.domain.context import ContextState
        await self.bus.publish(DomainEvent(
            name="ContextEvolved",
            payload={"context_id": target_context_id, "state": ContextState.CREATED.value}
        ))
