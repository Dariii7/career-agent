import re
import shutil
from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.filter_feedback.bak"))
code = frontend_page.read_text(encoding="utf-8")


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


# 1. Restore "Filter alerts by SAS skill, title, or company..." back to a dedicated plain-text Skill/Keyword search box
skill_dropdown_re = re.compile(
    r'<CompanySearchDropdown\s+value=\{([^}]+)\}\s+onChange=\{\(val\)\s*=>\s*([^}]+)\}\s+placeholder="Filter alerts by SAS skill[^"]*"\s*/>',
    re.DOTALL,
)
skill_m = skill_dropdown_re.search(code)
skill_state_var = "alertSearchFilter"
skill_setter_call = "setAlertSearchFilter(e.target.value)"

if skill_m:
    skill_state_var = skill_m.group(1).strip()
    raw_setter = skill_m.group(2).strip()
    skill_setter_call = raw_setter.replace("val", "e.target.value")
    clear_setter_call = raw_setter.replace("val", "''")

    plain_skill_input_jsx = f"""<div className="relative flex-1 min-w-[220px]">
                  <span className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-xs pointer-events-none">🔍</span>
                  <input
                    type="text"
                    value={{{skill_state_var}}}
                    onChange={{(e) => {skill_setter_call}}}
                    placeholder="Filter alerts by SAS skill (SDTM, ADaM, Macros, EG)..."
                    className="w-full pl-9 pr-8 py-2.5 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
                  />
                  {{{skill_state_var} && (
                    <button
                      type="button"
                      onClick={{() => {clear_setter_call}}}
                      title="Clear skill search"
                      className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-rose-600 font-bold text-sm"
                    >
                      ×
                    </button>
                  )}}
                </div>"""
    code = code[: skill_m.start()] + plain_skill_input_jsx + code[skill_m.end() :]
    print(f"Restored SAS Skill search bar bound to '{skill_state_var}' (no company dropdown).")

# 2. Add alertCountsByCompany prop support to CompanySearchDropdown so dropdown rows show live alert counts
old_props_interface = "  extraOptions?: string[];\n}"
new_props_interface = "  extraOptions?: string[];\n  alertCountsByCompany?: Record<string, number>;\n}"
if "alertCountsByCompany" not in code and old_props_interface in code:
    code = code.replace(old_props_interface, new_props_interface, 1)
    code = code.replace(
        "  extraOptions = [],\n}: CompanySearchDropdownProps)",
        "  extraOptions = [],\n  alertCountsByCompany,\n}: CompanySearchDropdownProps)",
        1,
    )

    old_badge_block = """                    <span
                      className={`text-[11px] font-bold shrink-0 px-2 py-0.5 rounded-full ${
                        isAlreadySelected
                          ? 'bg-emerald-100 text-emerald-700'
                          : 'bg-slate-100 text-slate-600'
                      }`}
                    >
                      {isAlreadySelected ? '✓ Selected' : '+ Select'}
                    </span>"""

    new_badge_block = """                    <div className="flex items-center gap-1.5 shrink-0">
                      {alertCountsByCompany && (() => {
                        const baseKey = cro.name.toLowerCase().split('(')[0].replace(/\\bplc\\b|\\bdrug development\\b|\\blife sciences\\b/g, '').trim();
                        const cnt = Object.entries(alertCountsByCompany).reduce((acc, [k, v]) => {
                          const kl = k.toLowerCase();
                          return (kl === cro.name.toLowerCase() || (baseKey.length >= 3 && kl.includes(baseKey))) ? acc + v : acc;
                        }, 0);
                        return (
                          <span
                            className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                              cnt > 0
                                ? 'bg-indigo-100 text-indigo-700'
                                : 'bg-slate-100 text-slate-400'
                            }`}
                          >
                            {cnt} {cnt === 1 ? 'alert' : 'alerts'}
                          </span>
                        );
                      })()}
                      <span
                        className={`text-[11px] font-bold px-2 py-0.5 rounded-full ${
                          isAlreadySelected
                            ? 'bg-emerald-100 text-emerald-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {isAlreadySelected ? '✓ Active' : 'Select'}
                      </span>
                    </div>"""
    if old_badge_block in code:
        code = code.replace(old_badge_block, new_badge_block, 1)

# 3. Make company filtering smart (matches ICON <-> ICON plc, Labcorp <-> Labcorp Drug Development, PPD, etc.)
old_strict_company_check = "if (alertCompanyFilter !== 'ALL' && (n.company_name || '').toLowerCase() !== alertCompanyFilter.toLowerCase()) return false;"
smart_company_check = """if (alertCompanyFilter !== 'ALL') {
                const nc = (n.company_name || '').trim().toLowerCase();
                const fc = alertCompanyFilter.trim().toLowerCase();
                const fcBase = fc.split('(')[0].replace(/\\bplc\\b|\\bdrug development\\b|\\blife sciences\\b/g, '').trim();
                const matchesComp = nc === fc || (fcBase.length >= 3 && (nc.includes(fcBase) || fc.includes(nc)));
                if (!matchesComp) return false;
              }"""
if old_strict_company_check in code:
    code = code.replace(old_strict_company_check, smart_company_check, 1)

