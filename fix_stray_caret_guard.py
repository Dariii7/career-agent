import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
globals_file = root / "frontend" / "app" / "globals.css"
page_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.stray_caret.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.stray_caret.bak"))

# 1. Reinforce CSS cursor & caret rules in globals.css
css_code = globals_file.read_text(encoding="utf-8")
marker = "/* === ZEHRA STUDIO GLOBAL SELECTION GUARD === */"
if marker in css_code:
    css_code = css_code.split(marker)[0].rstrip()

extra_css = r"""

/* === ZEHRA STUDIO GLOBAL SELECTION GUARD === */
html,
body,
.zs-main-workspace {
  caret-color: transparent !important;
}

.zs-main-workspace h1,
.zs-main-workspace h2,
.zs-main-workspace h3,
.zs-main-workspace h4,
.zs-main-workspace p,
.zs-main-workspace span,
.zs-main-workspace label,
.zs-main-workspace button,
.zs-main-workspace a,
.zs-main-workspace li,
.zs-main-workspace div {
  caret-color: transparent !important;
}

.zs-main-workspace input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="file"]):not([type="range"]),
.zs-main-workspace textarea,
.zs-main-workspace [contenteditable="true"] {
  caret-color: #f472b6 !important;
  cursor: text !important;
  user-select: text !important;
}

[data-theme='light'] .zs-main-workspace input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="file"]):not([type="range"]),
[data-theme='light'] .zs-main-workspace textarea,
[data-theme='light'] .zs-main-workspace [contenteditable="true"] {
  caret-color: #db2777 !important;
}
"""
globals_file.write_text(css_code + extra_css, encoding="utf-8")

# 2. Add real-time DOM selection guard in frontend/app/page.tsx to remove any collapsed caret outside inputs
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

if "clearStrayCaret" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if not active_tab_line:
        raise RuntimeError("Could not find activeTab state declaration in frontend/app/page.tsx")

    caret_guard_hook = r"""
  // Automatically clear any collapsed text caret placed outside editable inputs/textareas
  useEffect(() => {
    const clearStrayCaret = () => {
      const active = document.activeElement as HTMLElement | null;
      if (
        active &&
        (active.tagName === 'INPUT' ||
          active.tagName === 'TEXTAREA' ||
          active.isContentEditable)
      ) {
        return;
      }
      const sel = window.getSelection();
      if (!sel || sel.rangeCount === 0) return;

      const anchorNode = sel.anchorNode;
      const anchorEl =
        anchorNode?.nodeType === Node.ELEMENT_NODE
          ? (anchorNode as HTMLElement)
          : anchorNode?.parentElement;

      if (anchorEl && anchorEl.closest('input, textarea, [contenteditable="true"]') !== null) {
        return;
      }

      if (sel.isCollapsed) {
        sel.removeAllRanges();
      }
    };

    const blockF7CaretToggle = (e: KeyboardEvent) => {
      if (e.key === 'F7') {
        e.preventDefault();
        clearStrayCaret();
      }
    };

    document.addEventListener('selectionchange', clearStrayCaret);
    document.addEventListener('mouseup', clearStrayCaret);
    document.addEventListener('keyup', clearStrayCaret);
    window.addEventListener('keydown', blockF7CaretToggle);

    return () => {
      document.removeEventListener('selectionchange', clearStrayCaret);
      document.removeEventListener('mouseup', clearStrayCaret);
      document.removeEventListener('keyup', clearStrayCaret);
      window.removeEventListener('keydown', blockF7CaretToggle);
    };
  }, []);
"""
    pos = active_tab_line.end()
    code = code[:pos] + caret_guard_hook + code[pos:]

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Global stray-caret removal guard installed across Zehra Studio!")
