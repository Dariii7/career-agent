import re
import shutil
from pathlib import Path

app_dir = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app")
frontend_file = app_dir / "page.tsx"
hover_bak = app_dir / "page.tsx.hover.bak"

if not hover_bak.exists():
    raise RuntimeError("Backup file page.tsx.hover.bak not found.")

code = hover_bak.read_text(encoding="utf-8")

# 1. Verify which profile state variables exist in this file
all_possible_states = [
    ("fullName", "full_name", "str"),
    ("phone", "phone", "str"),
    ("linkedinUrl", "linkedin_url", "str"),
    ("currentLocation", "current_location", "str"),
    ("noticePeriod", "notice_period", "str"),
    ("expectedSalary", "expected_salary", "str"),
    ("minNotifyScore", "min_notify_score", "num"),
    ("targetCompaniesInput", "target_companies", "arr"),
]
active = [(st, col, kind) for st, col, kind in all_possible_states if re.search(rf"\b{st}\b", code)]

def state_expr(st: str, kind: str) -> str:
    if kind == "str":
        return f"({st} || '').trim()"
    if kind == "num":
        return f"Number({st} ?? 70)"
    return f"({st} || '').split(',').map((s) => s.trim()).filter(Boolean).join(',')"

def db_expr(col: str, kind: str) -> str:
    if kind == "str":
        return f"(p.{col} || '').trim()"
    if kind == "num":
        return f"Number(p.{col} ?? 70)"
    return f"(Array.isArray(p.{col}) ? p.{col}.map((s: any) => String(s).trim()).filter(Boolean).join(',') : '')"

state_snapshot_js = "JSON.stringify({ " + ", ".join(f"{col}: {state_expr(st, kind)}" for st, col, kind in active) + " })"
db_snapshot_js = "JSON.stringify({ " + ", ".join(f"{col}: {db_expr(col, kind)}" for st, col, kind in active) + " })"

# 2. Set baseline snapshot inside loadAllData right after setFullName(...) when profRes.data loads
set_name_idx = code.find("setFullName(")
if set_name_idx != -1:
    line_end = code.find(";", set_name_idx)
    if line_end != -1:
        baseline_snippet = f"""
        const p = profRes.data;
        lastSavedProfileRef.current = {db_snapshot_js};"""
        code = code[: line_end + 1] + baseline_snippet + code[line_end + 1 :]

# 3. Add No-Changes check at the top of handleSaveProfile & update baseline after upsert succeeds
save_match = re.search(r"const\s+handleSaveProfile\s*=\s*async\s*\([^)]*\)\s*=>\s*\{", code)
if not save_match:
    raise RuntimeError("Could not find handleSaveProfile in page.tsx")

fn_start = save_match.start()
body_open = save_match.end() - 1
prevent_idx = code.find("e.preventDefault();", body_open, body_open + 140)
guard_insert_pos = (prevent_idx + len("e.preventDefault();")) if prevent_idx != -1 else (body_open + 1)

guard_snippet = f"""
    const currentProfileFingerprint = {state_snapshot_js};
    if (lastSavedProfileRef.current !== '' && lastSavedProfileRef.current === currentProfileFingerprint) {{
      showPopup('warning', 'No changes were made since your last save.', 'No Changes');
      return;
    }}"""

code = code[:guard_insert_pos] + guard_snippet + code[guard_insert_pos:]

# Update lastSavedProfileRef right after the profiles upsert/update statement completes
write_match = re.search(
    r"\.from\(\s*['\"]profiles['\"]\s*\)\s*\.\s*(upsert|update)\s*\(",
    code[fn_start:],
    re.DOTALL,
)
if write_match:
    stmt_end = code.find(";", fn_start + write_match.end())
    if stmt_end != -1:
        code = (
            code[: stmt_end + 1]
            + "\n      lastSavedProfileRef.current = currentProfileFingerprint;"
            + code[stmt_end + 1 :]
        )

# 4. Sanity-check balanced curly braces before writing
open_braces = code.count("{")
close_braces = code.count("}")
if open_braces != close_braces:
    raise RuntimeError(f"Brace mismatch detected ({open_braces} open vs {close_braces} close); aborting write.")

frontend_file.write_text(code, encoding="utf-8")
print(f"SUCCESS: Restored clean build & wired No-Changes check across {len(active)} profile fields!")
