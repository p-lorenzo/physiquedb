import json
import os

WORKFLOW_FILE = "/home/plorenzo/Documenti/physiquedb/backend/scripts/workflow_ideogram4.json"
with open(WORKFLOW_FILE) as f:
    workflow = json.load(f)

text_nodes = []
for node_id, node in workflow.items():
    if not isinstance(node, dict):
        print(f"Skipping {node_id}: not a dict")
        continue
    class_type = node.get("class_type", "")
    if "CLIPTextEncode" in class_type:
        title = node.get("_meta", {}).get("title", "")
        text_nodes.append((node_id, node, title))

print(f"Found {len(text_nodes)} text nodes.")
