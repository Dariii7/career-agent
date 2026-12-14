from pathlib import Path

backend_main = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\backend\main.py")
code = backend_main.read_text(encoding="utf-8")

target = "class CustomReferralRequest(BaseModel):"
if target not in code:
    raise RuntimeError("Could not find CustomReferralRequest in backend/main.py")

required_imports = (
    "import json\n"
    "import os\n"
    "import re\n"
    "from datetime import datetime, timezone\n"
    "import httpx\n"
    "from pydantic import BaseModel\n\n"
)

if "from pydantic import BaseModel" not in code:
    code = code.replace(target, required_imports + target, 1)
    backend_main.write_text(code, encoding="utf-8")
    print("Added missing BaseModel & runtime imports to backend/main.py.")
else:
    print("BaseModel import already present.")
