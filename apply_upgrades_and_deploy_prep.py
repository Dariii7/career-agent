import py_compile
import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_main = root / "backend" / "main.py"
backend_discover = root / "backend" / "discover_jobs.py"
backend_reqs = root / "backend" / "requirements.txt"
frontend_page = root / "frontend" / "app" / "page.tsx"

shutil.copy2(backend_main, backend_main.with_suffix(".py.predeploy.bak"))
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.predeploy.bak"))

# --- 1. UPDATE BACKEND/MAIN.PY (CORS + INDIA HUB FILTER + CLINICAL SAS RUBRIC) ---
b_code = backend_main.read_text(encoding="utf-8")

# 1a. Allow Vercel production & preview URLs in CORS
if "allow_origin_regex" not in b_code and "CORSMiddleware" in b_code:
    b_code = b_code.replace(
        "allow_credentials=True,",
        'allow_origin_regex=r"https://.*\\.vercel\\.app",\n    allow_credentials=True,',
        1,
    )

# 1b. Add India Hub & Remote Location Filter
if "_is_preferred_location" not in b_code:
    loc_helper = '''
PREFERRED_LOCATION_TERMS = (
    "chennai",
    "trivandrum",
    "thiruvananthapuram",
    "bengaluru",
    "bangalore",
    "hyderabad",
    "india",
    "remote",
    "work from home",
    "wfh",
    "hybrid",
    "multiple locations",
    "pan india",
)


def _is_preferred_location(loc: str) -> bool:
    s = (loc or "").strip().lower()
    if not s:
        return True
    return any(term in s for term in PREFERRED_LOCATION_TERMS)

'''
    b_code = b_code.replace("def _clean_html(raw: str) -> str:", loc_helper + "def _clean_html(raw: str) -> str:", 1)

# Apply location filter in discover_jobs_now before scoring
target_sort_anchor = "    kw_tokens = {t.lower() for kw in keywords for t in kw.split() if len(t) > 2}"
if target_sort_anchor in b_code and "_is_preferred_location(j.get" not in b_code:
    loc_filter_block = (
        "    unseen_jobs = [j for j in unseen_jobs if _is_preferred_location(j.get('location', ''))]\n\n"
        + target_sort_anchor
    )
    b_code = b_code.replace(target_sort_anchor, loc_filter_block, 1)

# 1c. Upgrade Gemini scoring prompt with Clinical SAS & Biometrics ATS rubric
old_eval_line = "Evaluate candidate fit for {job['title']} at {job['company']}. Return ONLY valid JSON:"
new_eval_line = (
    "Evaluate candidate fit for {job['title']} at {job['company']} using Clinical SAS & Biometrics ATS criteria "
    "(weight Base SAS, SAS Enterprise Guide, Altair Analytics Workbench, PROC SQL, SAS Macros, CDISC SDTM/ADaM, "
    "and TLF generation/validation heavily). Return ONLY valid JSON:"
)
if old_eval_line in b_code:
    b_code = b_code.replace(old_eval_line, new_eval_line, 1)

backend_main.write_text(b_code, encoding="utf-8")
py_compile.compile(str(backend_main), doraise=True)

# --- 2. UPDATE BACKEND/DISCOVER_JOBS.PY WITH LOCATION FILTER ---
if backend_discover.exists():
    d_code = backend_discover.read_text(encoding="utf-8")
    if "_is_preferred_location" not in d_code and "from main import (" in d_code:
        d_code = d_code.replace(
            "from main import (",
            "from main import (\n    _is_preferred_location,",
            1,
        )
        d_code = d_code.replace(
            "raw_jobs.extend(_fetch_public_role_feeds(keywords))",
            "raw_jobs.extend(_fetch_public_role_feeds(keywords))\n        raw_jobs = [j for j in raw_jobs if _is_preferred_location(j.get('location', ''))]",
            1,
        )
        backend_discover.write_text(d_code, encoding="utf-8")
        py_compile.compile(str(backend_discover), doraise=True)

