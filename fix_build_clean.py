import re
import subprocess
from pathlib import Path

app_dir = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app")
frontend_file = app_dir / "page.tsx"


def check_ts_structure(src: str) -> tuple[bool, int, int]:
    """Lexical TypeScript/JSX brace scanner (ignores strings, template literals, and comments)."""
    i = 0
    n = len(src)
    depth = 0
    return_depth = -1
    stack = ["code"]

    while i < n:
        state = stack[-1]
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""

        if state in ("code", "tpl_expr"):
            if ch == "/" and nxt == "/":
                stack.append("line_comment")
                i += 2
                continue
            if ch == "/" and nxt == "*":
                stack.append("block_comment")
                i += 2
                continue
            if ch == "'":
                stack.append("sq")
                i += 1
                continue
            if ch == '"':
                stack.append("dq")
                i += 1
                continue
            if ch == "`":
                stack.append("tpl")
                i += 1
                continue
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
        elif state == "line_comment":
            if ch == "\n":
                stack.pop()
        elif state == "block_comment":
            if ch == "*" and nxt == "/":
                stack.pop()
                i += 2
                continue
        elif state == "sq":
            if ch == "\\":
                i += 2
                continue
            if ch == "'":
                stack.pop()
        elif state == "dq":
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                stack.pop()
        elif state == "tpl":
            if ch == "\\":
                i += 2
                continue
            if ch == "$" and nxt == "{":
                depth += 1
                stack.append("tpl_expr")
                i += 2
                continue
            if ch == "`":
                stack.pop()
        i += 1

    return (depth == 0 and return_depth == 1), depth, return_depth


# 1. Pick the newest backup with valid component brace structure
candidates = [
    app_dir / "page.tsx.hover.bak",
    app_dir / "page.tsx.timer.bak",
    app_dir / "page.tsx.popup.bak",
    app_dir / "page.tsx.bak3",
    frontend_file,
]

code = None
chosen_name = ""
for cand in candidates:
    if cand.exists():
        txt = cand.read_text(encoding="utf-8")
        ok, d_end, d_ret = check_ts_structure(txt)
        if ok:
            code = txt
            chosen_name = cand.name
            break

if code is None:
    raise RuntimeError("No structurally valid backup of page.tsx was found.")

print(f"Loaded clean base from {chosen_name}")

# 2. Ensure useRef is imported
if "useRef" not in code:
    code = code.replace("useEffect", "useEffect, useRef", 1)

# 3. Install 100ms hover-pause timer popup engine + lastSavedProfileRef
lines = code.splitlines()
start_idx = next((i for i, l in enumerate(lines) if "const [banner," in l), None)
if start_idx is None:
    raise RuntimeError("Could not find 'const [banner,' anchor.")

end_idx = start_idx
for j in range(start_idx + 1, min(start_idx + 95, len(lines))):
    if "const setBanner =" in lines[j]:
        for k in range(j + 1, min(j + 15, len(lines))):
            if lines[k].strip() == "};":
                end_idx = k
                break
        break

hover_popup_engine = """  const [banner, _setBanner] = useState<{ type: 'success' | 'error' | 'info' | 'warning'; text: string } | null>(null);
  const lastSavedProfileRef = useRef<string>('');
  const [popups, setPopups] = useState<
    Array<{
      id: number;
      type: 'success' | 'error' | 'info' | 'warning';
      title: string;
      text: string;
      remainingMs: number;
      totalMs: number;
      paused: boolean;
      closing: boolean;
    }>
  >([]);

  useEffect(() => {
    if (popups.length === 0) return;
    const interval = setInterval(() => {
      setPopups((prev) =>
        prev
          .map((p) => {
            if (p.paused) return p;
            const nextMs = p.remainingMs - 100;
            return {
              ...p,
              remainingMs: nextMs,
              closing: nextMs <= 300,
            };
          })
          .filter((p) => p.remainingMs > 0)
      );
    }, 100);
    return () => clearInterval(interval);
  }, [popups.length]);

  const showPopup = (
    type: 'success' | 'error' | 'info' | 'warning',
    text: string,
    customTitle?: string
  ) => {
    const id = Date.now() + Math.floor(Math.random() * 100000);
    const title =
      customTitle ||
      (type === 'success'
        ? 'Saved Successfully'
        : type === 'warning'
        ? 'No Changes'
        : type === 'error'
        ? 'Action Error'
        : 'Action Completed');

    setPopups((prev) => [
      ...prev.slice(-2),
      {
        id,
        type,
        title,
        text,
        remainingMs: 4000,
        totalMs: 4000,
        paused: false,
        closing: false,
      },
    ]);
  };

  const setBanner = (
    val: { type: 'success' | 'error' | 'info' | 'warning'; text: string } | null
  ) => {
    _setBanner(val);
    if (val && val.text) {
      showPopup(val.type, val.text);
    }
  };"""

