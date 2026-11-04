import json
with open("sample_json.json", "r") as f:
    data = json.load(f)
print(data)