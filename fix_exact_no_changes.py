import re
from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
code = frontend_file.read_text(encoding="utf-8")

# 1. Clean up any earlier baseline effects and snapshot lines
lines = code.splitlines()
cleaned_lines = []
skip_until_close = False
brace_balance = 0

for i, line in enumerate(lines):
    if "useEffect(() => {" in line and i + 1 < len(lines) and (
        "profileNeedsBaselineRef" in lines[i + 1] or "captureProfileBaselineRef" in lines[i + 1]
    ):
        skip_until_close = True
        brace_balance = line.count("{") - line.count("}")
        continue
    if skip_until_close:
        brace_balance += line.count("{") - line.count("}")
        if brace_balance <= 0:
            skip_until_close = False
        continue
    if (
        "lastSavedProfileRef.current =" in line
        or "profileNeedsBaselineRef.current =" in line
        or "captureProfileBaselineRef.current =" in line
    ):
        continue
    cleaned_lines.append(line)

code = "\n".join(cleaned_lines)

for marker in ("const currentProfileSnapshot =", "const currentFingerprint ="):
    while marker in code:
        g_start = code.find(marker)
        if_idx = code.find("if (lastSavedProfileRef.current", g_start)
        if if_idx != -1:
            block_open = code.find("{", if_idx)
            depth = 0
            block_end = block_open
            for idx_c in range(block_open, len(code)):
                if code[idx_c] == "{":
                    depth += 1
                elif code[idx_c] == "}":
                    depth -= 1
                    if depth == 0:
                        block_end = idx_c + 1
                        break
            code = code[:g_start] + code[block_end:]
        else:
            break

# 2. Ensure refs are declared cleanly
if "profileNeedsBaselineRef" in code:
    code = code.replace("profileNeedsBaselineRef", "captureProfileBaselineRef")
elif "lastSavedProfileRef" in code:
    code = code.replace(
        "const lastSavedProfileRef = useRef<string>('');",
        "const lastSavedProfileRef = useRef<string>('');\n  const captureProfileBaselineRef = useRef<boolean>(false);",
        1,
    )
else:
    code = code.replace(
        "const [banner,",
        "const lastSavedProfileRef = useRef<string>('');\n  const captureProfileBaselineRef = useRef<boolean>(false);\n  const [banner,",
        1,
    )

# 3. Detect active profile form state variables
candidate_states = [
    "fullName",
    "phone",
    "linkedinUrl",
    "currentLocation",
    "noticePeriod",
    "expectedSalary",
    "targetCompaniesInput",
    "minNotifyScore",
    "savedKeywordsInput",
]
active_states = [s for s in candidate_states if re.search(rf"\b{s}\b", code)]
if not active_states:
    raise RuntimeError("Could not detect profile state variables in frontend/app/page.tsx")

fingerprint_fields = ", ".join(
    f"{s}: typeof {s} === 'string' ? {s}.trim() : {s}" for s in active_states
)
deps_list = ", ".join(active_states)

# 4. Inject fingerprint helper & No-Changes check inside handleSaveProfile
save_fn_match = re.search(r"const\s+handleSaveProfile\s*=\s*async\s*\([^)]*\)\s*=>\s*\{", code)
if not save_fn_match:
    raise RuntimeError("Could not locate handleSaveProfile in frontend/app/page.tsx")

fn_start = save_fn_match.start()
body_open = save_fn_match.end() - 1
prevent_idx = code.find("e.preventDefault();", body_open, body_open + 140)
insert_guard_pos = (prevent_idx + len("e.preventDefault();")) if prevent_idx != -1 else (body_open + 1)

helper_and_effect = f"""
  const getProfileFingerprint = () =>
    JSON.stringify({{ {fingerprint_fields} }});

  useEffect(() => {{
    if (captureProfileBaselineRef.current) {{
      captureProfileBaselineRef.current = false;
      lastSavedProfileRef.current = getProfileFingerprint();
    }}
  }}, [{deps_list}]);

  useEffect(() => {{
    if (!loading && user && !lastSavedProfileRef.current) {{
      lastSavedProfileRef.current = getProfileFingerprint();
    }}
  }}, [loading, user]);
"""

no_change_guard = """
    const currentFingerprint = getProfileFingerprint();
    if (lastSavedProfileRef.current !== '' && lastSavedProfileRef.current === currentFingerprint) {
      showPopup('warning', 'No changes were made since your last save.', 'No Changes');
      return;
    }"""

code = code[:insert_guard_pos] + no_change_guard + code[insert_guard_pos:]

# 5. Update lastSavedProfileRef right after saving to Supabase
write_match = re.search(
    r"\.from\(\s*['\"]profiles['\"]\s*\)\s*\.\s*(upsert|update)\s*\(",
    code[fn_start:],
    re.DOTALL,
)
if write_match:
    abs_write_end = fn_start + write_match.end()
    stmt_end = code.find(";", abs_write_end)
    if stmt_end != -1:
        code = (
            code[: stmt_end + 1]
            + "\n      lastSavedProfileRef.current = currentFingerprint;"
            + code[stmt_end + 1 :]
        )

code = code[:fn_start] + helper_and_effect + "\n  " + code[fn_start:]

# 6. Capture baseline right after loaded profile data populates form state
set_name_idx = code.find("setFullName(")
if set_name_idx != -1:
    line_end = code.find(";", set_name_idx)
    if line_end != -1:
        code = (
            code[: line_end + 1]
            + "\n        captureProfileBaselineRef.current = true;"
            + code[line_end + 1 :]
        )

frontend_file.write_text(code, encoding="utf-8")
print("SUCCESS: Canonical profile fingerprint & No-Changes detection wired to:", active_states)
