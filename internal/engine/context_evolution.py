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
        source_ko = event.payload["source_ko"]
        related_kos = event.payload["related_kos"]
        
        print(f"[ContextEvolution] Analyzing graph density for {source_ko} and {related_kos}...")
        
        cluster_kos = [source_ko] + related_kos
        
        # 1. Query Kuzu for shared entities
        query = """
        MATCH (k:KnowledgeObject)-[:REFERENCES]->(e:Entity)
        WHERE k.id IN $ko_list
        RETURN e.name, e.label, count(k) AS freq
        """
        results = self.kuzu.conn.execute(query, {"ko_list": cluster_kos})
        
        best_entity = None
        best_score = -1
        best_freq = -1
        
        while results.has_next():
            row = results.get_next()
            e_name, e_label, freq = row[0], row[1], row[2]
            
            # Multipliers based on label priority
            multiplier = 0.5
            if e_label in ["ORG", "PRODUCT", "EVENT"]:
                multiplier = 2.0
            elif e_label in ["GPE", "LOC"]:
                multiplier = 1.0
                
            score = freq * multiplier
            
            # Tie-break by raw frequency
            if score > best_score or (score == best_score and freq > best_freq):
                best_score = score
                best_freq = freq
                best_entity = {"name": e_name, "label": e_label}
                
        if not best_entity:
            print(f"[ContextEvolution] No shared entities found for cluster {cluster_kos}. Skipping workspace creation.")
            return
            
        # 2. Check if we should skip due to weak entity (only 1 occurrence and generic)
        if best_entity["label"] not in ["ORG", "PRODUCT", "EVENT", "GPE", "LOC"] and best_freq < 2:
            print(f"[ContextEvolution] Top entity '{best_entity['name']}' is too weak ({best_entity['label']}) and infrequent ({best_freq}). Skipping workspace creation.")
            return
            
        primary_entity_name = best_entity["name"]
        new_context_name = f"{primary_entity_name} Workspace"
        
        # 3. Check if any KOs in this cluster already belong to an auto-generated Context
        ctx_query = """
        MATCH (k:KnowledgeObject)-[:BELONGS_TO]->(c:Context)
        WHERE k.id IN $ko_list AND c.id STARTS WITH 'ctx_' AND NOT c.id STARTS WITH 'ctx_manual_'
        RETURN c.id, count(k) AS overlap
        ORDER BY overlap DESC LIMIT 1
        """
        ctx_res = self.kuzu.conn.execute(ctx_query, {"ko_list": cluster_kos})
        
        target_context_id = None
        if ctx_res.has_next():
            target_context_id = ctx_res.get_next()[0]
            
        if not target_context_id:
            # Create a brand new context
            ent_safe = ''.join(e for e in primary_entity_name if e.isalnum()).lower()
            target_context_id = f"ctx_{ent_safe}"
            
            existing_ctx = self.sqlite.get_context(target_context_id)
            if not existing_ctx:
                ctx = Context(
                    id=target_context_id,
                    name=new_context_name,
                    state=ContextState.CREATED
                )
                print(f"[ContextEvolution] Spawning new Context: {target_context_id} ('{new_context_name}')")
                self.sqlite.save_context(ctx.model_dump())
                self.kuzu.save_context_node(ctx.id, ctx.name, ctx.state.value)
        else:
            # Rename existing context if needed
            print(f"[ContextEvolution] Reusing existing Context: {target_context_id}")
            self.kuzu.conn.execute("MATCH (c:Context {id: $id}) SET c.name = $name", {"id": target_context_id, "name": new_context_name})
            
            existing = self.sqlite.get_context(target_context_id)
            if existing and existing.get("name") != new_context_name:
                print(f"[ContextEvolution] Renaming Context {target_context_id} to '{new_context_name}'")
                existing["name"] = new_context_name
                try:
                    ctx = Context(
                        id=existing["id"],
                        name=existing["name"],
                        state=ContextState(existing["state"]) if isinstance(existing["state"], str) else existing["state"]
                    )
                    self.sqlite.save_context(ctx.model_dump())
                except:
                    pass
        
        # Link the KOs to the target context
        for ko in cluster_kos:
            self.kuzu.link_ko_to_context(ko, target_context_id)
            
        await self.bus.publish(DomainEvent(
            name="ContextEvolved",
            payload={"context_id": target_context_id, "state": ContextState.CREATED.value}
        ))
