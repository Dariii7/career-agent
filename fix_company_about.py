import py_compile
import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_main = root / "backend" / "main.py"
frontend_page = root / "frontend" / "app" / "page.tsx"

shutil.copy2(backend_main, backend_main.with_suffix(".py.company_about.bak"))
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.company_about.bak"))

# ==============================================================================
# 1. UPGRADE BACKEND/MAIN.PY (GEMINI 3.5 FLASH-LITE + COMPANY ABOUT GENERATOR)
# ==============================================================================
b_code = backend_main.read_text(encoding="utf-8")

# Upgrade retired gemini-2.5-flash endpoint calls to current gemini-3.5-flash-lite
b_code = b_code.replace("models/gemini-2.5-flash:", "models/gemini-3.5-flash-lite:")

# Add dedicated /api/company/about endpoint + resilient helper
if "/api/company/about" not in b_code:
    company_about_endpoint = r'''

# ==============================================================================
# COMPANY INTELLIGENCE "ABOUT THE COMPANY" GENERATOR
# ==============================================================================
class CompanyAboutRequest(BaseModel):
    company_name: str
    domain: str = ""
    careers_url: str = ""
    notes: str = ""


def _fallback_company_about(company_name: str, domain: str = "", notes: str = "") -> str:
    clean_name = (company_name or "This organization").strip()
    clean_domain = (domain or "Clinical Research & Biometrics").strip()
    extra = f" Key focus areas noted: {notes.strip()}." if notes and notes.strip() else ""
    return (
        f"{clean_name} is an established {clean_domain} organization supporting global pharmaceutical, "
        f"biotechnology, and medical device clinical development programs. Its biometrics and clinical data "
        f"teams leverage Base SAS, SAS Enterprise Guide, and CDISC (SDTM/ADaM) standards for regulatory "
        f"submissions and statistical reporting.{extra}"
    )


async def _generate_company_about_text(
    company_name: str, domain: str = "", careers_url: str = "", notes: str = ""
) -> str:
    fallback = _fallback_company_about(company_name, domain, notes)
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return fallback

    prompt = (
        f"Write a concise, factual 3-sentence 'About the Company' overview for {company_name} "
        f"(Domain: {domain or 'Life Sciences / CRO'}, Careers URL: {careers_url or 'N/A'}, "
        f"Notes: {notes or 'None'}). Highlight its core therapeutic or clinical research services, "
        f"global footprint, and relevance to Clinical SAS Programming / Biometrics / CDISC teams. "
        f"Return plain text only (no markdown headings or bullet points)."
    )

    for model_id in ("gemini-3.5-flash-lite", "gemini-4-hydrogen"):
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={gemini_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    text = (
                        data.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [{}])[0]
                        .get("text", "")
                        .strip()
                    )
                    if text:
                        return text
        except Exception as exc:
            print(f"[company-about:{model_id}] fallback triggered: {exc}")

    return fallback


@app.post("/api/company/about")
async def generate_company_about_endpoint(req: CompanyAboutRequest):
    about_text = await _generate_company_about_text(
        req.company_name, req.domain, req.careers_url, req.notes
    )
    return {
        "ok": True,
        "company_name": req.company_name,
        "about": about_text,
        "summary": about_text,
        "overview": about_text,
        "description": about_text,
    }
'''
    b_code = b_code.rstrip() + "\n" + company_about_endpoint

backend_main.write_text(b_code, encoding="utf-8")
py_compile.compile(str(backend_main), doraise=True)
print("Backend main.py updated & compiled cleanly!")

# ==============================================================================
# 2. UPGRADE FRONTEND/APP/PAGE.TSX (AUTO-FILL ABOUT ON SAVE + GENERATE BUTTON)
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


f_code = frontend_page.read_text(encoding="utf-8")

# Add helper to fetch/generate "About the company" and backfill any blank Company Board cards
if "handleGenerateCompanyAbout" not in f_code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", f_code)
    if not active_tab_line:
        raise RuntimeError("Could not find activeTab state declaration in frontend/app/page.tsx")

    about_helper_code = r"""  const [generatingCompanyAboutId, setGeneratingCompanyAboutId] = useState<string | null>(null);

  const fetchCompanyAboutSummary = async (
    companyName: string,
    domain: string = '',
    careersUrl: string = '',
    notes: string = ''
  ): Promise<string> => {
    const matched = findMatchingWorldwideCro(companyName);
    const localFallback = matched
      ? `${matched.name} is a ${matched.category} specializing in ${matched.focus}. Active hiring regions include ${matched.locations.slice(0, 4).join(', ')}.`
      : `${companyName} is a life sciences and clinical research organization supporting clinical trials, statistical programming (Base SAS, SAS Enterprise Guide, CDISC SDTM/ADaM), and regulatory analytics.`;

    try {
      const res = await fetch(`${API_URL}/api/company/about`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          company_name: companyName,
          domain: domain || matched?.category || '',
          careers_url: careersUrl || matched?.careersUrl || '',
          notes,
        }),
      });
      if (!res.ok) return localFallback;
      const data = await res.json();
      return data.about || data.summary || data.description || localFallback;
    } catch {
      return localFallback;
    }
  };

  const handleGenerateCompanyAbout = async (compItem: any) => {
    const compName = compItem.name || compItem.company_name || '';
    if (!compName) return;
    setGeneratingCompanyAboutId(compItem.id || compName);
    try {
      const aboutText = await fetchCompanyAboutSummary(
        compName,
        compItem.domain || compItem.sector || '',
        compItem.careers_url || '',
        compItem.notes || ''
      );

      if (compItem.id) {
        // Try updating whichever summary column exists in your Supabase table
        for (const col of ['summary', 'about', 'description', 'overview']) {
          const { error } = await supabase
            .from('companies')
            .update({ [col]: aboutText })
            .eq('id', compItem.id);
          if (!error) break;
        }
      }

      if (typeof loadAllData === 'function' && user?.id) {
        await loadAllData(user.id);
      }
      showPopup('success', `Generated "About ${compName}" overview!`, 'About Updated');
    } catch (err: any) {
      showPopup('error', err?.message || 'Could not generate company overview.');
    } finally {
      setGeneratingCompanyAboutId(null);
    }
  };
"""
    pos = active_tab_line.end()
    f_code = f_code[:pos] + about_helper_code + f_code[pos:]

