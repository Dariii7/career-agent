from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
code = frontend_file.read_text(encoding="utf-8")

# 1. Ensure useRef is imported from react
if "useRef" not in code:
    code = code.replace("useEffect", "useEffect, useRef", 1)

# 2. Replace existing banner/popup state block via line scanning
lines = code.splitlines()
start_idx = next((i for i, l in enumerate(lines) if "const [banner," in l), None)
if start_idx is None:
    raise RuntimeError("Could not find 'const [banner,' in frontend/app/page.tsx")

end_idx = start_idx
# Check if an earlier patch already expanded banner into popups + setBanner
for j in range(start_idx + 1, min(start_idx + 75, len(lines))):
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
      secondsLeft: number;
      closing?: boolean;
    }>
  >([]);

  useEffect(() => {
    if (popups.length === 0) return;
    const interval = setInterval(() => {
      setPopups((prev) =>
        prev
          .map((p) => {
            if (p.secondsLeft <= 1) {
              return { ...p, secondsLeft: 0, closing: true };
            }
            return { ...p, secondsLeft: p.secondsLeft - 1 };
          })
          .filter((p) => !(p.closing && p.secondsLeft < 0))
      );
    }, 1000);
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

    setPopups((prev) => [...prev.slice(-2), { id, type, title, text, secondsLeft: 4, closing: false }]);

    setTimeout(() => {
      setPopups((prev) =>
        prev.map((p) => (p.id === id ? { ...p, closing: true } : p))
      );
    }, 3700);

    setTimeout(() => {
      setPopups((prev) => prev.filter((p) => p.id !== id));
    }, 4100);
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

# 3. Extract the exact object passed to profiles.upsert(...) and add "No Changes" check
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

    # Find the end of the upsert(...); statement to update lastSavedProfileRef after saving
    stmt_end = code.find(";", obj_end)
    if stmt_end != -1:
        code = (
            code[: stmt_end + 1]
            + "\n      lastSavedProfileRef.current = JSON.stringify("
            + upsert_obj_literal
            + ");"
            + code[stmt_end + 1 :]
        )

    # Find the start of handleSaveProfile and inject the No Changes check + initial snapshot effect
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

# 4. Remove any previous popup JSX block and inject the Top-Right Timer Pop-Up JSX
for old_marker in (
    "      {/* HIGH-VISIBILITY AUTO-DISMISS SAVE & ACTION POP-UPS (3.5 SECONDS) */}",
    "      {/* FLOATING SAVE & ACTION POP-UP TOASTS (VISIBLE AT ANY SCROLL POSITION) */}",
    "      {/* TOP-RIGHT TIMER SAVE & ACTION POP-UPS */}",
):
    if old_marker in code:
        before_m = code.split(old_marker)[0]
        after_m = code.split(old_marker, 1)[1]
        if "      )}\n" in after_m:
            after_m = after_m.split("      )}\n", 1)[1]
        code = before_m + after_m

top_right_popup_jsx = """      {/* TOP-RIGHT TIMER SAVE & ACTION POP-UPS */}
      <style>{`
        @keyframes careerRightPopupIn {
          0% { opacity: 0; transform: translateX(24px) scale(0.97); }
          100% { opacity: 1; transform: translateX(0) scale(1); }
        }
        @keyframes careerPopupShrink {
          0% { width: 100%; }
          100% { width: 0%; }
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

            return (
              <div
                key={p.id}
                role="status"
                style={{
                  pointerEvents: 'auto',
                  backgroundColor: '#ffffff',
                  color: '#0f172a',
                  border: `1.5px solid ${accent}`,
                  borderLeft: `6px solid ${accent}`,
                  borderRadius: '14px',
                  boxShadow: '0 20px 35px -10px rgba(15, 23, 42, 0.28)',
                  overflow: 'hidden',
                  opacity: p.closing ? 0 : 1,
                  transform: p.closing ? 'translateX(18px)' : 'translateX(0)',
                  transition: 'opacity 0.3s ease, transform 0.3s ease',
                  animation: 'careerRightPopupIn 0.22s ease-out',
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
                          padding: '1px 7px',
                          borderRadius: '999px',
                          fontVariantNumeric: 'tabular-nums',
                        }}
                      >
                        {Math.max(0, p.secondsLeft)}s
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
                      backgroundColor: accent,
                      animation: 'careerPopupShrink 4s linear forwards',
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
code = code[:idx] + top_right_popup_jsx + "\n    " + code[idx:]

frontend_file.write_text(code, encoding="utf-8")
print("SUCCESS: Top-Right Timer Pop-Ups & No-Changes Detection installed!")
