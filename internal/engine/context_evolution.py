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
        
        # In a production app, we would query Kuzu for density clustering (e.g. Louvain).
        # For Phase 2, we bucket items based on their primary entity
        primary_entity = event.payload.get("primary_entity")
        source_type = event.payload.get("source_type", "Unknown")
        
        if source_type != "Email":
            print(f"[ContextEvolution] Source {source_ko} is a {source_type}. Skipping auto-workspace creation.")
            return
            
        if not primary_entity:
            print(f"[ContextEvolution] No primary entity found for {source_ko}. Skipping workspace creation.")
            return
            
        ent_safe = ''.join(e for e in primary_entity if e.isalnum()).lower()
        new_context_id = f"ctx_{ent_safe}"
        new_context_name = f"{primary_entity} Workspace"
        
        # Check if the daily bucket already exists
        existing_ctx = self.sqlite.get_context(new_context_id)
        if not existing_ctx:
            ctx = Context(
                id=new_context_id,
                name=new_context_name,
                state=ContextState.CREATED
            )
            
            print(f"[ContextEvolution] Graph cluster threshold reached. Spawning new Context: {new_context_id}")
            
            # Persist the emergent Context
            self.sqlite.save_context(ctx.model_dump())
            self.kuzu.save_context_node(ctx.id, ctx.name, ctx.state.value)
        else:
            print(f"[ContextEvolution] Reusing existing daily Context: {new_context_id}")
        
        # Link the KOs to the Context
        self.kuzu.link_ko_to_context(source_ko, new_context_id)
        for rel_ko in related_kos:
            self.kuzu.link_ko_to_context(rel_ko, new_context_id)
            
        await self.bus.publish(DomainEvent(
            name="ContextEvolved",
            payload={"context_id": new_context_id, "state": ContextState.CREATED.value}
        ))
