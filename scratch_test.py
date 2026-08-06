import sys
sys.path.append('.')
from internal.storage.kuzu_repo import KuzuRepo
try:
    db = KuzuRepo('data/v3_graph_v3')
    res = db.conn.execute("MATCH (k:KnowledgeObject) WHERE lower(k.external_id) CONTAINS lower('pdf') RETURN k.external_id")
    while res.has_next():
        print(res.get_next())
except Exception as e:
    print('ERROR:', e)
