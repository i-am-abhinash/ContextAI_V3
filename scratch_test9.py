lines = []
with open('cmd/windows/server.py', 'r') as f:
    for i, line in enumerate(f):
        if '/api/open' in line:
            print(f"Match on line {i+1}: {line.strip()}")
