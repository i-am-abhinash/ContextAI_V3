import lancedb
import pyarrow as pa
import os

class LanceRepo:
    def __init__(self, db_path: str = './lance_db'):
        os.makedirs(db_path, exist_ok=True)
        self.db = lancedb.connect(db_path)
        self._init_schema()

    def _init_schema(self):
        # We define a 384-dim vector space for sentence-transformers (all-MiniLM-L6-v2)
        schema = pa.schema([
            pa.field("id", pa.string()),
            pa.field("vector", pa.list_(pa.float32(), 384)),
            pa.field("text", pa.string())
        ])
        
        if "embeddings" in self.db.table_names():
            self.table = self.db.open_table("embeddings")
        else:
            self.table = self.db.create_table("embeddings", schema=schema)
            
    def save_embedding(self, ko_id: str, text: str, vector: list):
        self.table.add([{
            "id": ko_id,
            "vector": vector,
            "text": text
        }])

    def search(self, vector: list, limit: int = 5):
        results = self.table.search(vector).limit(limit).to_list()
        return results
