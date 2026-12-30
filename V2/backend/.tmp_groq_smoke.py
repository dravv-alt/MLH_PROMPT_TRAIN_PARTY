import os
import re
from pathlib import Path
from fastapi.testclient import TestClient

def read_env_value(path: Path, names: list[str]) -> str | None:
    if not path.exists():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    for line in lines:
        for name in names:
            m = re.match(rf"^\s*{re.escape(name)}\s*=\s*(.+?)\s*$", line)
            if m:
                return m.group(1).strip().strip('"').strip("'")
    return None

env_path = Path(r"e:/Projects/Sanctuary/MLH_PROMPT_TRAIN_PARTY/V2/frontend/.env.local")
groq_key = read_env_value(env_path, ["GROQ_API_KEY", "VITE_GROQ_API_KEY"])
if not groq_key:
    print("SMOKE_RESULT: no Groq key found")
    raise SystemExit(1)

os.environ.pop("GEMINI_API_KEY", None)
os.environ["GROQ_API_KEY"] = groq_key
os.environ["PYTHONPATH"] = "."

from main import app
from app.api.routes import get_current_user_id
from app.services.groq_client import groq_reflector
from app.services.gemini_client import gemini_reflector

app.dependency_overrides[get_current_user_id] = lambda: "usr_smoke"
client = TestClient(app)
resp = client.post(
    "/chat",
    json={
        "message": "I keep replaying this argument with my manager, and I feel both angry and ashamed.",
        "session_id": None,
        "casual_mode": False,
    },
)
data = resp.json()
print("gemini_enabled=", gemini_reflector.enabled)
print("groq_enabled=", groq_reflector.enabled)
print("status=", resp.status_code)
print("safety_mode=", data.get("safety_mode"))
print("session_id_present=", bool(data.get("session_id")))
print("response_preview=", (data.get("response_text") or "")[:220])
