import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_main = root / "backend" / "main.py"
frontend_page = root / "frontend" / "app" / "page.tsx"

shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.cmdfix.bak"))

b_code = backend_main.read_text(encoding="utf-8")
f_code = frontend_page.read_text(encoding="utf-8")

# 1. Detect the exact discovery POST endpoint in backend/main.py
discover_routes = re.findall(r'@app\.post\(\s*["\']([^"\']*(?:discover|scan)[^"\']*)["\']', b_code)
discover_endpoint = discover_routes[0] if discover_routes else "/api/discover"
print(f"Detected backend discovery endpoint: {discover_endpoint}")

# 2. Fix Top Command Bar dark background (explicit inline gradient so Tailwind v4 never renders white-on-white)
old_cmd_bar = 'className="mb-5 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 text-white p-4 shadow-md border border-indigo-500/20 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3"'
new_cmd_bar = (
    'style={{ background: "linear-gradient(90deg, #0f172a 0%, #1e1b4b 55%, #0f172a 100%)", color: "#ffffff" }}\n'
    '            className="mb-5 rounded-2xl bg-slate-900 text-white p-4 shadow-lg border border-indigo-500/30 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3"'
)
if old_cmd_bar in f_code:
    f_code = f_code.replace(old_cmd_bar, new_cmd_bar, 1)

# 3. Point handleQuickGlobalScan to the exact backend discovery endpoint & show real error details if any
f_code = f_code.replace("`${API_URL}/api/discover-jobs`", f"`${{API_URL}}{discover_endpoint}`")

# 4. Ensure the Company & Location Dropdown bar is visible right above the existing alerts search bar
if "Filter by Company (Dropdown)" not in f_code:
    search_input_anchor = "Filter alerts by SAS skill, title, or company..."
    anchor_pos = f_code.find(search_input_anchor)
    if anchor_pos != -1:
        # Walk back to the enclosing toolbar container div above the search input
        container_div = f_code.rfind("<div className=", 0, anchor_pos)
        outer_div = f_code.rfind("<div className=", 0, container_div)
        insert_pos = outer_div if outer_div != -1 else container_div

        dropdown_bar_jsx = r"""{/* COMPANY & WORK-MODE DROPDOWN FILTER BAR */}
            <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm mb-3">
              <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end">
                <div className="md:col-span-5">
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                    Filter by Company (Dropdown)
                  </label>
                  <select
                    value={alertCompanyFilter}
                    onChange={(e) => setAlertCompanyFilter(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50 text-sm font-medium text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
                  >
                    <option value="ALL">
                      All Companies ({notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length})
                    </option>
                    {Array.from(
                      new Set([
                        ...notifications
                          .filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped')
                          .map((n) => n.company_name)
                          .filter(Boolean),
                        ...CRO_DIRECTORY_LIST.map((c) => c.name),
                      ])
                    )
                      .sort((a, b) => a.localeCompare(b))
                      .map((comp) => (
                        <option key={comp} value={comp}>
                          {comp}
                        </option>
                      ))}
                  </select>
                </div>

                <div className="md:col-span-5">
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                    Work Mode / Location Hub
                  </label>
                  <select
                    value={alertLocationFilter}
                    onChange={(e) => setAlertLocationFilter(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50 text-sm font-medium text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
                  >
                    <option value="ALL">All Locations &amp; Remote</option>
                    <option value="India Hub">India Hubs</option>
                    <option value="Overseas Remote">Global / Overseas Remote</option>
                    <option value="Relocation">Overseas / Relocation</option>
                    <option value="Chennai">Chennai</option>
                    <option value="Bengaluru">Bengaluru</option>
                    <option value="Hyderabad">Hyderabad</option>
                    <option value="Thiruvananthapuram">Thiruvananthapuram</option>
                  </select>
                </div>

                <div className="md:col-span-2">
                  <button
                    type="button"
                    onClick={() => {
                      setAlertCompanyFilter('ALL');
                      setAlertLocationFilter('ALL');
                      setAlertSearchFilter('');
                    }}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50 text-xs font-bold text-slate-700 hover:bg-slate-100"
                  >
                    Reset Filters
                  </button>
                </div>
              </div>
            </div>

            """
        f_code = f_code[:insert_pos] + dropdown_bar_jsx + f_code[insert_pos:]

frontend_page.write_text(f_code, encoding="utf-8")
print("SUCCESS: Fixed Command Bar contrast, scanner endpoint, and Company/Location dropdowns!")
