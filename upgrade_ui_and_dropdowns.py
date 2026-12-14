import re
import shutil
from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.ui_polish.bak"))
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


# 1. Add UI Filter, Company Dropdown, and Command Bar States
if "alertCompanyFilter" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if not active_tab_line:
        raise RuntimeError("Could not find activeTab state declaration in frontend/app/page.tsx")

    has_cro_list = "CRO_DIRECTORY_LIST" in code
    cro_fallback_def = "" if has_cro_list else """
  const CRO_DIRECTORY_LIST: Array<{
    name: string;
    category: string;
    locations: string[];
    focus: string;
    careersUrl: string;
  }> = [
    { name: 'IQVIA', category: 'Tier-1 Global CRO', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical SAS, CDISC SDTM/ADaM, Biostatistics', careersUrl: 'https://jobs.iqvia.com' },
    { name: 'Parexel', category: 'Tier-1 Global CRO', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Statistical Programming, SAS Enterprise Guide', careersUrl: 'https://jobs.parexel.com' },
    { name: 'ICON plc', category: 'Tier-1 Global CRO', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biometrics, SDTM/ADaM Programming, TLF Validation', careersUrl: 'https://careers.iconplc.com' },
    { name: 'Syneos Health', category: 'Tier-1 Global CRO', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical Data Management, Oncology Biometrics', careersUrl: 'https://www.syneoshealth.com/careers' },
    { name: 'Fortrea', category: 'Tier-1 Global CRO', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'SAS Macros, CDISC Standards, Regulatory Submissions', careersUrl: 'https://careers.fortrea.com' },
    { name: 'PPD (Thermo Fisher)', category: 'Tier-1 Global CRO', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics & Global Clinical Trial Analytics', careersUrl: 'https://jobs.thermofisher.com' },
    { name: 'Labcorp Drug Development', category: 'Tier-1 Global CRO', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Central Lab Data, Clinical SAS Programming', careersUrl: 'https://careers.labcorp.com' },
    { name: 'Navitas Life Sciences', category: 'Clinical & Regulatory CRO', locations: ['Chennai', 'Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biometrics, Statistical Programming, Regulatory Data', careersUrl: 'https://www.navitaslifesciences.com/careers' },
    { name: 'Ephicacy', category: 'Biometrics Specialist CRO', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Pure-Play Clinical SAS Programming, SDTM/ADaM', careersUrl: 'https://www.ephicacy.com/careers/' },
    { name: 'Cytel', category: 'Biometrics & Trial Design CRO', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Adaptive Clinical Trials, Statistical Programming', careersUrl: 'https://www.cytel.com/careers' },
    { name: 'Syngene International', category: 'CRO & CDMO Hub', locations: ['Bengaluru', 'Hyderabad'], focus: 'Clinical Development, Biometrics, SAS Programming', careersUrl: 'https://www.syngeneintl.com/careers/' },
    { name: 'Medpace', category: 'Full-Service Global CRO', locations: ['Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Phase I-IV Biometrics, SAS Programming', careersUrl: 'https://careers.medpace.com/' },
    { name: 'Worldwide Clinical Trials', category: 'Full-Service Global CRO', locations: ['Chennai', 'Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'CNS & Oncology Statistical Programming', careersUrl: 'https://www.worldwide.com/careers/' },
    { name: 'Caidya', category: 'Mid-Size Global CRO', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Hematology/Oncology Biometrics, Clinical SAS', careersUrl: 'https://www.caidya.com/careers/' },
    { name: 'Tigermed', category: 'APAC & Global CRO', locations: ['Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biometrics, Multi-Regional Clinical Trials', careersUrl: 'https://www.tigermedgrp.com/careers' },
    { name: 'Novotech', category: 'APAC & Global Biotech CRO', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biotech Clinical Trials, SDTM/ADaM Validation', careersUrl: 'https://novotech-cro.com/careers' },
    { name: 'Clario', category: 'Clinical Endpoint Technology CRO', locations: ['Chennai', 'Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Cardiac Safety & Imaging Clinical Data Analytics', careersUrl: 'https://clario.com/careers/' },
    { name: 'ClinChoice', category: 'Global Life Sciences CRO', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics, Clinical SAS Programming', careersUrl: 'https://clinchoice.com/careers/' },
    { name: 'George Clinical', category: 'Academic & Scientific CRO', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Renal & Oncology Clinical Trials, Biometrics', careersUrl: 'https://www.georgeclinical.com/careers' },
    { name: 'MaxisIT', category: 'Clinical Data Analytics Platform', locations: ['Chennai', 'Bengaluru', 'Global / Overseas Remote'], focus: 'Clinical Data Lake, SDTM/ADaM Automation', careersUrl: 'https://www.maxisit.com/careers/' },
    { name: 'Cognizant Life Sciences', category: 'FSP Biometrics Partner', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'Overseas / Relocation'], focus: 'FSP Statistical Programming for Top-10 Pharma', careersUrl: 'https://careers.cognizant.com' },
    { name: 'TCS Life Sciences', category: 'FSP Biometrics Partner', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'Overseas / Relocation'], focus: 'Clinical Data Management, Statistical Programming', careersUrl: 'https://www.tcs.com/careers' },
    { name: 'Accenture Life Sciences', category: 'FSP Clinical Data Partner', locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical Data Engineering, SAS/R Biometrics', careersUrl: 'https://www.accenture.com/in-en/careers' },
    { name: 'Veeva Systems', category: 'Clinical Cloud & Data', locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Veeva Vault EDC/CDMS, Clinical Data Standards', careersUrl: 'https://careers.veeva.com/' },
    { name: 'Pfizer (Global Biometrics)', category: 'Pharma R&D Center', locations: ['Chennai', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Global Biometrics & Statistical Programming', careersUrl: 'https://www.pfizer.com/about/careers' },
    { name: 'GSK (Global Capability Center)', category: 'Pharma R&D Center', locations: ['Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics, Clinical Programming', careersUrl: 'https://www.gsk.com/en-gb/careers/' },
  ];
"""

    ui_polish_states_and_helpers = cro_fallback_def + r"""  const [alertCompanyFilter, setAlertCompanyFilter] = useState<string>('ALL');
  const [alertLocationFilter, setAlertLocationFilter] = useState<string>('ALL');
  const [alertSearchFilter, setAlertSearchFilter] = useState<string>('');
  const [profileDropdownCompany, setProfileDropdownCompany] = useState<string>('');
  const [quickScanning, setQuickScanning] = useState<boolean>(false);
  const [expandedOutreachCards, setExpandedOutreachCards] = useState<Record<string, boolean>>({});

  const addCompanyToTargetList = (companyName: string) => {
    const cleanName = companyName.trim();
    if (!cleanName) return;
    const currentList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    if (currentList.some((c) => c.toLowerCase() === cleanName.toLowerCase())) {
      showPopup('warning', `${cleanName} is already in your Target Companies.`, 'No Changes');
      return;
    }
    const nextList = [...currentList, cleanName];
    setTargetCompaniesInput(nextList.join(', '));
    showPopup('success', `Added ${cleanName} — click Save Profile to lock in.`, 'Company Selected');
  };

  const removeCompanyFromTargetList = (companyName: string) => {
    const currentList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const nextList = currentList.filter((c) => c.toLowerCase() !== companyName.toLowerCase());
    setTargetCompaniesInput(nextList.join(', '));
    showPopup('info', `Removed ${companyName} from draft list.`, 'Company Removed');
  };

  const applyCompanyPresetGroup = (presetType: 'tier1' | 'chennai' | 'all') => {
    const currentList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const existingLower = new Set(currentList.map((c) => c.toLowerCase()));
    let candidates: string[] = [];
    if (presetType === 'tier1') {
      candidates = CRO_DIRECTORY_LIST.filter((c) => c.category.includes('Tier-1')).map((c) => c.name);
    } else if (presetType === 'chennai') {
      candidates = CRO_DIRECTORY_LIST.filter((c) => c.locations.includes('Chennai')).map((c) => c.name);
    } else {
      candidates = CRO_DIRECTORY_LIST.map((c) => c.name);
    }
    const toAdd = candidates.filter((name) => !existingLower.has(name.toLowerCase()));
    if (toAdd.length === 0) {
      showPopup('warning', 'All companies from that preset are already added.', 'No Changes');
      return;
    }
    setTargetCompaniesInput([...currentList, ...toAdd].join(', '));
    showPopup('success', `Added ${toAdd.length} companies! Click Save Profile to update alerts.`, 'Preset Applied');
  };

  const handleQuickGlobalScan = async () => {
    if (quickScanning) return;
    setQuickScanning(true);
    showPopup('info', 'Scanning global & Indian CRO boards for Clinical SAS roles...', 'Scan Started');
    try {
      const res = await fetch(`${API_URL}/api/discover-jobs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: user?.id }),
      });
      if (!res.ok) throw new Error('Scan request returned an error');
      const data = await res.json();
      const addedCount = data?.new_alerts ?? data?.inserted ?? 0;
      showPopup(
        'success',
        addedCount > 0
          ? `Found ${addedCount} new Clinical SAS role(s)! Refreshing feed...`
          : 'Scan complete — your alert feed is up to date.',
        'Scan Complete'
      );
      if (typeof loadAllData === 'function' && user?.id) {
        await loadAllData(user.id);
      }
    } catch {
      showPopup('error', 'Could not reach backend scanner. Check that port 8000 is running.');
    } finally {
      setQuickScanning(false);
    }
  };
"""
    pos = active_tab_line.end()
    code = code[:pos] + ui_polish_states_and_helpers + code[pos:]

