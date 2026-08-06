class OntologyEngine:
    def __init__(self):
        # A simple hardcoded semantic hierarchy mapping for deterministic reasoning.
        # In a real app, this could be loaded from a configuration file or the Graph DB.
        self._hierarchy = {
            "Internship": ["Opportunity"],
            "FullTimeRole": ["Opportunity"],
            "Resume": ["Document", "Artifact"],
            "OfferLetter": ["Document", "Artifact"],
            "Meeting": ["Event"],
            "Deadline": ["Event"]
        }
        
    def get_ancestors(self, concept: str) -> list[str]:
        """Returns all broader categories a concept belongs to."""
        return self._hierarchy.get(concept, [])

    def is_a(self, specific_concept: str, general_concept: str) -> bool:
        """Determines if a specific concept is a type of general concept."""
        if specific_concept == general_concept:
            return True
        return general_concept in self.get_ancestors(specific_concept)
