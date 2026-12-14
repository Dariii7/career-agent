import shutil
from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_file, frontend_file.with_suffix(".tsx.hover.bak"))
code = frontend_file.read_text(encoding="utf-8")

# 1. Ensure useRef is imported from react
if "useRef" not in code:
    code = code.replace("useEffect", "useEffect, useRef", 1)

# 2. Replace existing banner/popup state block with 100ms hover-pausable timer engine
lines = code.splitlines()
start_idx = next((i for i, l in enumerate(lines) if "const [banner," in l), None)
if start_idx is None:
    raise RuntimeError("Could not find 'const [banner,' in frontend/app/page.tsx")

end_idx = start_idx
for j in range(start_idx + 1, min(start_idx + 90, len(lines))):
    if "const setBanner =" in lines[j]:
        for k in range(j + 1, min(j + 15, len(lines))):
            if lines[k].strip() == "};":
                end_idx = k
                break
        break

new_popup_engine = """  const [banner, _setBanner] = useState<{ type: 'success' | 'error' | 'info' | 'warning'; text: string } | null>(null);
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

lines = lines[:start_idx] + new_popup_engine.splitlines() + lines[end_idx + 1 :]
code = "\n".join(lines)

# 3. Ensure "No Changes" detection is present on handleSaveProfile
upsert_idx = code.find(".from('profiles').upsert(")
if upsert_idx == -1:
    upsert_idx = code.find('.from("profiles").upsert(')

if upsert_idx != -1 and "currentProfileSnapshot" not in code:
    obj_start = code.find("{", upsert_idx)
    depth = 0
    obj_end = obj_start
    for idx_c in range(obj_start, len(code)):
        ch = code[idx_c]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                obj_end = idx_c
                break

    upsert_obj_literal = code[obj_start : obj_end + 1]
    stmt_end = code.find(";", obj_end)
    if stmt_end != -1:
        code = (
            code[: stmt_end + 1]
            + "\n      lastSavedProfileRef.current = JSON.stringify("
            + upsert_obj_literal
            + ");"
            + code[stmt_end + 1 :]
        )

    fn_idx = code.rfind("const handleSaveProfile", 0, upsert_idx)
    if fn_idx != -1:
        body_open = code.find("{", code.find("=>", fn_idx))
        prevent_idx = code.find("e.preventDefault();", body_open, body_open + 120)
        insert_pos = (prevent_idx + len("e.preventDefault();")) if prevent_idx != -1 else (body_open + 1)

        guard_snippet = f"""
    const currentProfileSnapshot = JSON.stringify({upsert_obj_literal});
    if (lastSavedProfileRef.current && lastSavedProfileRef.current === currentProfileSnapshot) {{
      showPopup('warning', 'No changes were made since your last save.', 'No Changes');
      return;
    }}"""
        code = code[:insert_pos] + guard_snippet + code[insert_pos:]

        init_effect = f"""
  useEffect(() => {{
    if (!loading && user && !lastSavedProfileRef.current) {{
      lastSavedProfileRef.current = JSON.stringify({upsert_obj_literal});
    }}
  }}, [loading, user]);
"""
        code = code[:fn_idx] + init_effect + "\n" + code[fn_idx:]

# 4. Remove the inline top green/red/blue {banner && (...)} JSX element completely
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

# 5. Remove any previous floating popup JSX block and inject Top-Right Hover-Pause Pop-Up JSX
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

frontend_file.write_text(code, encoding="utf-8")
print("SUCCESS: Inline banner removed & Hover-Pause Top-Right Timer Pop-Ups installed!")