# 4. Upgrade Job Alerts Company Dropdown to show alert counts + pop-up confirmation + Active Filter Status Bar
old_job_alert_dropdown = re.compile(
    r'<CompanySearchDropdown\s+value=\{alertCompanyFilter\}.*?extraOptions=\{notifications\.map\(\(n\) => n\.company_name\)\.filter\(Boolean\)\}\s*/>',
    re.DOTALL,
)
new_job_alert_dropdown = r"""<CompanySearchDropdown
                    value={alertCompanyFilter}
                    onChange={(val) => {
                      const nextVal = val || 'ALL';
                      setAlertCompanyFilter(nextVal);
                      if (nextVal !== 'ALL') {
                        const base = nextVal.toLowerCase().split('(')[0].replace(/\bplc\b|\bdrug development\b|\blife sciences\b/g, '').trim();
                        const matchCnt = notifications.filter((n) => {
                          if (n.decision === 'dismissed' || n.decision === 'skipped') return false;
                          const nc = (n.company_name || '').toLowerCase();
                          return nc === nextVal.toLowerCase() || (base.length >= 3 && (nc.includes(base) || nextVal.toLowerCase().includes(nc)));
                        }).length;
                        showPopup('info', `Showing ${matchCnt} alert${matchCnt === 1 ? '' : 's'} for ${nextVal}.`, 'Company Filter Applied');
                      }
                    }}
                    allowAllOption={true}
                    allLabel={`All Companies (${notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length})`}
                    placeholder="Type or pick any worldwide CRO..."
                    extraOptions={notifications.map((n) => n.company_name).filter(Boolean)}
                    alertCountsByCompany={notifications
                      .filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped')
                      .reduce((acc: Record<string, number>, n) => {
                        const key = (n.company_name || '').trim();
                        if (key) acc[key] = (acc[key] || 0) + 1;
                        return acc;
                      }, {})}
                  />"""
if old_job_alert_dropdown.search(code):
    code = old_job_alert_dropdown.sub(new_job_alert_dropdown, code, count=1)

# 5. Add High-Visibility "Active Filter Status Banner" & "0 Matches" Empty State right after the dropdown bar
reset_btn_block = """                    Reset Filters
                  </button>
                </div>
              </div>
            </div>"""

active_filter_banner_jsx = f"""                    Reset Filters
                  </button>
                </div>
              </div>

              {{/* LIVE FILTER STATUS BAR — CLEARLY SHOWS APPLIED FILTERS & MATCH COUNT */}}
              {{(() => {{
                const totalNonDismissed = notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length;
                const skillVal = typeof {skill_state_var} === 'string' ? {skill_state_var}.trim() : '';
                const hasAnyFilter = alertCompanyFilter !== 'ALL' || alertLocationFilter !== 'ALL' || skillVal.length > 0;
                return (
                  <div className={{`mt-3 pt-2.5 border-t flex flex-wrap items-center justify-between gap-2 text-xs ${{hasAnyFilter ? 'border-indigo-200 bg-indigo-50/70 -mx-4 -mb-4 px-4 py-2.5 rounded-b-2xl' : 'border-slate-100'}}`}}>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className={{`font-bold px-2.5 py-0.5 rounded-full ${{hasAnyFilter ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-700'}}`}}>
                        Showing {{filteredNotifications.length}} of {{totalNonDismissed}} alerts
                      </span>

                      {{alertCompanyFilter !== 'ALL' && (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white border border-indigo-300 text-indigo-800 font-semibold">
                          Company: <strong>{{alertCompanyFilter}}</strong>
                          <button type="button" onClick={{() => setAlertCompanyFilter('ALL')}} className="text-indigo-500 hover:text-rose-600 font-bold">×</button>
                        </span>
                      )}}

                      {{alertLocationFilter !== 'ALL' && (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white border border-emerald-300 text-emerald-800 font-semibold">
                          Location: <strong>{{alertLocationFilter}}</strong>
                          <button type="button" onClick={{() => setAlertLocationFilter('ALL')}} className="text-emerald-600 hover:text-rose-600 font-bold">×</button>
                        </span>
                      )}}

                      {{skillVal && (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white border border-amber-300 text-amber-900 font-semibold">
                          Skill: <strong>{{skillVal}}</strong>
                          <button type="button" onClick={{() => {clear_setter_call if skill_m else 'setAlertSearchFilter(\'\')'}}} className="text-amber-600 hover:text-rose-600 font-bold">×</button>
                        </span>
                      )}}

                      {{!hasAnyFilter && (
                        <span className="text-slate-500">No active filter — showing all alerts</span>
                      )}}
                    </div>

                    {{hasAnyFilter && filteredNotifications.length === 0 && (
                      <span className="text-rose-700 font-bold">
                        0 matching alerts for this filter — click Reset Filters to view all {{totalNonDismissed}}
                      </span>
                    )}}
                  </div>
                );
              }})()}}
            </div>"""

if reset_btn_block in code and "LIVE FILTER STATUS BAR" not in code:
    code = code.replace(reset_btn_block, active_filter_banner_jsx, 1)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(code, encoding="utf-8")
print("SUCCESS: Separated SAS Skill search input and added Live Filter Status Bar & Dropdown Alert Counts!")
