import json

def update_json(filepath, new_data):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Merge new_data into data
    for key, val in new_data.items():
        if isinstance(val, dict) and key in data:
            data[key].update(val)
        else:
            data[key] = val
            
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

en_additions = {
  "ui": {
    "common": {
      "select": "Select...",
    }
  }
}

it_additions = {
  "ui": {
    "common": {
      "select": "Seleziona...",
    }
  }
}

update_json('src/locales/en/translation.json', en_additions)
update_json('src/locales/it/translation.json', it_additions)
print("Updated Select translation")