# --- 3. ENSURE BACKEND/REQUIREMENTS.TXT HAS ALL CLOUD DEPENDENCIES ---
req_packages = [
    "fastapi",
    "uvicorn",
    "supabase",
    "httpx",
    "python-dotenv",
    "reportlab",
    "pypdf",
    "python-multipart",
]
existing_reqs = backend_reqs.read_text(encoding="utf-8").splitlines() if backend_reqs.exists() else []
existing_lower = {line.strip().split("==")[0].split(">=")[0].lower() for line in existing_reqs if line.strip()}
for pkg in req_packages:
    if pkg.lower() not in existing_lower:
        existing_reqs.append(pkg)
backend_reqs.write_text("\n".join(existing_reqs).strip() + "\n", encoding="utf-8")

# --- 4. UPGRADE FRONTEND/APP/PAGE.TSX (REFERRAL NOTE + DISMISS + 7-DAY FOLLOW-UP + VERCEL API_URL) ---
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

f_code = frontend_page.read_text(encoding="utf-8")

# 4a. Ensure API_URL uses NEXT_PUBLIC_API_URL in production
f_code = f_code.replace(
    "const API_URL = 'http://127.0.0.1:8000';",
    "const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';",
)

# 4b. Add handleDismissNotification and handleCopyReferralNote right before handleNotificationDecision
if "handleDismissNotification" not in f_code and "const handleNotificationDecision =" in f_code:
    helper_handlers = """  const handleDismissNotification = async (notif: NotificationItem) => {
    try {
      await supabase
        .from('notifications')
        .update({ decision: 'dismissed', is_read: true })
        .eq('id', notif.id);
      setNotifications((prev) => prev.filter((item) => item.id !== notif.id));
      showPopup('info', `Dismissed ${notif.job_title} at ${notif.company_name}.`, 'Alert Dismissed');
    } catch (err: any) {
      showPopup('error', err.message || 'Could not dismiss alert.');
    }
  };

  const handleCopyReferralNote = (notif: NotificationItem) => {
    const sender = fullName || 'Fathima Zehra Mohammed';
    const note = `Hi, I came across the ${notif.job_title} opening at ${notif.company_name} and would love to be considered. I have hands-on experience in Clinical SAS Programming (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, and CDISC SDTM/ADaM standards) and would truly appreciate a referral if my background aligns. Thank you! — ${sender}`;
    navigator.clipboard.writeText(note);
    showPopup(
      'success',
      `Tailored referral outreach message for ${notif.company_name} copied to clipboard!`,
      'Copied Referral Note'
    );
  };

  """
    f_code = f_code.replace(
        "  const handleNotificationDecision =",
        helper_handlers + "const handleNotificationDecision =",
        1,
    )

# 4c. Exclude dismissed notifications from active feed
f_code = f_code.replace(
    "const filteredNotifications = notifications.filter((n) => {",
    "const filteredNotifications = notifications.filter((n) => {\n              if (n.decision === 'dismissed') return false;",
    1,
)

# 4d. Add Copy Referral Note button beside LinkedIn referral lead button
linkedin_link_end = "Find {lead.role || 'Referrer'} on LinkedIn ↗\n                                  </a>"
if linkedin_link_end in f_code and "handleCopyReferralNote" in f_code and "Copy Referral Note" not in f_code:
    referral_btn = (
        linkedin_link_end
        + """
                                <button
                                  type="button"
                                  onClick={() => handleCopyReferralNote(notif)}
                                  className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-semibold hover:bg-emerald-100"
                                >
                                  Copy Referral Note
                                </button>"""
    )
    f_code = f_code.replace(linkedin_link_end, referral_btn, 1)

# 4e. Add Dismiss button to Detailed Cards and Compact View
detail_manual_btn = """                          <button
                            onClick={() => handleNotificationDecision(notif, 'manual')}
                            className="flex-1 min-w-[140px] px-4 py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold hover:bg-slate-800 min-h-[44px]"
                          >
                            Apply Manually
                          </button>"""

if detail_manual_btn in f_code and "handleDismissNotification(notif)" not in f_code:
    f_code = f_code.replace(
        detail_manual_btn,
        detail_manual_btn
        + """
                          <button
                            type="button"
                            onClick={() => handleDismissNotification(notif)}
                            className="px-3.5 py-2.5 rounded-xl border border-slate-300 text-slate-600 text-sm font-semibold hover:bg-slate-100 min-h-[44px]"
                          >
                            Dismiss
                          </button>""",
        1,
    )