# 2. Wire Company, Location & Search Dropdown Filters into filteredNotifications
filter_anchor = "const filteredNotifications = notifications.filter((n) => {"
if filter_anchor in code and "alertCompanyFilter" not in code.split(filter_anchor, 1)[1][:600]:
    extra_filter_logic = """const filteredNotifications = notifications.filter((n) => {
              if (n.decision === 'dismissed' || n.decision === 'skipped') return false;
              if (alertCompanyFilter !== 'ALL' && (n.company_name || '').toLowerCase() !== alertCompanyFilter.toLowerCase()) return false;
              const locBlob = `${(n as any).location || ''} ${n.overall_summary || ''}`.toLowerCase();
              if (alertLocationFilter !== 'ALL' && !locBlob.includes(alertLocationFilter.toLowerCase())) return false;
              if (alertSearchFilter.trim()) {
                const q = alertSearchFilter.trim().toLowerCase();
                const hay = `${n.job_title || ''} ${n.company_name || ''} ${n.overall_summary || ''}`.toLowerCase();
                if (!hay.includes(q)) return false;
              }"""
    code = code.replace(filter_anchor, extra_filter_logic, 1)

# 3. Add Company Dropdown + Location Dropdown + Search Bar inside Job Alerts Tab
alerts_tab_match = re.search(r"\{\s*activeTab\s*===\s*['\"]alerts['\"]\s*&&\s*\(", code)
if alerts_tab_match and "Filter by Company (Dropdown)" not in code:
    # Find the opening wrapper div right after {activeTab === 'alerts' && (
    after_alerts = code[alerts_tab_match.end():]
    first_div_end = after_alerts.find(">")
    if first_div_end != -1:
        insert_toolbar_pos = alerts_tab_match.end() + first_div_end + 1
        alerts_dropdown_toolbar = r"""
            {/* STREAMLINED COMPANY & LOCATION DROPDOWN FILTER BAR */}
            <div className="bg-white rounded-2xl border border-slate-200/90 p-4 shadow-sm mb-4">
              <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-center">
                <div className="md:col-span-4">
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                    Filter by Company (Dropdown)
                  </label>
                  <select
                    value={alertCompanyFilter}
                    onChange={(e) => setAlertCompanyFilter(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50/70 text-sm font-medium text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 transition-all"
                  >
                    <option value="ALL">All Companies ({notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length})</option>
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

                <div className="md:col-span-4">
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                    Work Mode / Location Hub
                  </label>
                  <select
                    value={alertLocationFilter}
                    onChange={(e) => setAlertLocationFilter(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50/70 text-sm font-medium text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 transition-all"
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

                <div className="md:col-span-4">
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                    Keyword Search
                  </label>
                  <div className="flex items-center gap-2">
                    <input
                      type="text"
                      value={alertSearchFilter}
                      onChange={(e) => setAlertSearchFilter(e.target.value)}
                      placeholder="SDTM, ADaM, SAS EG, Remote..."
                      className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-slate-50/70 text-sm text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 transition-all"
                    />
                    {(alertCompanyFilter !== 'ALL' || alertLocationFilter !== 'ALL' || alertSearchFilter) && (
                      <button
                        type="button"
                        onClick={() => {
                          setAlertCompanyFilter('ALL');
                          setAlertLocationFilter('ALL');
                          setAlertSearchFilter('');
                        }}
                        className="px-3 py-2 rounded-xl border border-slate-200 text-xs font-bold text-slate-600 hover:bg-slate-100 shrink-0"
                      >
                        Reset
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
"""
        code = code[:insert_toolbar_pos] + alerts_dropdown_toolbar + code[insert_toolbar_pos:]

