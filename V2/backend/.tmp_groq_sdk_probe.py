import re
from pathlib import Path

def read_env_value(path: Path, names: list[str]) -> str | None:
    if not path.exists():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        for name in names:
            m = re.match(rf"^\s*{re.escape(name)}\s*=\s*(.+?)\s*$", line)
            if m:
                return m.group(1).strip().strip('"').strip("'")
    return None

frontend_env = Path(r"e:/Projects/Sanctuary/MLH_PROMPT_TRAIN_PARTY/V2/frontend/.env.local")
backend_env = Path(r"e:/Projects/Sanctuary/MLH_PROMPT_TRAIN_PARTY/V2/backend/.env")
key = read_env_value(frontend_env, ["GROQ_API_KEY", "VITE_GROQ_API_KEY"])
model = (
    read_env_value(backend_env, ["GROQ_MODEL"]) if backend_env.exists() else None
) or read_env_value(frontend_env, ["GROQ_MODEL", "VITE_GROQ_MODEL"]) or "llama-3.3-70b-versatile"
print("sdk_groq_key_found=", bool(key))
print("sdk_groq_model=", model)
if not key:
    raise SystemExit(1)

try:
    from openai import OpenAI
except Exception as e:
    print("sdk_openai_import_error=", type(e).__name__, str(e)[:180])
    raise SystemExit(0)

try:
    client = OpenAI(api_key=key, base_url="https://api.groq.com/openai/v1")
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": "Return exactly two short plain text reflective sentences."}],
        temperature=0.3,
        max_tokens=120,
    )
    text = (resp.choices[0].message.content if resp and resp.choices else None)
    print("sdk_provider_ok= True")
    print("sdk_text_none=", text is None)
    print("sdk_preview=", (text or "")[:160])
except Exception as e:
    print("sdk_provider_ok= False")
    print("sdk_error_type=", type(e).__name__)
    print("sdk_error_msg=", str(e)[:300])
