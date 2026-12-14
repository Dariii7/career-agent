import re
from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
code = frontend_file.read_text(encoding="utf-8")

# 1. Remove any earlier popup/modal JSX blocks cleanly
old_toast_start = "      {/* FLOATING SAVE & ACTION POP-UP TOASTS (VISIBLE AT ANY SCROLL POSITION) */}"
if old_toast_start in code:
    before_toast = code.split(old_toast_start)[0]
    after_toast = code.split(old_toast_start, 1)[1]
    # Keep only the final closing tags after the old modal block
    end_modal_marker = "      )}\n"
    if end_modal_marker in after_toast:
        after_toast = after_toast.split(end_modal_marker, 1)[1]
    code = before_toast + after_toast

# 2. Replace popup state & showPopup logic with self-contained auto-dismiss engine (3.5s)
state_pattern = re.compile(
    r"const \[banner,\s*_?setBanner\].*?const setBanner = \(.*?\n  \};",
    re.DOTALL,
)

new_popup_logic = """const [banner, _setBanner] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);
  const [popups, setPopups] = useState<
    Array<{
      id: number;
      type: 'success' | 'error' | 'info';
      title: string;
      text: string;
      closing?: boolean;
    }>
  >([]);

  const showPopup = (
    type: 'success' | 'error' | 'info',
    text: string,
    customTitle?: string
  ) => {
    const id = Date.now() + Math.floor(Math.random() * 100000);
    const title =
      customTitle ||
      (type === 'success'
        ? 'Saved Successfully'
        : type === 'error'
        ? 'Action Error'
        : 'Action Completed');

    setPopups((prev) => [...prev.slice(-2), { id, type, title, text, closing: false }]);

    // Start smooth fade-out at 3.1s, remove completely at 3.5s
    setTimeout(() => {
      setPopups((prev) =>
        prev.map((p) => (p.id === id ? { ...p, closing: true } : p))
      );
    }, 3100);

    setTimeout(() => {
      setPopups((prev) => prev.filter((p) => p.id !== id));
    }, 3500);
  };

  const setBanner = (
    val: { type: 'success' | 'error' | 'info'; text: string } | null
  ) => {
    _setBanner(val);
    if (val && val.text) {
      showPopup(val.type, val.text);
    }
  };"""

if state_pattern.search(code):
    code = state_pattern.sub(new_popup_logic, code, count=1)
else:
    raise RuntimeError("Could not locate banner/popup state block in frontend/app/page.tsx")

# 3. Replace any sticky actionModal calls with instant auto-dismissing popups
sticky_modal_pattern = re.compile(
    r"      if \(action === 'auto'\) \{\s*setActionModal\(\{.*?\}\);\s*\}",
    re.DOTALL,
)
clean_decision_popup = """      if (action === 'auto') {
        showPopup(
          'success',
          `${notif.job_title} at ${notif.company_name} queued for Auto-Apply with Tailored PDF.`,
          'Queued for Auto-Apply'
        );
      } else if (action === 'manual') {
        showPopup(
          'info',
          `${notif.job_title} at ${notif.company_name} moved to Manual Quick-Apply.`,
          'Ready for Manual Apply'
        );
      }"""

if sticky_modal_pattern.search(code):
    code = sticky_modal_pattern.sub(clean_decision_popup, code, count=1)

# 4. Inject self-contained, high-contrast Top-Center Pop-Up Overlay before final root </div>
popup_overlay_jsx = """
      {/* HIGH-VISIBILITY AUTO-DISMISS SAVE & ACTION POP-UPS (3.5 SECONDS) */}
      <style>{`
        @keyframes careerPopupIn {
          0% { opacity: 0; transform: translateY(-16px) scale(0.96); }
          100% { opacity: 1; transform: translateY(0) scale(1); }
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
            top: '18px',
            left: '50%',
            transform: 'translateX(-50%)',
            zIndex: 99999,
            width: 'min(92vw, 440px)',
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
                : p.type === 'error'
                ? '#e11d48'
                : '#4f46e5';
            const badgeBg =
              p.type === 'success'
                ? '#d1fae5'
                : p.type === 'error'
                ? '#ffe4e6'
                : '#e0e7ff';
            const icon =
              p.type === 'success' ? '✓' : p.type === 'error' ? '!' : '⚡';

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
                  transform: p.closing ? 'translateY(-10px)' : 'translateY(0)',
                  transition: 'opacity 0.35s ease, transform 0.35s ease',
                  animation: 'careerPopupIn 0.25s ease-out',
                }}
              >
                <div style={{ padding: '14px 16px', display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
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
                    <p style={{ margin: 0, fontSize: '13px', fontWeight: 800, color: accent }}>
                      {p.title}
                    </p>
                    <p style={{ margin: '3px 0 0', fontSize: '13px', fontWeight: 500, color: '#1e293b', lineHeight: 1.4 }}>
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
                      padding: '0 4px',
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
                      animation: 'careerPopupShrink 3.5s linear forwards',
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
    raise RuntimeError("Could not find root closing </div>")
code = code[:idx] + popup_overlay_jsx + "\n    " + code[idx:]

frontend_file.write_text(code, encoding="utf-8")
print("SUCCESS: High-visibility 3.5-second auto-dismiss pop-ups installed!")
