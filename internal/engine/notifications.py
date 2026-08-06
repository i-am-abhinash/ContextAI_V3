from internal.domain.events.bus import EventBus, DomainEvent

class NotificationEngine:
    def __init__(self, event_bus: EventBus):
        self.bus = event_bus
        self.bus.subscribe("NotificationRequired", self.dispatch_notification)
        
    async def dispatch_notification(self, event: DomainEvent):
        context_id = event.payload.get("context_id")
        reason = event.payload.get("reason")
        priority = event.payload.get("priority")
        
        print(f"\n[NotificationEngine] >>> DISPATCHING {priority} NOTIFICATION <<<")
        print(f"Context: {context_id}")
        print(f"Reason: {reason}")
        print(f"Action Required: Check your ContextAI UI for details.")
        print(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>\n")
