import re
import shutil
from pathlib import Path

page_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(page_file, page_file.with_suffix(".tsx.date_ssr_fix.bak"))
code = page_file.read_text(encoding="utf-8")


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


# 1. Replace unstable `new Date()` inside `useState` initializer with deterministic SSR defaults
#    and hydrate the live date + greeting inside `useEffect` after mount
old_state_block = re.compile(
    r"const\s+\[calSelectedIso,\s*setCalSelectedIso\]\s*=\s*useState<string>\(\(\)\s*=>\s*\{.*?\}\);\s*useEffect\(\(\)\s*=>\s*\{.*?zehra_calendar_notes_v1.*?\},\s*\[\]\);",
    re.DOTALL,
)

replacement_state_block = r"""const [todayIso, setTodayIso] = useState<string>('2026-12-14');
  const [zehraGreeting, setZehraGreeting] = useState<string>('Welcome back');
  const [calSelectedIso, setCalSelectedIso] = useState<string>('2026-12-14');

  useEffect(() => {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, '0');
    const d = String(now.getDate()).padStart(2, '0');
    const liveIso = `${y}-${m}-${d}`;

    setTodayIso(liveIso);
    setCalSelectedIso(liveIso);
    setCalViewDate(new Date(y, now.getMonth(), 1));

    const hr = now.getHours();
    setZehraGreeting(hr < 12 ? 'Good morning' : hr < 17 ? 'Good afternoon' : 'Good evening');

    try {
      const savedNotes = window.localStorage.getItem('zehra_calendar_notes_v1');
      if (savedNotes) {
        const parsed = JSON.parse(savedNotes);
        if (parsed && typeof parsed === 'object') {
          setCalNotesByDate(parsed);
          setCalNoteDraft(parsed[liveIso] || '');
        }
      }
    } catch {
      // Ignore storage read issue
    }
  }, []);"""

if old_state_block.search(code):
    code = old_state_block.sub(replacement_state_block, code, count=1)
    print("Replaced calSelectedIso useState initializer with deterministic state + client useEffect.")
else:
    raise RuntimeError("Could not locate calSelectedIso state block in frontend/app/page.tsx")

# 2. Remove `const nowObj = new Date();` from the calendar render body (use `todayIso` state instead)
old_render_now = """const nowObj = new Date();
                  const todayIso = `${nowObj.getFullYear()}-${String(nowObj.getMonth() + 1).padStart(2, '0')}-${String(nowObj.getDate()).padStart(2, '0')}`;"""
if old_render_now in code:
    code = code.replace(old_render_now, "// Using client-hydrated todayIso state", 1)
    print("Removed render-time new Date() from Interview Calendar grid.")

# 3. Replace render-time `new Date().getHours()` in the top welcome banner with `zehraGreeting` state
old_banner_greet = re.compile(
    r"\{\(\(\)\s*=>\s*\{\s*const\s+hr\s*=\s*new\s+Date\(\)\.getHours\(\);.*?\}\)\(\)\}",
    re.DOTALL,
)
if old_banner_greet.search(code):
    code = old_banner_greet.sub("{`${zehraGreeting}, Zehra ✨`}", code, count=1)
    print("Replaced render-time greeting new Date() with client-hydrated zehraGreeting.")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Resolved Next.js 16 unstable new Date() prerender error!")
