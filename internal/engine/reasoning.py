from internal.domain.events.bus import EventBus, DomainEvent
from internal.engine.ontology import OntologyEngine
import json

class ReasoningEngine:
    def __init__(self, event_bus: EventBus, ontology: OntologyEngine):
        self.bus = event_bus
        self.ontology = ontology
        
        # Subscribe to context updates to evaluate business rules
        self.bus.subscribe("ContextEvolved", self.evaluate_context_rules)
        
    async def evaluate_context_rules(self, event: DomainEvent):
        context_id = event.payload["context_id"]
        state = event.payload["state"]
        
        print(f"[ReasoningEngine] Evaluating rules for Context {context_id} in state {state}...")
        
        # Example Business Rule:
        # If a Context contains KOs that the Ontology maps to 'Opportunity'
        # and it just evolved (e.g. we got an offer letter), we might want to flag a notification.
        
        # In a real app, we'd query the DB for the Context's KOs.
        # For simulation, we assume the trigger is an "OfferLetter" arriving in an "Opportunity" context.
        
        # Let's say we check the context and find an 'OfferLetter'.
        # We consult the ontology to see if it's an important document.
        if self.ontology.is_a("OfferLetter", "Document"):
            print(f"[ReasoningEngine] Determined that an important Document was added to {context_id}.")
            
            # Fire deterministic notification
            await self.bus.publish(DomainEvent(
                name="NotificationRequired",
                payload={
                    "context_id": context_id,
                    "reason": "An important document (Offer Letter) was added to your Context. Please review it.",
                    "priority": "HIGH"
                }
            ))
