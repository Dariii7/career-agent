import re
import shutil
from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.cro_tab3.bak"))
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


# 1. Extend activeTab union type if explicitly typed
tab_state_match = re.search(r"const\s+\[activeTab,\s*setActiveTab\]\s*=\s*useState<([^>]+)>\(", code)
if tab_state_match and "'cro_directory'" not in tab_state_match.group(1):
    old_union = tab_state_match.group(1)
    code = code.replace(
        f"useState<{old_union}>(",
        f"useState<{old_union} | 'cro_directory'>(",
        1,
    )

# 2. Add CRO Directory filter states & location-wise CRO dataset right after activeTab state
if "selectedCroLocation" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if not active_tab_line:
        raise RuntimeError("Could not locate activeTab state declaration in frontend/app/page.tsx")

    cro_data_and_state = """  const [selectedCroLocation, setSelectedCroLocation] = useState<string>('All Locations');
  const [croSearchQuery, setCroSearchQuery] = useState<string>('');

  const CRO_LOCATION_OPTIONS = [
    'All Locations',
    'Chennai',
    'Bengaluru',
    'Hyderabad',
    'Thiruvananthapuram',
    'Mumbai / Pune / NCR',
    'Global / Overseas Remote',
    'Overseas / Relocation',
  ];

  const CRO_DIRECTORY_LIST: Array<{
    name: string;
    category: string;
    locations: string[];
    focus: string;
    careersUrl: string;
  }> = [
    {
      name: 'IQVIA',
      category: 'Tier-1 Global CRO',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Clinical SAS, CDISC SDTM/ADaM, Biostatistics, Real-World Evidence',
      careersUrl: 'https://jobs.iqvia.com/en/search-jobs/SAS/24443/1',
    },
    {
      name: 'Parexel',
      category: 'Tier-1 Global CRO',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Statistical Programming, SAS Enterprise Guide, Phase I-IV Clinical Trials',
      careersUrl: 'https://jobs.parexel.com/en/search-jobs/SAS',
    },
    {
      name: 'ICON plc',
      category: 'Tier-1 Global CRO',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Biometrics, SDTM/ADaM Dataset Programming, TLF Validation',
      careersUrl: 'https://careers.iconplc.com/jobs?keywords=SAS',
    },
    {
      name: 'Syneos Health',
      category: 'Tier-1 Global CRO',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Clinical Data Management, Statistical Programming, Oncology Biometrics',
      careersUrl: 'https://www.syneoshealth.com/careers',
    },
    {
      name: 'Fortrea',
      category: 'Tier-1 Global CRO',
      locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Clinical Pharmacology, SAS Macros, CDISC Standards, Regulatory Submissions',
      careersUrl: 'https://careers.fortrea.com/global/en/search-results?keywords=SAS',
    },
    {
      name: 'PPD (Thermo Fisher)',
      category: 'Tier-1 Global CRO',
      locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Biostatistics & Programming, Global Clinical Trial Analytics',
      careersUrl: 'https://jobs.thermofisher.com/global/en/search-results?keywords=Statistical%20Programmer',
    },
    {
      name: 'Labcorp Drug Development',
      category: 'Tier-1 Global CRO',
      locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Central Lab Data, Clinical SAS Programming, Biomarker Analytics',
      careersUrl: 'https://careers.labcorp.com/global/en/search-results?keywords=SAS',
    },
    {
      name: 'Navitas Life Sciences',
      category: 'Clinical & Regulatory CRO',
      locations: ['Chennai', 'Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Biometrics, Statistical Programming, Pharmacovigilance & Regulatory Data',
      careersUrl: 'https://www.navitaslifesciences.com/careers',
    },
    {
      name: 'Ephicacy',
      category: 'Biometrics Specialist CRO',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Pure-Play Clinical SAS Programming, CDISC SDTM/ADaM, R & Python Biometrics',
      careersUrl: 'https://www.ephicacy.com/careers/',
    },
    {
      name: 'Cytel',
      category: 'Biometrics & Trial Design CRO',
      locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Adaptive Clinical Trials, Statistical Programming, Biostatistical Consulting',
      careersUrl: 'https://www.cytel.com/careers',
    },
    {
      name: 'Syngene International',
      category: 'CRO & CDMO Hub',
      locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR'],
      focus: 'Clinical Development, Biometrics, SAS Statistical Programming',
      careersUrl: 'https://www.syngeneintl.com/careers/',
    },
    {
      name: 'Medpace',
      category: 'Full-Service Global CRO',
      locations: ['Bengaluru', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Phase I-IV Biometrics, SAS Programming, Medical Device & Pharma Trials',
      careersUrl: 'https://careers.medpace.com/',
    },
    {
      name: 'Worldwide Clinical Trials',
      category: 'Full-Service Global CRO',
      locations: ['Chennai', 'Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'CNS, Cardiovascular & Oncology Statistical Programming, CDISC Compliance',
      careersUrl: 'https://www.worldwide.com/careers/',
    },
    {
      name: 'Caidya',
      category: 'Mid-Size Global CRO',
      locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Hematology/Oncology Biometrics, Clinical SAS & Data Standardization',
      careersUrl: 'https://www.caidya.com/careers/',
    },
    {
      name: 'Tigermed',
      category: 'APAC & Global CRO',
      locations: ['Bengaluru', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Biometrics, Statistical Analysis, Multi-Regional Clinical Trials',
      careersUrl: 'https://www.tigermedgrp.com/careers',
    },
    {
      name: 'Novotech',
      category: 'APAC & Global Biotech CRO',
      locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Biotech Clinical Trials, Statistical Programming, SDTM/ADaM Validation',
      careersUrl: 'https://novotech-cro.com/careers',
    },
    {
      name: 'Clario',
      category: 'Clinical Endpoint Technology CRO',
      locations: ['Chennai', 'Bengaluru', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'eCOA, Cardiac Safety & Imaging Clinical Data Analytics, SAS Reporting',
      careersUrl: 'https://clario.com/careers/',
    },
    {
      name: 'ClinChoice',
      category: 'Global Life Sciences CRO',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Biostatistics, Clinical SAS Programming, Regulatory & Safety Analytics',
      careersUrl: 'https://clinchoice.com/careers/',
    },
    {
      name: 'George Clinical',
      category: 'Academic & Scientific CRO',
      locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Renal, Cardiovascular & Oncology Clinical Trials, Biometrics',
      careersUrl: 'https://www.georgeclinical.com/careers',
    },
    {
      name: 'MaxisIT',
      category: 'Clinical Data Analytics Platform',
      locations: ['Chennai', 'Bengaluru', 'Mumbai / Pune / NCR', 'Global / Overseas Remote'],
      focus: 'Clinical Data Lake, SDTM/ADaM Automation, Statistical Computing Environments',
      careersUrl: 'https://www.maxisit.com/careers/',
    },
    {
      name: 'Cognizant Life Sciences',
      category: 'FSP Biometrics Partner',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'Mumbai / Pune / NCR', 'Overseas / Relocation'],
      focus: 'FSP Statistical Programming for Top-10 Pharma, Base SAS & Macros',
      careersUrl: 'https://careers.cognizant.com/global-en/',
    },
    {
      name: 'TCS Life Sciences',
      category: 'FSP Biometrics Partner',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'Mumbai / Pune / NCR', 'Overseas / Relocation'],
      focus: 'Clinical Data Management, Statistical Programming, Regulatory Submissions',
      careersUrl: 'https://www.tcs.com/careers',
    },
    {
      name: 'Accenture Life Sciences',
      category: 'FSP Clinical Data Partner',
      locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Clinical Data Engineering, SAS/R Biometrics, RWE Analytics',
      careersUrl: 'https://www.accenture.com/in-en/careers',
    },
    {
      name: 'Veeva Systems',
      category: 'Clinical Cloud & Data',
      locations: ['Bengaluru', 'Hyderabad', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Veeva Vault EDC/CDMS, Clinical Data Standards & Trial Analytics',
      careersUrl: 'https://careers.veeva.com/',
    },
    {
      name: 'Pfizer (Global Biometrics)',
      category: 'Pharma R&D Center',
      locations: ['Chennai', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Global Biometrics & Data Management, Statistical Programming, CDISC',
      careersUrl: 'https://www.pfizer.com/about/careers',
    },
    {
      name: 'GSK (Global Capability Center)',
      category: 'Pharma R&D Center',
      locations: ['Bengaluru', 'Mumbai / Pune / NCR', 'Global / Overseas Remote', 'Overseas / Relocation'],
      focus: 'Biostatistics, Clinical Programming, Vaccine & Specialty Medicine Trials',
      careersUrl: 'https://www.gsk.com/en-gb/careers/',
    },
  ];

  const handleToggleCroTarget = async (croName: string) => {
    const existingList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const alreadyExists = existingList.some((c) => c.toLowerCase() === croName.toLowerCase());
    if (alreadyExists) {
      showPopup('warning', `${croName} is already in your Target Companies list.`, 'No Changes');
      return;
    }
    const updatedList = [...existingList, croName];
    const updatedInput = updatedList.join(', ');
    setTargetCompaniesInput(updatedInput);

    if (user?.id) {
      try {
        await supabase
          .from('profiles')
          .update({ target_companies: updatedList })
          .eq('id', user.id);
      } catch {
        // Local state updated even if offline
      }
    }
    showPopup('success', `Added ${croName} to your automated SAS job alert targets!`, 'CRO Added');
  };

  const handleAddAllFilteredCros = async (filteredList: Array<{ name: string }>) => {
    const existingList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const existingLower = new Set(existingList.map((c) => c.toLowerCase()));
    const newNames = filteredList
      .map((c) => c.name)
      .filter((name) => !existingLower.has(name.toLowerCase()));

    if (newNames.length === 0) {
      showPopup('warning', `All CROs for ${selectedCroLocation} are already in your Target Companies.`, 'No Changes');
      return;
    }
    const updatedList = [...existingList, ...newNames];
    setTargetCompaniesInput(updatedList.join(', '));

    if (user?.id) {
      try {
        await supabase
          .from('profiles')
          .update({ target_companies: updatedList })
          .eq('id', user.id);
      } catch {
        // Local state updated
      }
    }
    showPopup(
      'success',
      `Added ${newNames.length} CRO${newNames.length > 1 ? 's' : ''} (${selectedCroLocation}) to your alert targets!`,
      'Bulk CROs Added'
    );
  };
"""
    insert_pos = active_tab_line.end()
    code = code[:insert_pos] + cro_data_and_state + code[insert_pos:]