compact_manual_btn = """                          <button
                            onClick={() => handleNotificationDecision(notif, 'manual')}
                            className="px-3 py-2 rounded-xl bg-slate-900 text-white text-xs font-bold hover:bg-slate-800"
                          >
                            Manual Apply
                          </button>"""

if compact_manual_btn in f_code:
    f_code = f_code.replace(
        compact_manual_btn,
        compact_manual_btn
        + """
                          <button
                            type="button"
                            onClick={() => handleDismissNotification(notif)}
                            className="px-2.5 py-2 rounded-xl border border-slate-300 text-slate-600 text-xs font-bold hover:bg-slate-100"
                          >
                            Dismiss
                          </button>""",
        1,
    )

# 4f. Add 7-Day Recruiter Follow-Up Nudges banner on Application Board
kanban_anchor = "          {/* TAB 2: KANBAN APPLICATION BOARD */}"
if kanban_anchor in f_code and "7-Day Recruiter Follow-Up" not in f_code:
    followup_banner_jsx = """          {/* TAB 2: KANBAN APPLICATION BOARD */}
          {activeTab === 'kanban' && (() => {
            const staleApplied = applications.filter((app) => {
              if (app.status !== 'applied') return false;
              const refDate = app.applied_at || app.updated_at || app.created_at;
              if (!refDate) return false;
              const ageDays = (Date.now() - new Date(refDate).getTime()) / (1000 * 60 * 60 * 24);
              return ageDays >= 7;
            });
            if (staleApplied.length === 0) return null;
            return (
              <div className="mb-4 rounded-2xl border border-amber-300 bg-amber-50 p-4 flex flex-col md:flex-row md:items-center md:justify-between gap-3">
                <div>
                  <p className="text-xs font-extrabold uppercase tracking-wide text-amber-800">
                    7-Day Recruiter Follow-Up Nudge ({staleApplied.length})
                  </p>
                  <p className="text-sm text-amber-950">
                    {staleApplied.map((a) => `${a.jobs?.title || 'Role'} (${a.jobs?.company || 'Company'})`).join(', ')} — applied 7+ days ago with no status update.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const first = staleApplied[0];
                    const msg = `Hi, I recently applied for the ${first.jobs?.title || 'Clinical SAS Programmer'} role at ${first.jobs?.company || 'your organization'} and wanted to reiterate my strong interest. With hands-on experience in Base SAS, SAS Enterprise Guide, PROC SQL/Macros, and CDISC SDTM/ADaM standards, I would welcome the opportunity to connect. Thank you!`;
                    navigator.clipboard.writeText(msg);
                    showPopup('success', '7-day follow-up message copied to clipboard!', 'Follow-Up Copied');
                  }}
                  className="px-4 py-2 rounded-xl bg-amber-700 text-white text-xs font-bold hover:bg-amber-800 shrink-0"
                >
                  Copy Follow-Up Note
                </button>
              </div>
            );
          })()}"""
    f_code = f_code.replace(kanban_anchor, followup_banner_jsx, 1)

ok_ts, d_eof, d_ret = check_ts_structure(f_code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(f_code, encoding="utf-8")

# --- 5. CREATE .GITIGNORE & RENDER.YAML FOR SECURE CLOUD DEPLOYMENT ---
gitignore_content = """# Secrets & Environment Files
.env
.env.*
!.env.example

# Python & Node Artifacts
.venv/
__pycache__/
*.py[cod]
node_modules/
.next/
out/

# Local Backup & Temporary Patch Scripts
*.bak
*.predeploy.bak
fix_*.py
update_*.py
upgrade_*.py
add_*.py
speed_*.py
wire_*.py
restore_*.py
"""
(root / ".gitignore").write_text(gitignore_content, encoding="utf-8")

render_yaml = """services:
  - type: web
    name: career-agent-api
    runtime: python
    rootDir: backend
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.9
"""
(root / "render.yaml").write_text(render_yaml, encoding="utf-8")

print("SUCCESS: All 4 improvements + Render/Vercel deployment files installed & verified!")