# 4. Upgrade "Target Companies" in Resume & Profile with Interactive Dropdown + Presets + Removable Chips
tc_val_idx = code.find("value={targetCompaniesInput}")
if tc_val_idx != -1 and "profileDropdownCompany" not in code[max(0, tc_val_idx - 1200) : tc_val_idx]:
    ta_start = code.rfind("<textarea", 0, tc_val_idx)
    if ta_start != -1:
        company_dropdown_picker_jsx = r"""{/* INTERACTIVE COMPANY DROPDOWN + ONE-CLICK PRESETS + REMOVABLE CHIPS */}
                  <div className="space-y-2.5 mb-2.5 p-3.5 rounded-xl bg-slate-50/90 border border-slate-200/90">
                    <div className="flex flex-col sm:flex-row gap-2">
                      <select
                        value={profileDropdownCompany}
                        onChange={(e) => {
                          const val = e.target.value;
                          setProfileDropdownCompany(val);
                          if (val) {
                            addCompanyToTargetList(val);
                            setProfileDropdownCompany('');
                          }
                        }}
                        className="flex-1 px-3 py-2 rounded-xl border border-slate-300 bg-white text-sm font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
                      >
                        <option value="">+ Select a CRO / Pharma Company from Dropdown...</option>
                        <optgroup label="Tier-1 Global CROs">
                          {CRO_DIRECTORY_LIST.filter((c) => c.category.includes('Tier-1')).map((c) => (
                            <option key={c.name} value={c.name}>
                              {c.name} ({c.locations.slice(0, 3).join(', ')})
                            </option>
                          ))}
                        </optgroup>
                        <optgroup label="Biometrics & Clinical CROs">
                          {CRO_DIRECTORY_LIST.filter(
                            (c) => !c.category.includes('Tier-1') && !c.category.includes('FSP') && !c.category.includes('Pharma')
                          ).map((c) => (
                            <option key={c.name} value={c.name}>
                              {c.name} ({c.locations.slice(0, 3).join(', ')})
                            </option>
                          ))}
                        </optgroup>
                        <optgroup label="FSP Biometrics & Pharma R&D">
                          {CRO_DIRECTORY_LIST.filter(
                            (c) => c.category.includes('FSP') || c.category.includes('Pharma')
                          ).map((c) => (
                            <option key={c.name} value={c.name}>
                              {c.name} ({c.locations.slice(0, 3).join(', ')})
                            </option>
                          ))}
                        </optgroup>
                      </select>
                    </div>

                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="text-[11px] font-bold text-slate-400 mr-1">Quick Add:</span>
                      <button
                        type="button"
                        onClick={() => applyCompanyPresetGroup('tier1')}
                        className="px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 border border-indigo-200 text-[11px] font-bold hover:bg-indigo-100 transition-colors"
                      >
                        + Tier-1 CROs
                      </button>
                      <button
                        type="button"
                        onClick={() => applyCompanyPresetGroup('chennai')}
                        className="px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 border border-emerald-200 text-[11px] font-bold hover:bg-emerald-100 transition-colors"
                      >
                        + Chennai Hubs
                      </button>
                      <button
                        type="button"
                        onClick={() => applyCompanyPresetGroup('all')}
                        className="px-2.5 py-1 rounded-lg bg-slate-200/70 text-slate-700 text-[11px] font-bold hover:bg-slate-200 transition-colors"
                      >
                        + All {CRO_DIRECTORY_LIST.length} CROs
                      </button>
                    </div>

                    {(() => {
                      const chips = (targetCompaniesInput || '')
                        .split(',')
                        .map((s) => s.trim())
                        .filter(Boolean);
                      if (chips.length === 0) return null;
                      return (
                        <div className="flex flex-wrap gap-1.5 max-h-28 overflow-y-auto pt-1">
                          {chips.map((comp) => (
                            <span
                              key={comp}
                              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white border border-slate-200 text-xs font-semibold text-slate-700 shadow-2xs"
                            >
                              <span>{comp}</span>
                              <button
                                type="button"
                                onClick={() => removeCompanyFromTargetList(comp)}
                                aria-label={`Remove ${comp}`}
                                className="text-slate-400 hover:text-rose-600 font-bold leading-none"
                              >
                                ×
                              </button>
                            </span>
                          ))}
                        </div>
                      );
                    })()}
                  </div>
                  """
        code = code[:ta_start] + company_dropdown_picker_jsx + code[ta_start:]