# 3. Dynamically detect how 'Company Board' is wired in the sidebar and add 'CRO Directory'
if "CRO Directory" not in code:
    cb_label_match = re.search(r"['\"]Company Board['\"]", code)
    if not cb_label_match:
        raise RuntimeError("Could not find 'Company Board' label in frontend/app/page.tsx")

    cb_pos = cb_label_match.start()
    obj_start = code.rfind("{", max(0, cb_pos - 160), cb_pos)
    obj_end = code.find("}", cb_pos, min(len(code), cb_pos + 160))

    if obj_start != -1 and obj_end != -1 and ":" in code[obj_start:obj_end]:
        obj_text = code[obj_start : obj_end + 1]
        id_key_m = re.search(r"\b(id|key|tab|value)\s*:", obj_text)
        lbl_key_m = re.search(r"\b(label|title|name)\s*:\s*['\"]Company Board['\"]", obj_text)
        cnt_key_m = re.search(r"\b(count|badge)\s*:", obj_text)

        id_key = id_key_m.group(1) if id_key_m else "id"
        lbl_key = lbl_key_m.group(1) if lbl_key_m else "label"
        cnt_part = f", {cnt_key_m.group(1)}: CRO_DIRECTORY_LIST.length" if cnt_key_m else ""

        new_nav_obj = f", {{ {id_key}: 'cro_directory', {lbl_key}: 'CRO Directory'{cnt_part} }}"
        code = code[: obj_end + 1] + new_nav_obj + code[obj_end + 1 :]
    else:
        btn_start = code.rfind("<button", 0, cb_pos)
        btn_close = code.find("</button>", cb_pos)
        if btn_start == -1 or btn_close == -1:
            raise RuntimeError("Could not locate enclosing sidebar item for 'Company Board'")
        btn_close_end = btn_close + len("</button>")
        cro_sidebar_btn = """
          <button
            onClick={() => setActiveTab('cro_directory')}
            className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors ${
              activeTab === 'cro_directory'
                ? 'bg-indigo-50 text-indigo-700 font-semibold'
                : 'text-slate-600 hover:bg-slate-100'
            }`}
          >
            <span>CRO Directory</span>
            <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-100 text-indigo-700 font-semibold">
              {CRO_DIRECTORY_LIST.length}
            </span>
          </button>"""
        code = code[:btn_close_end] + cro_sidebar_btn + code[btn_close_end:]

