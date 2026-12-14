import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
globals_file = root / "frontend" / "app" / "globals.css"
page_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.uniform_sizes.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.uniform_sizes.bak"))

# ==============================================================================
# 1. ADD GLOBAL UNIFORM CONTROL SIZING RULES TO FRONTEND/APP/GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
uniform_marker = "/* === ZEHRA STUDIO UNIFORM CONTROL SIZING === */"
if uniform_marker in css_code:
    css_code = css_code.split(uniform_marker)[0].rstrip()

uniform_css = r"""

/* === ZEHRA STUDIO UNIFORM CONTROL SIZING === */
.zs-main-workspace input:not([type="checkbox"]):not([type="radio"]):not([type="file"]):not([type="range"]):not(.zs-compact-input),
.zs-main-workspace select:not(.zs-compact-select) {
  height: 44px !important;
  min-height: 44px !important;
  box-sizing: border-box !important;
  font-size: 0.875rem !important;
  line-height: 1.25rem !important;
  border-radius: 0.75rem !important;
  padding-top: 0 !important;
  padding-bottom: 0 !important;
}

.zs-main-workspace select:not(.zs-compact-select) {
  padding-left: 0.875rem !important;
  padding-right: 2.25rem !important;
}

.zs-main-workspace .zs-dropdown-shell {
  height: 44px !important;
  min-height: 44px !important;
  box-sizing: border-box !important;
  border-radius: 0.75rem !important;
}

.zs-main-workspace .zs-dropdown-shell input {
  height: 100% !important;
  min-height: 100% !important;
  border: none !important;
  background: transparent !important;
  box-shadow: none !important;
}

.zs-main-workspace .zs-compact-input {
  height: 34px !important;
  min-height: 34px !important;
  font-size: 0.75rem !important;
  border-radius: 0.5rem !important;
}
"""
globals_file.write_text(css_code + uniform_css, encoding="utf-8")

# ==============================================================================
# 2. STANDARDIZE ALL DROPDOWNS, INPUTS, BUTTONS & FILTER ROWS IN PAGE.TSX
# ==============================================================================
def check_ts_structure(src: str) -> tuple[bool, int, int]:
    i, n, depth, return_depth = 0, len(src), 0, -1
    stack = ["code"]
    while i < n:
        state = stack[-1]
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if state in ("code", "tpl_expr"):
            if ch == "/" and nxt == "/":
                stack.append("line_comment"); i += 2; continue
            if ch == "/" and nxt == "*":
                stack.append("block_comment"); i += 2; continue
            if ch == "'":
                stack.append("sq"); i += 1; continue
            if ch == '"':
                stack.append("dq"); i += 1; continue
            if ch == "`":
                stack.append("tpl"); i += 1; continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if state == "tpl_expr":
                    stack.pop()
                if depth < 0:
                    return False, depth, return_depth
            elif src[i : i + 8] == "return (" and return_depth == -1 and depth <= 1:
                return_depth = depth
        elif state == "line_comment" and ch == "\n":
            stack.pop()
        elif state == "block_comment" and ch == "*" and nxt == "/":
            stack.pop(); i += 2; continue
        elif state == "sq":
            if ch == "\\": i += 2; continue
            if ch == "'": stack.pop()
        elif state == "dq":
            if ch == "\\": i += 2; continue
            if ch == '"': stack.pop()
        elif state == "tpl":
            if ch == "\\": i += 2; continue
            if ch == "$" and nxt == "{":
                depth += 1; stack.append("tpl_expr"); i += 2; continue
            if ch == "`": stack.pop()
        i += 1
    return (depth == 0 and return_depth == 1), depth, return_depth


code = page_file.read_text(encoding="utf-8")

# 2a. Attach `zs-main-workspace` class to the root page wrapper
if "zs-main-workspace" not in code:
    code = code.replace(
        'className="min-h-screen',
        'className="zs-main-workspace min-h-screen',
        1,
    )

# 2b. Tag all 4 custom dropdown shells with `zs-dropdown-shell h-11` and their inner search inputs with `zs-compact-input`
old_shell_class = 'className="flex items-center w-full max-w-full min-w-0 rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500 transition-all shadow-2xs"'
new_shell_class = 'className="zs-dropdown-shell h-11 flex items-center w-full max-w-full min-w-0 rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500 transition-all shadow-2xs"'
code = code.replace(old_shell_class, new_shell_class)

old_sub_shell_class = 'className="flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500"'
new_sub_shell_class = 'className="zs-dropdown-shell h-11 flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500"'
code = code.replace(old_sub_shell_class, new_sub_shell_class)

# Ensure toggle chevron buttons inside custom dropdown shells are full height (`h-full flex items-center justify-center`)
code = code.replace(
    'className="px-3 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 hover:text-indigo-700 rounded-r-xl text-xs font-bold shrink-0 transition-colors"',
    'className="h-full px-3 flex items-center justify-center border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 hover:text-indigo-700 rounded-r-xl text-xs font-bold shrink-0 transition-colors"',
)
code = code.replace(
    'className="px-2.5 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"',
    'className="h-full px-3 flex items-center justify-center border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"',
)
code = code.replace(
    'className="px-3 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"',
    'className="h-full px-3 flex items-center justify-center border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"',
)