# 5. Add Sleek 1-Click Top Command Bar right above the first tab panel
first_tab_panel = re.search(r"\{\s*activeTab\s*===\s*['\"][a-zA-Z0-9_-]+['\"]\s*&&\s*\(", code)
if first_tab_panel and "CAREER COMMAND BAR" not in code:
    command_bar_jsx = r"""          {/* TOP 1-CLICK CAREER COMMAND BAR */}
          <div className="mb-5 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 text-white p-4 shadow-md border border-indigo-500/20 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-400/30 text-[11px] font-bold">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                Global &amp; India SAS Radar
              </span>
              <button
                type="button"
                onClick={() => setActiveTab('alerts')}
                className="px-3 py-1 rounded-full bg-white/10 hover:bg-white/20 text-xs font-semibold transition-colors"
              >
                Alerts: <strong>{notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length}</strong>
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('kanban')}
                className="px-3 py-1 rounded-full bg-white/10 hover:bg-white/20 text-xs font-semibold transition-colors"
              >
                Pipeline: <strong>{applications.length}</strong>
              </button>
              <span className="px-3 py-1 rounded-full bg-white/10 text-xs font-semibold">
                Target CROs: <strong>{(targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean).length}</strong>
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                disabled={quickScanning}
                onClick={handleQuickGlobalScan}
                className="px-3.5 py-2 rounded-xl bg-indigo-500 hover:bg-indigo-400 disabled:opacity-60 text-white text-xs font-bold shadow-sm transition-all"
              >
                {quickScanning ? 'Scanning CROs...' : '⚡ Scan New Jobs Now'}
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('cro_directory' as any)}
                className="px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-white text-xs font-semibold border border-white/15 transition-all"
              >
                CRO Directory ({CRO_DIRECTORY_LIST.length})
              </button>
            </div>
          </div>

"""
    insert_cmd_pos = first_tab_panel.start()
    code = code[:insert_cmd_pos] + command_bar_jsx + code[insert_cmd_pos:]

# 6. Polish global input & card focus styling across page.tsx
code = code.replace(
    "rounded-2xl bg-white border border-slate-200",
    "rounded-2xl bg-white border border-slate-200/90 shadow-sm hover:shadow-md transition-shadow",
)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(code, encoding="utf-8")
print("SUCCESS: Added Company Dropdowns, Top 1-Click Command Bar, and App-Wide UI Polish!")
