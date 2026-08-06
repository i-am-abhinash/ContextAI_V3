import kuzu
db = kuzu.Database('data/v3_graph_v3')
conn = kuzu.Connection(db)
res = conn.execute("MATCH (k:KnowledgeObject) WHERE k.type = 'Email' RETURN k LIMIT 1")
while res.has_next():
    row = res.get_next()
    print(row[0])
