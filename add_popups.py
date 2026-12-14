import re
import shutil
from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_file, frontend_file.with_suffix(".tsx.popup.bak"))

code = frontend_file.read_text(encoding="utf-8")

if "const showPopup =" not in code:
    old_banner_state = "const [banner, setBanner] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);"
    new_popup_engine = """const [banner, _setBanner] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);
  const [popups, setPopups] = useState<
    Array<{ id: number; type: 'success' | 'error' | 'info'; title: string; text: string }>
  >([]);
  const [actionModal, setActionModal] = useState<{
    title: string;
    subtitle?: string;
    message: string;
    badge?: string;
    tone: 'success' | 'info' | 'warning';
    primaryLabel?: string;
    onPrimary?: () => void;
  } | null>(null);

  const showPopup = (
    type: 'success' | 'error' | 'info',
    text: string,
    customTitle?: string
  ) => {
    const id = Date.now() + Math.floor(Math.random() * 10000);
    const title =
      customTitle ||
      (type === 'success'
        ? 'Saved Successfully'
        : type === 'error'
        ? 'Action Failed'
        : 'Action Update');
    setPopups((prev) => [...prev.slice(-3), { id, type, title, text }]);
    setTimeout(() => {
      setPopups((prev) => prev.filter((p) => p.id !== id));
    }, 5000);
  };

  const setBanner = (
    val: { type: 'success' | 'error' | 'info'; text: string } | null
  ) => {
    _setBanner(val);
    if (val && val.text) {
      showPopup(val.type, val.text);
    }
  };"""

    if old_banner_state not in code:
        raise RuntimeError("Could not find banner state anchor in frontend/app/page.tsx")
    code = code.replace(old_banner_state, new_popup_engine, 1)

    # Enhance Auto Apply / Manual Apply decisions with an interactive center pop-up modal
    decision_hook = """      if (action === 'auto') {
        setActionModal({
          title: 'Queued for Auto-Apply',
          subtitle: `${notif.job_title} • ${notif.company_name}`,
          badge: `${notif.match_score ?? 80}% Match`,
          message:
            'Your Tailored PDF resume and profile details are queued. Open Application Board to track submission or run the auto-apply worker.',
          tone: 'success',
          primaryLabel: 'Open Application Board',
          onPrimary: () => {
            setActionModal(null);
            setActiveTab('kanban');
          },
        });
      } else if (action === 'manual') {
        setActionModal({
          title: 'Ready for Manual Quick-Apply',
          subtitle: `${notif.job_title} • ${notif.company_name}`,
          badge: 'Quick-Apply Ready',
          message:
            'Moved to Manual Applying with your Tailored PDF and 1-tap copy fields ready in the Quick-Apply Helper.',
          tone: 'info',
          primaryLabel: 'Go to Application Board',
          onPrimary: () => {
            setActionModal(null);
            setActiveTab('kanban');
          },
        });
      }"""

    # Inject modal trigger inside handleNotificationDecision right after loadAllData
    pattern_decision = re.compile(
        r"(const handleNotificationDecision\s*=\s*async\s*\(notif:\s*NotificationItem,\s*action:[^)]+\)\s*=>\s*\{.*?await loadAllData\([^)]+\);)",
        re.DOTALL,
    )
    if pattern_decision.search(code):
        code = pattern_decision.sub(r"\1\n" + decision_hook, code, count=1)

    # Inject Floating Toast Pop-Up Stack + Action Modal right before the final closing </div>
    popup_jsx = """
      {/* FLOATING SAVE & ACTION POP-UP TOASTS (VISIBLE AT ANY SCROLL POSITION) */}
      <div
        aria-live="polite"
        className="fixed bottom-20 md:bottom-6 right-4 left-4 md:left-auto md:w-96 z-50 flex flex-col gap-2.5 pointer-events-none"
      >
        {popups.map((p) => (
          <div
            key={p.id}
            role="status"
            className={`pointer-events-auto rounded-2xl border p-4 shadow-xl backdrop-blur-sm transition-all ${
              p.type === 'success'
                ? 'bg-emerald-950/95 border-emerald-500 text-white'
                : p.type === 'error'
                ? 'bg-rose-950/95 border-rose-500 text-white'
                : 'bg-slate-900/95 border-indigo-400 text-white'
            }`}
          >
            <div className="flex items-start justify-between gap-3">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span
                    className={`inline-block w-2.5 h-2.5 rounded-full ${
                      p.type === 'success'
                        ? 'bg-emerald-400'
                        : p.type === 'error'
                        ? 'bg-rose-400'
                        : 'bg-indigo-400'
                    }`}
                  />
                  <p className="text-xs font-extrabold uppercase tracking-wider">
                    {p.title}
                  </p>
                </div>
                <p className="text-sm text-slate-100 leading-snug">{p.text}</p>
              </div>
              <button
                type="button"
                onClick={() => setPopups((prev) => prev.filter((item) => item.id !== p.id))}
                aria-label="Close pop-up"
                className="text-slate-300 hover:text-white text-base font-bold px-1.5"
              >
                ×
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* CENTER ACTION CONFIRMATION POP-UP MODAL */}
      {actionModal && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4 backdrop-blur-xs"
          onClick={() => setActionModal(null)}
        >
          <div
            className="w-full max-w-md rounded-2xl bg-white border border-slate-200 p-6 shadow-2xl space-y-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-3">
              <div className="space-y-1">
                {actionModal.badge && (
                  <span
                    className={`inline-block px-2.5 py-0.5 rounded-full text-xs font-bold ${
                      actionModal.tone === 'success'
                        ? 'bg-emerald-100 text-emerald-800'
                        : 'bg-indigo-100 text-indigo-800'
                    }`}
                  >
                    {actionModal.badge}
                  </span>
                )}
                <h3 className="text-lg font-bold text-slate-900">{actionModal.title}</h3>
                {actionModal.subtitle && (
                  <p className="text-xs font-semibold text-slate-500">{actionModal.subtitle}</p>
                )}
              </div>
              <button
                type="button"
                onClick={() => setActionModal(null)}
                className="rounded-lg px-2 py-1 text-slate-500 hover:bg-slate-100 font-bold"
              >
                ×
              </button>
            </div>

            <p className="text-sm text-slate-700 leading-relaxed">{actionModal.message}</p>

            <div className="pt-2 flex items-center justify-end gap-2">
              <button
                type="button"
                onClick={() => setActionModal(null)}
                className="px-4 py-2.5 rounded-xl border border-slate-300 text-slate-700 text-xs font-bold hover:bg-slate-100"
              >
                Close
              </button>
              {actionModal.onPrimary && (
                <button
                  type="button"
                  onClick={actionModal.onPrimary}
                  className="px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700"
                >
                  {actionModal.primaryLabel || 'Continue'}
                </button>
              )}
            </div>
          </div>
        </div>
      )}
"""

    idx = code.rfind("</div>")
    if idx == -1:
        raise RuntimeError("Could not find closing root </div> in frontend/app/page.tsx")
    code = code[:idx] + popup_jsx + "\n    " + code[idx:]

    frontend_file.write_text(code, encoding="utf-8")
    print("SUCCESS: Floating Save & Action Pop-Ups + Decision Modal installed!")
else:
    print("Pop-ups already installed.")
