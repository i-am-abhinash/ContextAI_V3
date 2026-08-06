from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime

class KnowledgeObject(BaseModel):
    id: str
    source_connector: str
    external_id: str
    created_at: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # AI extracted data
    confidence_score: float = 1.0
    summary: Optional[str] = None

class Communication(KnowledgeObject):
    sender: str
    recipients: list[str]
    subject: Optional[str]
    body: str

class Artifact(KnowledgeObject):
    filename: str
    mime_type: str
    content: str
    file_size: int

class Task(KnowledgeObject):
    title: str
    status: str
    due_date: Optional[datetime]

class Event(KnowledgeObject):
    title: str
    start_time: datetime
    end_time: datetime
    location: Optional[str]

class Entity(KnowledgeObject):
    name: str

class Person(Entity):
    email: Optional[str]
    role: Optional[str]

class Organization(Entity):
    industry: Optional[str]

class Abstract(KnowledgeObject):
    description: str

class Opportunity(Abstract):
    status: str
    deadline: Optional[datetime]

class Project(Abstract):
    status: str