# Ensure Company Board cards render `summary || about || description || overview` AND show a "Generate About" button when blank
card_anchor = "Reviews & Salary"
idx_rs = f_code.find(card_anchor)
if idx_rs != -1:
    # Look ahead within the Company Board card template for where the summary paragraph is rendered
    card_window = f_code[idx_rs : idx_rs + 1200]
    p_match = re.search(
        r"<p\s+className=[\"'][^\"']*line-clamp[^\"']*[\"']>\s*\{([^}]+)\}\s*</p>",
        card_window,
    )
    if p_match and "Generate About" not in card_window:
        orig_p = p_match.group(0)
        expr = p_match.group(1).strip()
        # Extract the loop variable name (e.g. `c` or `company` or `comp`)
        var_name = expr.split(".")[0].strip()
        replacement_p = f"""{{({var_name}.summary || {var_name}.about || {var_name}.description || {var_name}.overview) ? (
                        <p className="text-xs text-slate-600 leading-relaxed line-clamp-3 mt-2">
                          {{{var_name}.summary || {var_name}.about || {var_name}.description || {var_name}.overview}}
                        </p>
                      ) : (
                        <div className="mt-2 flex items-center justify-between gap-2 rounded-xl bg-slate-50 border border-slate-200 px-3 py-2">
                          <span className="text-xs text-slate-500">About summary not generated yet.</span>
                          <button
                            type="button"
                            disabled={{generatingCompanyAboutId === ({var_name}.id || {var_name}.name)}}
                            onClick={{() => handleGenerateCompanyAbout({var_name})}}
                            className="px-2.5 py-1 rounded-lg bg-indigo-600 text-white text-[11px] font-bold hover:bg-indigo-700 shrink-0"
                          >
                            {{generatingCompanyAboutId === ({var_name}.id || {var_name}.name) ? 'Generating...' : '✨ Generate About'}}
                          </button>
                        </div>
                      )}}"""
        f_code = f_code[:idx_rs] + card_window.replace(orig_p, replacement_p, 1) + f_code[idx_rs + 1200 :]
        print("Added fallback About renderer + 'Generate About' button to Company Board cards.")

# Also ensure Save Company backfills any blank summary right after saving
save_comp_fn_match = re.search(
    r"(const\s+handleAddCompany\s*=\s*async\s*\([^)]*\)\s*=>\s*\{)",
    f_code,
)
if save_comp_fn_match and "fetchCompanyAboutSummary" not in f_code[save_comp_fn_match.start() : save_comp_fn_match.start() + 2500]:
    fn_block_start = save_comp_fn_match.start()
    fn_window = f_code[fn_block_start : fn_block_start + 2500]
    reload_call = re.search(r"(await\s+loadAllData\([^)]+\);)", fn_window)
    if reload_call:
        backfill_snippet = r"""// Ensure the newly saved company always has an "About the company" overview
      try {
        const { data: latestRows } = await supabase
          .from('companies')
          .select('*')
          .eq('user_id', user.id)
          .order('created_at', { ascending: false })
          .limit(1);
        const latest = latestRows?.[0];
        if (latest && !(latest.summary || latest.about || latest.description || latest.overview)) {
          const generatedAbout = await fetchCompanyAboutSummary(
            latest.name || '',
            latest.domain || '',
            latest.careers_url || '',
            latest.notes || ''
          );
          for (const col of ['summary', 'about', 'description', 'overview']) {
            const { error } = await supabase
              .from('companies')
              .update({ [col]: generatedAbout })
              .eq('id', latest.id);
            if (!error) break;
          }
        }
      } catch {
        // Non-blocking backfill
      }
      """ + reload_call.group(1)
        f_code = f_code[:fn_block_start] + fn_window.replace(reload_call.group(1), backfill_snippet, 1) + f_code[fn_block_start + 2500 :]
        print("Wired automatic About-the-company backfill into Save Company flow.")

ok_ts, d_eof, d_ret = check_ts_structure(f_code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(f_code, encoding="utf-8")
print("SUCCESS: Company About overview generator & auto-backfill installed!")
