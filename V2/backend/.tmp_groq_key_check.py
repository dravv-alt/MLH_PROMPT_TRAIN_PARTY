import os
from pathlib import Path

env_path = Path(r"e:/Projects/Sanctuary/MLH_PROMPT_TRAIN_PARTY/V2/frontend/.env.local")
keys = ["GROQ_API_KEY", "VITE_GROQ_API_KEY"]
value = None
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        for k in keys:
            if line.startswith(f"{k}="):
                value = line.split("=", 1)[1].strip()
                break
        if value:
            break

print("groq_key_found=", bool(value))
