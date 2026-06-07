import json

def update_json(filepath, new_data):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Merge new_data into data
    if "ui" not in data:
        data["ui"] = {}
    if "common" not in data["ui"]:
        data["ui"]["common"] = {}
    
    for k, v in new_data.items():
        data["ui"]["common"][k] = v
            
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

en_additions = {
  "male": "Male",
  "female": "Female",
  "all": "All",
  "beginner": "Beginner",
  "intermediate": "Intermediate",
  "advanced": "Advanced",
  "elite": "Elite"
}

it_additions = {
  "male": "Uomo",
  "female": "Donna",
  "all": "Tutti",
  "beginner": "Principiante",
  "intermediate": "Intermedio",
  "advanced": "Avanzato",
  "elite": "Elite"
}

update_json('src/locales/en/translation.json', en_additions)
update_json('src/locales/it/translation.json', it_additions)
print("Updated common translations")
