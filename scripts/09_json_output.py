import json

data = {
    "project": "it-class",
    "stack": ["Python", "Flask", "Apache", "Docker"],
    "working": True,
}

print(json.dumps(data, ensure_ascii=False, indent=2))
