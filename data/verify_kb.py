# data/verify_kb.py
import os

KB = "knowledge_base"
total = 0

for folder in os.listdir(KB):
    folder_path = os.path.join(KB, folder)
    if os.path.isdir(folder_path):
        files = os.listdir(folder_path)
        total += len(files)
        print(f"knowledge_base/{folder}/: {len(files)} files")
        for f in files:
            size = os.path.getsize(os.path.join(folder_path, f))
            print(f"    {f} ({size} bytes)")

print(f"\nTotal knowledge base files: {total}")