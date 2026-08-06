import json
import urllib.request

req = urllib.request.Request(
    'http://127.0.0.1:8000/api/search', 
    data=json.dumps({'query': 'pdf'}).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
response = urllib.request.urlopen(req)
with open('out.json', 'w', encoding='utf-8') as f:
    f.write(response.read().decode('utf-8'))