# 4. Auto-detect all {activeTab === '...' && (} tab panels and insert CRO Directory before the last panel
if "activeTab === 'cro_directory'" not in code:
    tab_panels = list(re.finditer(r"\{\s*activeTab\s*===\s*['\"]([a-zA-Z0-9_-]+)['\"]\s*&&\s*\(", code))
    if not tab_panels:
        raise RuntimeError("Could not locate any {activeTab === '...' && (} tab panels in frontend/app/page.tsx")

    # Insert right before the final tab panel (Resume & Profile)
    target_panel = tab_panels[-1]
    print(f"Detected final tab panel '{target_panel.group(1)}' — inserting CRO Directory panel right before it.")

    cro_tab_jsx = """          {/* TAB: LOCATION-WISE CRO COMPANY DIRECTORY */}
          {activeTab === 'cro_directory' && (() => {
            const savedTargetsLower = new Set(
              (targetCompaniesInput || '')
                .split(',')
                .map((s) => s.trim().toLowerCase())
                .filter(Boolean)
            );

            const filteredCros = CRO_DIRECTORY_LIST.filter((cro) => {
              const matchesLocation =
                selectedCroLocation === 'All Locations' ||
                cro.locations.includes(selectedCroLocation);
              const q = croSearchQuery.trim().toLowerCase();
              const matchesSearch =
                !q ||
                cro.name.toLowerCase().includes(q) ||
                cro.category.toLowerCase().includes(q) ||
                cro.focus.toLowerCase().includes(q) ||
                cro.locations.some((loc) => loc.toLowerCase().includes(q));
              return matchesLocation && matchesSearch;
            });

            return (
              <div className="space-y-5">
                <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
                  <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                    <div>
                      <h2 className="text-lg font-bold text-slate-900">
                        Location-Wise CRO &amp; Biometrics Company Directory
                      </h2>
                      <p className="text-sm text-slate-600 mt-0.5">
                        Select a location to view Clinical Research Organizations hiring in that hub or offering global remote/relocation roles, and add them directly to your automated SAS job alerts.
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleAddAllFilteredCros(filteredCros)}
                      className="px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700 shrink-0 shadow-sm"
                    >
                      + Add All {selectedCroLocation} CROs ({filteredCros.length})
                    </button>
                  </div>

                  {/* Location-Wise Filter Pills + Search */}
                  <div className="mt-4 pt-4 border-t border-slate-100 space-y-3">
                    <div className="flex flex-wrap items-center gap-2">
                      {CRO_LOCATION_OPTIONS.map((loc) => {
                        const count =
                          loc === 'All Locations'
                            ? CRO_DIRECTORY_LIST.length
                            : CRO_DIRECTORY_LIST.filter((c) => c.locations.includes(loc)).length;
                        const isSelected = selectedCroLocation === loc;
                        return (
                          <button
                            key={loc}
                            type="button"
                            onClick={() => setSelectedCroLocation(loc)}
                            className={`px-3.5 py-1.5 rounded-full text-xs font-semibold border transition-all ${
                              isSelected
                                ? 'bg-indigo-600 text-white border-indigo-600 shadow-sm'
                                : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-indigo-50 hover:border-indigo-200'
                            }`}
                          >
                            {loc} ({count})
                          </button>
                        );
                      })}
                    </div>

                    <div className="flex flex-col sm:flex-row sm:items-center gap-3">
                      <input
                        type="text"
                        value={croSearchQuery}
                        onChange={(e) => setCroSearchQuery(e.target.value)}
                        placeholder="Search CRO by name, city, SDTM/ADaM, FSP, or specialty..."
                        className="flex-1 px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                      />
                      <span className="text-xs font-semibold text-slate-500">
                        Showing {filteredCros.length} of {CRO_DIRECTORY_LIST.length} organizations
                      </span>
                    </div>
                  </div>
                </div>

                {/* Filtered CRO Cards Grid */}
                {filteredCros.length === 0 ? (
                  <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">
                    No CROs matched your current search text under <strong>{selectedCroLocation}</strong>. Clear the search box or switch locations above.
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {filteredCros.map((cro) => {
                      const isAdded = savedTargetsLower.has(cro.name.toLowerCase());
                      return (
                        <div
                          key={cro.name}
                          className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm hover:border-indigo-200 transition-colors flex flex-col justify-between gap-4"
                        >
                          <div>
                            <div className="flex items-start justify-between gap-2">
                              <div>
                                <h3 className="text-base font-bold text-slate-900">{cro.name}</h3>
                                <span className="inline-block mt-1 text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                                  {cro.category}
                                </span>
                              </div>
                              <a
                                href={cro.careersUrl}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 shrink-0"
                              >
                                Careers ↗
                              </a>
                            </div>

                            <p className="mt-3 text-xs text-slate-600 leading-relaxed">
                              <strong className="text-slate-800">Biometrics &amp; SAS Focus:</strong> {cro.focus}
                            </p>

                            <div className="mt-3">
                              <p className="text-[11px] font-bold uppercase tracking-wide text-slate-400 mb-1.5">
                                Active Hiring Locations
                              </p>
                              <div className="flex flex-wrap gap-1.5">
                                {cro.locations.map((loc) => {
                                  const highlight =
                                    selectedCroLocation !== 'All Locations' &&
                                    loc === selectedCroLocation;
                                  return (
                                    <span
                                      key={loc}
                                      className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-lg border ${
                                        highlight
                                          ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                                          : 'bg-slate-50 text-slate-600 border-slate-200'
                                      }`}
                                    >
                                      {loc}
                                    </span>
                                  );
                                })}
                              </div>
                            </div>
                          </div>

                          <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                            <button
                              type="button"
                              onClick={() => handleToggleCroTarget(cro.name)}
                              className={`flex-1 px-3.5 py-2 rounded-xl text-xs font-bold transition-colors ${
                                isAdded
                                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                  : 'bg-slate-900 text-white hover:bg-indigo-600'
                              }`}
                            >
                              {isAdded ? '✓ In Automated Alert Targets' : '+ Add to Alert Targets'}
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })()}

"""
    insert_tab_pos = target_panel.start()
    code = code[:insert_tab_pos] + cro_tab_jsx + code[insert_tab_pos:]

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(code, encoding="utf-8")
print("SUCCESS: Added Location-Wise CRO Directory tab to frontend/app/page.tsx!")
