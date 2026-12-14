import re
from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
code = frontend_file.read_text(encoding="utf-8")

# 1. Remove the broken baseline useEffect and early currentProfileSnapshot guard
lines = code.splitlines()
cleaned_lines = []
skip_until_close = False
brace_balance = 0

for i, line in enumerate(lines):
    # Skip the standalone useEffect(() => { if (profileNeedsBaselineRef.current) ... });
    if "useEffect(() => {" in line and i + 1 < len(lines) and "profileNeedsBaselineRef.current" in lines[i + 1]:
        skip_until_close = True
        brace_balance = line.count("{") - line.count("}")
        continue
    if skip_until_close:
        brace_balance += line.count("{") - line.count("}")
        if brace_balance <= 0:
            skip_until_close = False
        continue
    if "lastSavedProfileRef.current = " in line:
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

# 2. Locate the profiles upsert/update block and extract editable fields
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

handler_snapshot_expr = "JSON.stringify({ " + ", ".join(stable_entries) + " })"

# 3. Update lastSavedProfileRef right after the upsert statement finishes
stmt_end = code.find(";", obj_end)
if stmt_end != -1:
    code = (
        code[: stmt_end + 1]
        + "\n      lastSavedProfileRef.current = currentProfileSnapshot;"
        + code[stmt_end + 1 :]
    )

# 4. Insert the No-Changes guard AFTER local variables (like companiesList) are initialized
fn_async_idx = code.rfind("async", 0, call_start)
fn_line_start = code.rfind("\n", 0, fn_async_idx)
search_region = code[fn_async_idx:call_start]

comp_decl = re.search(r"const\s+companiesList\s*=\s*(.*?);", search_region, re.DOTALL)
if comp_decl:
    companies_rhs = comp_decl.group(1).strip()
    insert_pos = fn_async_idx + comp_decl.end()
else:
    companies_rhs = "targetCompaniesInput.split(',').map((s) => s.trim()).filter(Boolean)"
    try_idx = code.find("try {", fn_async_idx, call_start)
    insert_pos = try_idx if try_idx != -1 else call_start

guard_code = f"""
    const currentProfileSnapshot = {handler_snapshot_expr};
    if (lastSavedProfileRef.current !== '' && lastSavedProfileRef.current === currentProfileSnapshot) {{
      showPopup('warning', 'No changes were made since your last save.', 'No Changes');
      return;
    }}"""

code = code[:insert_pos] + guard_code + code[insert_pos:]

# 5. Build component-scope baseline useEffect using only state variables (no local companiesList)
component_snapshot_expr = re.sub(r"\bcompaniesList\b", f"({companies_rhs})", handler_snapshot_expr)
baseline_effect = f"""
  useEffect(() => {{
    if (profileNeedsBaselineRef.current) {{
      profileNeedsBaselineRef.current = false;
      lastSavedProfileRef.current = {component_snapshot_expr};
    }}
  }});
"""
code = code[:fn_line_start] + "\n" + baseline_effect + code[fn_line_start:]

frontend_file.write_text(code, encoding="utf-8")
print("SUCCESS: Fixed companiesList initialization order and baseline snapshot!")
