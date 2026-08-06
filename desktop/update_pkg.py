import json

path = r'D:\ContextAI_V3\desktop\package.json'
with open(path, 'r') as f:
    data = json.load(f)

data['main'] = 'main.js'
data['scripts']['electron:dev'] = 'concurrently "vite" "electron ."'

with open(path, 'w') as f:
    json.dump(data, f, indent=2)
