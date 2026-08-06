import json
import urllib.request

req = urllib.request.Request('http://127.0.0.1:8000/api/contexts')
response = urllib.request.urlopen(req)
with open('out_contexts.json', 'w', encoding='utf-8') as f:
    f.write(response.read().decode('utf-8'))
