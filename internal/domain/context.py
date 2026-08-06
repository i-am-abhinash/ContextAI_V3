from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class ContextState(str, Enum):
    CREATED = "CREATED"
    GROWING = "GROWING"
    MERGED = "MERGED"
    SPLIT = "SPLIT"
    DORMANT = "DORMANT"
    ARCHIVED = "ARCHIVED"

class ContextLifecycle(BaseModel):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_evolved: datetime = Field(default_factory=datetime.utcnow)
    version: int = 1

class ContextMetrics(BaseModel):
    health_score: float = 1.0
    priority_score: float = 0.5
    confidence: float = 1.0

class ContextIntelligence(BaseModel):
    summary: str = ""
    goals: List[str] = Field(default_factory=list)
    participants: List[str] = Field(default_factory=list)

class Context(BaseModel):
    id: str
    name: str
    state: ContextState = ContextState.CREATED
    lifecycle: ContextLifecycle = Field(default_factory=ContextLifecycle)
    metrics: ContextMetrics = Field(default_factory=ContextMetrics)
    intelligence: ContextIntelligence = Field(default_factory=ContextIntelligence)
    knowledge_objects: List[str] = Field(default_factory=list)
