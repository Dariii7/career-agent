import re
import shutil
from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_file, frontend_file.with_suffix(".tsx.nochange2.bak"))
code = frontend_file.read_text(encoding="utf-8")

# 1. Clean up any partial snapshot/baseline snippets from previous runs
lines = code.splitlines()
cleaned_lines = []
skip_until_close = False
brace_balance = 0

for line in lines:
    if "if (!loading && user && !lastSavedProfileRef.current)" in line or "if (profileNeedsBaselineRef.current)" in line:
        skip_until_close = True
        brace_balance = line.count("{") - line.count("}")
        continue
    if skip_until_close:
        brace_balance += line.count("{") - line.count("}")
        if brace_balance <= 0:
            skip_until_close = False
        continue
    if "lastSavedProfileRef.current = " in line or "profileNeedsBaselineRef.current = true" in line:
        continue
    cleaned_lines.append(line)

code = "\n".join(cleaned_lines)

guard_marker = "const currentProfileSnapshot ="
while guard_marker in code:
    g_start = code.find(guard_marker)
    if_idx = code.find("if (lastSavedProfileRef.current", g_start)
    if if_idx != -1:
        block_open = code.find("{", if_idx)
        depth = 0
        block_end = block_open
        for i in range(block_open, len(code)):
            if code[i] == "{":
                depth += 1
            elif code[i] == "}":
                depth -= 1
                if depth == 0:
                    block_end = i + 1
                    break
        code = code[:g_start] + code[block_end:]
    else:
        break

# 2. Ensure lastSavedProfileRef and profileNeedsBaselineRef are declared
if "lastSavedProfileRef" not in code:
    code = code.replace(
        "const [banner,",
        "const lastSavedProfileRef = useRef<string>('');\n  const profileNeedsBaselineRef = useRef<boolean>(false);\n  const [banner,",
        1,
    )
elif "profileNeedsBaselineRef" not in code:
    code = code.replace(
        "const lastSavedProfileRef = useRef<string>('');",
        "const lastSavedProfileRef = useRef<string>('');\n  const profileNeedsBaselineRef = useRef<boolean>(false);",
        1,
    )

# 3. Locate .from('profiles') ... .upsert( or .update( across any whitespace/newlines
profile_write_match = re.search(
    r"\.from\(\s*['\"]profiles['\"]\s*\)\s*\.\s*(upsert|update)\s*\(",
    code,
    re.DOTALL,
)
if not profile_write_match:
    raise RuntimeError("Could not find profiles upsert/update call in frontend/app/page.tsx")

call_start = profile_write_match.start()
obj_start = code.find("{", profile_write_match.end() - 1)
depth = 0
obj_end = obj_start
for i in range(obj_start, len(code)):
    if code[i] == "{":
        depth += 1
    elif code[i] == "}":
        depth -= 1
        if depth == 0:
            obj_end = i
            break

raw_obj_inner = code[obj_start + 1 : obj_end]

# Parse top-level key:value entries safely
entries = []
cur = []
d_paren = d_brack = d_brace = 0
in_str = None
escape = False
for ch in raw_obj_inner:
    if escape:
        cur.append(ch)
        escape = False
        continue
    if ch == "\\":
        cur.append(ch)
        escape = True
        continue
    if in_str:
        cur.append(ch)
        if ch == in_str:
            in_str = None
        continue
    if ch in ("'", '"', "`"):
        in_str = ch
        cur.append(ch)
        continue
    if ch == "(":
        d_paren += 1
    elif ch == ")":
        d_paren -= 1
    elif ch == "[":
        d_brack += 1
    elif ch == "]":
        d_brack -= 1
    elif ch == "{":
        d_brace += 1
    elif ch == "}":
        d_brace -= 1
    elif ch == "," and d_paren == 0 and d_brack == 0 and d_brace == 0:
        item = "".join(cur).strip()
        if item:
            entries.append(item)
        cur = []
        continue
    cur.append(ch)
last_item = "".join(cur).strip()
if last_item:
    entries.append(last_item)

ignored_keys = {"id", "email", "updated_at", "created_at"}
stable_entries = [
    entry for entry in entries
    if entry.split(":", 1)[0].strip().strip("'\"") not in ignored_keys
]

stable_snapshot_expr = "JSON.stringify({ " + ", ".join(stable_entries) + " })"

# 4. Update lastSavedProfileRef right after the save query finishes
stmt_end = code.find(";", obj_end)
if stmt_end != -1:
    code = (
        code[: stmt_end + 1]
        + f"\n      lastSavedProfileRef.current = {stable_snapshot_expr};"
        + code[stmt_end + 1 :]
    )

# 5. Find the enclosing async save handler and inject the No-Changes check + baseline capture
fn_async_idx = code.rfind("async", 0, call_start)
fn_line_start = code.rfind("\n", 0, fn_async_idx)
arrow_idx = code.find("=>", fn_async_idx)
body_open = code.find("{", arrow_idx if arrow_idx != -1 and arrow_idx < call_start else fn_async_idx)
prevent_idx = code.find("e.preventDefault();", body_open, body_open + 160)
insert_pos = (prevent_idx + len("e.preventDefault();")) if prevent_idx != -1 else (body_open + 1)

guard_code = f"""
    const currentProfileSnapshot = {stable_snapshot_expr};
    if (lastSavedProfileRef.current !== '' && lastSavedProfileRef.current === currentProfileSnapshot) {{
      showPopup('warning', 'No changes were made since your last save.', 'No Changes');
      return;
    }}"""

code = code[:insert_pos] + guard_code + code[insert_pos:]

baseline_effect = f"""
  useEffect(() => {{
    if (profileNeedsBaselineRef.current) {{
      profileNeedsBaselineRef.current = false;
      lastSavedProfileRef.current = {stable_snapshot_expr};
    }}
  }});
"""
code = code[:fn_line_start] + "\n" + baseline_effect + code[fn_line_start:]

# 6. Mark baseline capture when profile data loads from Supabase
prof_select_match = re.search(
    r"\.from\(\s*['\"]profiles['\"]\s*\)\s*\.\s*select\(",
    code,
    re.DOTALL,
)
if prof_select_match:
    # Find the next 'if (' check after the profiles select query
    next_if = code.find("if (", prof_select_match.end())
    if next_if != -1 and next_if - prof_select_match.end() < 400:
        if_open = code.find("{", next_if)
        depth = 0
        if_close = if_open
        for i in range(if_open, len(code)):
            if code[i] == "{":
                depth += 1
            elif code[i] == "}":
                depth -= 1
                if depth == 0:
                    if_close = i
                    break
        code = (
            code[:if_close]
            + "\n        profileNeedsBaselineRef.current = true;\n      "
            + code[if_close:]
        )

frontend_file.write_text(code, encoding="utf-8")
print("SUCCESS: Exact No-Changes detection installed!")