# Tag compact search inputs inside dropdown menus with `zs-compact-input` so they stay compact
code = code.replace(
    'className="w-full px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"',
    'className="zs-compact-input w-full px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"',
)
code = code.replace(
    'className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"',
    'className="zs-compact-input w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"',
)

# 2c. Align "Work Mode / Location Hub" select and "Reset Filters" button to exact 44px (`h-11`)
code = code.replace(
    'className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50 text-sm font-medium text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"',
    'className="w-full h-11 px-3.5 rounded-xl border border-slate-200 bg-white text-sm font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"',
)
code = code.replace(
    'className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50 text-xs font-bold text-slate-700 hover:bg-slate-100"',
    'className="w-full h-11 px-3.5 rounded-xl border border-slate-200 bg-white text-xs font-bold text-slate-700 hover:bg-slate-100 transition-colors"',
)

# 2d. Fix the second row in Job Alerts ("Filter alerts by SAS skill..." + "All Portals & Sources")
#     so both boxes have identical 44px height, crisp icon spacing, unclipped text, and balanced widths
old_skill_box_re = re.compile(
    r'<div className="relative flex-1 min-w-\[220px\]">.*?</div>\s*(?=<select)',
    re.DOTALL,
)
skill_m = old_skill_box_re.search(code)
if skill_m:
    orig_skill_box = skill_m.group(0)
    val_m = re.search(r"value=\{([^}]+)\}", orig_skill_box)
    chg_m = re.search(r"onChange=\{([^}]+)\}", orig_skill_box)
    clr_m = re.search(r"onClick=\{([^}]+)\}", orig_skill_box)
    v_expr = val_m.group(1).strip() if val_m else "alertSearchFilter"
    c_expr = chg_m.group(1).strip() if chg_m else "(e) => setAlertSearchFilter(e.target.value)"
    x_expr = clr_m.group(1).strip() if clr_m else "() => setAlertSearchFilter('')"

    # Also match the immediately following <select> ("All Portals & Sources") to equalize its height & width
    after_skill = code[skill_m.end() :]
    portal_sel_m = re.match(r"\s*<select[^>]*>.*?</select>", after_skill, re.DOTALL)
    if portal_sel_m:
        portal_select_html = portal_sel_m.group(0)
        # Normalize the <select> className to h-11 w-full rounded-xl
        portal_select_html = re.sub(
            r'className="[^"]*"',
            'className="w-full h-11 px-3.5 rounded-xl border border-slate-200 bg-white text-sm font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"',
            portal_select_html,
            count=1,
        )

        balanced_row_jsx = f"""<div className="grid grid-cols-1 md:grid-cols-12 gap-3 w-full items-center">
                <div className="md:col-span-7 zs-dropdown-shell h-11 flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
                  <span className="pl-3.5 pr-2 text-slate-500 text-sm select-none shrink-0">🔍</span>
                  <input
                    type="text"
                    value={{{v_expr}}}
                    onChange={{{c_expr}}}
                    placeholder="Filter alerts by SAS skill (SDTM, ADaM, Macros, EG)..."
                    className="w-full min-w-0 flex-1 h-full pr-2 text-sm text-slate-800 bg-transparent focus:outline-none"
                  />
                  {{{v_expr} && (
                    <button
                      type="button"
                      onClick={{{x_expr}}}
                      title="Clear skill search"
                      className="px-3 h-full flex items-center text-slate-400 hover:text-rose-600 font-bold text-sm shrink-0"
                    >
                      ×
                    </button>
                  )}}
                </div>
                <div className="md:col-span-5 w-full">
                  {portal_select_html.strip()}
                </div>
              </div>"""

        replace_end = skill_m.end() + portal_sel_m.end()
        code = code[: skill_m.start()] + balanced_row_jsx + code[replace_end:]
        print("Aligned SAS Skill Search box and All Portals & Sources dropdown to identical 44px height!")

# 2e. Normalize any remaining py-2 / py-2.5 / py-3 / p-2.5 on single-line inputs & selects across all tabs
code = re.sub(
    r'(<(?:input|select)\b[^>]*?\bclassName="[^"]*?)\b(?:py-1\.5|py-2|py-2\.5|py-3|p-2|p-2\.5)\b',
    r'\1 h-11 py-0',
    code,
)

# 2f. Normalize primary form action buttons ("Save Company", "Generate Referral Note", "Run AI Match", "Save Profile")
#     to consistent 44px-46px height (`min-h-[44px] py-2.5 rounded-xl`)
for btn_label in [
    "Save Company",
    "Generate Referral Note & LinkedIn Search",
    "Run AI Match & Trigger Alert",
    "Save Profile & Auto-Apply Settings",
]:
    idx_b = code.find(btn_label)
    if idx_b != -1:
        b_open = code.rfind("<button", 0, idx_b)
        if b_open != -1:
            tag_head = code[b_open:idx_b]
            tag_head_fixed = tag_head.replace("py-3", "min-h-[44px] py-2.5").replace("py-2 ", "min-h-[44px] py-2.5 ")
            code = code[:b_open] + tag_head_fixed + code[idx_b:]

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Unified 44px box heights, border radii, and aligned filter rows across the entire website!")
