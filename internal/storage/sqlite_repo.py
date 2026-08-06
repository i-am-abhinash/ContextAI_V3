from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

class ContextModel(Base):
    __tablename__ = 'contexts'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    state = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_evolved = Column(DateTime, default=datetime.utcnow)
    version = Column(Integer, default=1)
    health_score = Column(Float, default=1.0)
    priority_score = Column(Float, default=0.5)

class FolderModel(Base):
    __tablename__ = 'folders'
    path = Column(String, primary_key=True)

class KeyValueModel(Base):
    __tablename__ = 'key_value'
    key = Column(String, primary_key=True)
    value = Column(String, nullable=False)

class SQLiteRepo:
    def __init__(self, db_path: str = 'sqlite:///contextai.db'):
        self.engine = create_engine(db_path, echo=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        
    def save_context(self, context_data: dict):
        session = self.Session()
        try:
            ctx = ContextModel(
                id=context_data['id'],
                name=context_data['name'],
                state=context_data['state'].value,
                version=context_data['lifecycle']['version'],
                health_score=context_data['metrics']['health_score'],
                priority_score=context_data['metrics']['priority_score']
            )
            session.merge(ctx)
            session.commit()
        finally:
            session.close()

    def get_context(self, context_id: str) -> dict:
        session = self.Session()
        try:
            ctx = session.query(ContextModel).filter_by(id=context_id).first()
            if ctx:
                return {
                    "id": ctx.id,
                    "name": ctx.name,
                    "state": ctx.state
                }
            return None
        finally:
            session.close()

    def get_folders(self) -> list[str]:
        session = self.Session()
        try:
            return [f.path for f in session.query(FolderModel).all()]
        finally:
            session.close()
            
    def add_folder(self, path: str):
        session = self.Session()
        try:
            folder = FolderModel(path=path)
            session.merge(folder)
            session.commit()
        finally:
            session.close()
            
    def remove_folder(self, path: str):
        session = self.Session()
        try:
            folder = session.query(FolderModel).filter_by(path=path).first()
            if folder:
                session.delete(folder)
                session.commit()
        finally:
            session.close()

    def get_value(self, key: str) -> str:
        session = self.Session()
        try:
            item = session.query(KeyValueModel).filter_by(key=key).first()
            return item.value if item else None
        finally:
            session.close()

    def set_value(self, key: str, value: str):
        session = self.Session()
        try:
            item = KeyValueModel(key=key, value=value)
            session.merge(item)
            session.commit()
        finally:
            session.close()

    def delete_value(self, key: str):
        session = self.Session()
        try:
            item = session.query(KeyValueModel).filter_by(key=key).first()
            if item:
                session.delete(item)
                session.commit()
        finally:
            session.close()
