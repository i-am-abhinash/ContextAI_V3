import json
import urllib.request

req = urllib.request.Request('http://127.0.0.1:8000/api/dashboard')
response = urllib.request.urlopen(req)
print(response.read().decode('utf-8'))