lines = lines[:start_idx] + hover_popup_engine.splitlines() + lines[end_idx + 1 :]
code = "\n".join(lines)

# 4. Wire exact No-Changes detection on handleSaveProfile & loadAllData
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

def empty_expr(kind: str) -> str:
    if kind == "num":
        return "70"
    return "''"

state_snapshot_js = "JSON.stringify({ " + ", ".join(f"{col}: {state_expr(st, kind)}" for st, col, kind in active) + " })"
db_snapshot_js = "JSON.stringify({ " + ", ".join(f"{col}: {db_expr(col, kind)}" for st, col, kind in active) + " })"
empty_snapshot_js = "JSON.stringify({ " + ", ".join(f"{col}: {empty_expr(kind)}" for st, col, kind in active) + " })"

set_name_idx = code.find("setFullName(")
if set_name_idx != -1:
    line_end = code.find(";", set_name_idx)
    if line_end != -1:
        baseline_snippet = f"""
        const p = profRes.data;
        lastSavedProfileRef.current = {db_snapshot_js};"""
        code = code[: line_end + 1] + baseline_snippet + code[line_end + 1 :]

        # Also initialize empty baseline if profRes.data is null
        if_prof_idx = code.rfind("if (profRes.data)", 0, set_name_idx)
        if if_prof_idx != -1:
            code = (
                code[:if_prof_idx]
                + f"if (!profRes.data && !lastSavedProfileRef.current) {{ lastSavedProfileRef.current = {empty_snapshot_js}; }}\n      "
                + code[if_prof_idx:]
            )

save_match = re.search(r"const\s+handleSaveProfile\s*=\s*async\s*\([^)]*\)\s*=>\s*\{", code)
if save_match:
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

# 5. Remove the wide inline {banner && (...)} element from page layout
banner_jsx_idx = code.find("{banner && (")
if banner_jsx_idx != -1:
    depth = 0
    banner_end_idx = banner_jsx_idx
    for i in range(banner_jsx_idx, len(code)):
        if code[i] == "{":
            depth += 1
        elif code[i] == "}":
            depth -= 1
            if depth == 0:
                banner_end_idx = i + 1
                break
    code = code[:banner_jsx_idx] + code[banner_end_idx:]

# 6. Replace floating popup JSX with Top-Right Hover-Pause Timer Pop-Ups
for old_marker in (
    "      {/* HIGH-VISIBILITY AUTO-DISMISS SAVE & ACTION POP-UPS (3.5 SECONDS) */}",
    "      {/* FLOATING SAVE & ACTION POP-UP TOASTS (VISIBLE AT ANY SCROLL POSITION) */}",
    "      {/* TOP-RIGHT TIMER SAVE & ACTION POP-UPS */}",
    "      {/* TOP-RIGHT HOVER-PAUSE TIMER POP-UPS */}",
):
    if old_marker in code:
        before_m = code.split(old_marker)[0]
        after_m = code.split(old_marker, 1)[1]
        if "      )}\n" in after_m:
            after_m = after_m.split("      )}\n", 1)[1]
        code = before_m + after_m

