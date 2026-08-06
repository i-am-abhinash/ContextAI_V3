import kuzu
import json
import os

class KuzuRepo:
    def __init__(self, db_path: str = './kuzu_db'):
        # db_path cannot be an existing directory in some kuzu versions
        if os.path.isdir(db_path):
            pass # We leave it to kuzu
        self.db = kuzu.Database(db_path)
        self.conn = kuzu.Connection(self.db)
        self._init_schema()
        
    def _init_schema(self):
        # Create node tables if they don't exist
        try:
            self.conn.execute("CREATE NODE TABLE Context (id STRING, name STRING, state STRING, PRIMARY KEY (id))")
            self.conn.execute("CREATE NODE TABLE KnowledgeObject (id STRING, type STRING, source STRING, external_id STRING, importance_score DOUBLE, metadata STRING, PRIMARY KEY (id))")
            self.conn.execute("CREATE NODE TABLE Entity (id STRING, name STRING, label STRING, PRIMARY KEY (id))")
            self.conn.execute("CREATE REL TABLE BELONGS_TO (FROM KnowledgeObject TO Context)")
            self.conn.execute("CREATE REL TABLE RELATED_TO (FROM KnowledgeObject TO KnowledgeObject, confidence DOUBLE)")
            self.conn.execute("CREATE REL TABLE REFERENCES (FROM KnowledgeObject TO Entity)")
        except Exception as e:
            # Tables likely already exist, try to upgrade schema
            try:
                self.conn.execute("ALTER TABLE Entity ADD label STRING DEFAULT 'UNKNOWN'")
            except:
                pass
            try:
                self.conn.execute("ALTER TABLE KnowledgeObject ADD external_id STRING DEFAULT ''")
            except:
                pass
            try:
                self.conn.execute("ALTER TABLE KnowledgeObject ADD importance_score DOUBLE DEFAULT 0.0")
            except:
                pass
            
    def save_context_node(self, context_id: str, name: str, state: str):
        query = "MERGE (c:Context {id: $id}) SET c.name = $name, c.state = $state"
        self.conn.execute(query, {"id": context_id, "name": name, "state": state})
        
    def save_ko_node(self, ko_id: str, type_name: str, source: str, metadata: dict, external_id: str = "", importance_score: float = 0.0):
        query = "MERGE (k:KnowledgeObject {id: $id}) SET k.type = $type, k.source = $source, k.external_id = $external_id, k.importance_score = $importance_score, k.metadata = $meta"
        self.conn.execute(query, {"id": ko_id, "type": type_name, "source": source, "external_id": external_id, "importance_score": importance_score, "meta": json.dumps(metadata)})
        
    def link_ko_to_context(self, ko_id: str, context_id: str):
        query = """
        MATCH (k:KnowledgeObject {id: $ko_id}), (c:Context {id: $ctx_id})
        MERGE (k)-[:BELONGS_TO]->(c)
        """
        self.conn.execute(query, {"ko_id": ko_id, "ctx_id": context_id})
        
        # Boost importance score for emails that get linked to a context
        try:
            boost_query = """
            MATCH (k:KnowledgeObject {id: $ko_id})
            WHERE k.type = 'Email'
            SET k.importance_score = 1.0
            """
            self.conn.execute(boost_query, {"ko_id": ko_id})
        except:
            pass

    def close(self):
        self.conn.close()