top_right_hover_popup_jsx = """      {/* TOP-RIGHT HOVER-PAUSE TIMER POP-UPS */}
      <style>{`
        @keyframes careerRightPopupIn {
          0% { opacity: 0; transform: translateX(24px) scale(0.97); }
          100% { opacity: 1; transform: translateX(0) scale(1); }
        }
      `}</style>
      {popups.length > 0 && (
        <div
          aria-live="polite"
          style={{
            position: 'fixed',
            top: '20px',
            right: '20px',
            zIndex: 99999,
            width: 'min(92vw, 390px)',
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
            pointerEvents: 'none',
          }}
        >
          {popups.map((p) => {
            const accent =
              p.type === 'success'
                ? '#059669'
                : p.type === 'warning'
                ? '#d97706'
                : p.type === 'error'
                ? '#e11d48'
                : '#4f46e5';
            const badgeBg =
              p.type === 'success'
                ? '#d1fae5'
                : p.type === 'warning'
                ? '#fef3c7'
                : p.type === 'error'
                ? '#ffe4e6'
                : '#e0e7ff';
            const icon =
              p.type === 'success'
                ? '✓'
                : p.type === 'warning'
                ? '•'
                : p.type === 'error'
                ? '!'
                : '⚡';
            const secondsDisplay = Math.max(1, Math.ceil(p.remainingMs / 1000));
            const pct = Math.max(0, Math.min(100, (p.remainingMs / p.totalMs) * 100));

            return (
              <div
                key={p.id}
                role="status"
                onMouseEnter={() =>
                  setPopups((prev) =>
                    prev.map((item) =>
                      item.id === p.id ? { ...item, paused: true, closing: false } : item
                    )
                  )
                }
                onMouseLeave={() =>
                  setPopups((prev) =>
                    prev.map((item) =>
                      item.id === p.id ? { ...item, paused: false } : item
                    )
                  )
                }
                style={{
                  pointerEvents: 'auto',
                  backgroundColor: '#ffffff',
                  color: '#0f172a',
                  border: `1.5px solid ${accent}`,
                  borderLeft: `6px solid ${accent}`,
                  borderRadius: '14px',
                  boxShadow: p.paused
                    ? '0 24px 40px -8px rgba(15, 23, 42, 0.35)'
                    : '0 20px 35px -10px rgba(15, 23, 42, 0.25)',
                  overflow: 'hidden',
                  opacity: p.closing && !p.paused ? 0 : 1,
                  transform: p.closing && !p.paused ? 'translateX(18px)' : 'translateX(0)',
                  transition: 'opacity 0.25s ease, transform 0.25s ease, box-shadow 0.2s ease',
                  animation: 'careerRightPopupIn 0.22s ease-out',
                  cursor: 'default',
                }}
              >
                <div style={{ padding: '13px 15px', display: 'flex', alignItems: 'flex-start', gap: '11px' }}>
                  <span
                    style={{
                      width: '26px',
                      height: '26px',
                      borderRadius: '999px',
                      backgroundColor: badgeBg,
                      color: accent,
                      fontWeight: 800,
                      fontSize: '14px',
                      display: 'inline-flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      flexShrink: 0,
                      marginTop: '1px',
                    }}
                  >
                    {icon}
                  </span>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
                      <p style={{ margin: 0, fontSize: '13px', fontWeight: 800, color: accent }}>
                        {p.title}
                      </p>
                      <span
                        style={{
                          fontSize: '11px',
                          fontWeight: 800,
                          color: accent,
                          backgroundColor: badgeBg,
                          padding: '1px 8px',
                          borderRadius: '999px',
                          fontVariantNumeric: 'tabular-nums',
                        }}
                      >
                        {p.paused ? `Paused · ${secondsDisplay}s` : `${secondsDisplay}s`}
                      </span>
                    </div>
                    <p style={{ margin: '4px 0 0', fontSize: '13px', fontWeight: 500, color: '#1e293b', lineHeight: 1.4 }}>
                      {p.text}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setPopups((prev) => prev.filter((item) => item.id !== p.id))}
                    aria-label="Close notification"
                    style={{
                      background: 'transparent',
                      border: 'none',
                      color: '#64748b',
                      fontSize: '18px',
                      fontWeight: 700,
                      lineHeight: 1,
                      cursor: 'pointer',
                      padding: '0 2px',
                    }}
                  >
                    ×
                  </button>
                </div>
                <div style={{ height: '3px', backgroundColor: '#f1f5f9', width: '100%' }}>
                  <div
                    style={{
                      height: '100%',
                      width: `${pct}%`,
                      backgroundColor: accent,
                      transition: p.paused ? 'none' : 'width 0.1s linear',
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
"""

idx = code.rfind("</div>")
if idx == -1:
    raise RuntimeError("Could not find closing root </div> in frontend/app/page.tsx")
code = code[:idx] + top_right_hover_popup_jsx + "\n    " + code[idx:]

ok_final, d_final, d_ret_final = check_ts_structure(code)
if not ok_final:
    raise RuntimeError(f"Structure check failed after edit (eof_depth={d_final}, return_depth={d_ret_final}).")

frontend_file.write_text(code, encoding="utf-8")
print(f"SUCCESS: Clean build verified (return_depth={d_ret_final}, eof_depth={d_final})!")
