import re
import shutil
from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.domain_role_fix.bak"))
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


# 1. Inject DomainSearchDropdown & RoleSearchDropdown right before export default function
if "DomainSearchDropdown" not in code:
    export_match = re.search(r"export\s+default\s+function\s+", code)
    if not export_match:
        raise RuntimeError("Could not find 'export default function' in frontend/app/page.tsx")

    domain_and_role_components = r"""
const CLINICAL_DOMAIN_OPTIONS: Array<{ name: string; desc: string }> = [
  { name: 'Tier-1 Global CRO', desc: 'Full-service global clinical research organizations (IQVIA, Parexel, ICON, Syneos, Fortrea)' },
  { name: 'Biometrics & Statistical Programming CRO', desc: 'Specialized SAS, R, CDISC SDTM/ADaM & TLF programming firms' },
  { name: 'FSP Biometrics Partner', desc: 'Functional Service Provider teams embedded with top-10 pharma sponsors' },
  { name: 'Pharma R&D Center', desc: 'In-house pharmaceutical biometrics, clinical data & biostatistics hubs' },
  { name: 'Clinical Trial Cloud & EDC', desc: 'Clinical data platforms, eCOA, imaging & analytics tech (Veeva, Medidata, Clario)' },
  { name: 'APAC & Regional CRO', desc: 'Asia-Pacific & multi-regional biotech clinical trial organizations' },
  { name: 'Pharmacovigilance & Regulatory', desc: 'Drug safety analytics, regulatory submissions & medical writing' },
  { name: 'Real-World Evidence (RWE)', desc: 'Post-market observational studies, epidemiology & healthcare outcomes' },
  { name: 'Healthcare Data & Life Sciences', desc: 'Hospital, payer & clinical data analytics organizations' },
];

const CLINICAL_ROLE_OPTIONS: Array<{ title: string; tag: string }> = [
  { title: 'Clinical SAS Programmer', tag: 'Core Match' },
  { title: 'Associate Statistical Programmer', tag: 'Entry / Mid' },
  { title: 'Statistical Programmer II', tag: 'Mid-Level' },
  { title: 'Senior Statistical Programmer', tag: 'Senior' },
  { title: 'CDISC SDTM / ADaM Programmer', tag: 'Standards' },
  { title: 'SAS Enterprise Guide Programmer', tag: 'SAS EG' },
  { title: 'TLF Validation Programmer', tag: 'Biometrics' },
  { title: 'FSP Statistical Programmer', tag: 'Pharma FSP' },
  { title: 'Biostatistician', tag: 'Statistics' },
  { title: 'Healthcare Data Analyst (SAS)', tag: 'Analytics' },
  { title: 'Clinical Data Manager', tag: 'CDM / EDC' },
  { title: 'Principal Statistical Programmer', tag: 'Lead' },
];

function findMatchingWorldwideCro(companyInput: string): WorldwideCroItem | undefined {
  const clean = (companyInput || '').trim().toLowerCase();
  if (!clean) return undefined;
  const aliases: Record<string, string> = {
    icon: 'icon plc',
    ppd: 'ppd (thermo fisher)',
    labcorp: 'labcorp drug development',
    navitas: 'navitas life sciences',
    syneos: 'syneos health',
    cognizant: 'cognizant life sciences',
    tcs: 'tcs life sciences',
    accenture: 'accenture life sciences',
    infosys: 'infosys life sciences',
    wipro: 'wipro life sciences',
    pfizer: 'pfizer (global biometrics)',
    novartis: 'novartis biometrics',
    roche: 'roche / genentech biometrics',
    astrazeneca: 'astrazeneca biometrics',
    sanofi: 'sanofi biometrics',
    gsk: 'gsk (global capability center)',
    wuxi: 'wuxi clinical (wuxi apptec)',
    medidata: 'medidata (dassault systèmes)',
    eurofins: 'eurofins clinical',
    'charles river': 'charles river laboratories',
  };
  const canonical = aliases[clean] || clean;
  return (
    WORLDWIDE_CRO_DIRECTORY.find((c) => c.name.toLowerCase() === canonical) ||
    (clean.length >= 3
      ? WORLDWIDE_CRO_DIRECTORY.find(
          (c) => c.name.toLowerCase().startsWith(clean) || c.name.toLowerCase().includes(clean)
        )
      : undefined)
  );
}

function DomainSearchDropdown({
  value,
  onChange,
  placeholder = 'Select or type industry domain...',
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || value).trim().toLowerCase();
  const filtered = CLINICAL_DOMAIN_OPTIONS.filter(
    (d) => !q || d.name.toLowerCase().includes(q) || d.desc.toLowerCase().includes(q)
  );

  return (
    <div ref={boxRef} className="relative w-full min-w-0">
      <div className="flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
        <input
          type="text"
          value={value}
          onFocus={() => setOpen(true)}
          onChange={(e) => {
            onChange(e.target.value);
            setSearch('');
            if (!open) setOpen(true);
          }}
          placeholder={placeholder}
          className="w-full min-w-0 flex-1 py-2.5 px-3 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && (
          <button
            type="button"
            onClick={() => {
              onChange('');
              setSearch('');
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => setOpen((prev) => !prev)}
          aria-label="Toggle domain dropdown"
          className="px-2.5 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {open && (
        <div className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
          <div className="p-2 bg-slate-50 border-b border-slate-200">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search industry domains..."
              className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div className="max-h-56 overflow-y-auto divide-y divide-slate-100">
            {filtered.map((dom) => (
              <button
                key={dom.name}
                type="button"
                onClick={() => {
                  onChange(dom.name);
                  setSearch('');
                  setOpen(false);
                }}
                className="w-full text-left px-3 py-2 hover:bg-indigo-50/70 transition-colors"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold text-slate-900">{dom.name}</span>
                  {value.toLowerCase() === dom.name.toLowerCase() && (
                    <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">
                      ✓ Selected
                    </span>
                  )}
                </div>
                <p className="text-[11px] text-slate-500 truncate mt-0.5">{dom.desc}</p>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function RoleSearchDropdown({
  value,
  onChange,
  placeholder = 'Target Role (e.g. Clinical SAS Programmer)',
  showQuickChips = true,
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
  showQuickChips?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || value).trim().toLowerCase();
  const filtered = CLINICAL_ROLE_OPTIONS.filter(
    (r) => !q || r.title.toLowerCase().includes(q) || r.tag.toLowerCase().includes(q)
  );

  return (
    <div ref={boxRef} className="relative w-full min-w-0 space-y-2">
      <div className="flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
        <span className="pl-3 pr-1 text-slate-400 text-xs select-none">💼</span>
        <input
          type="text"
          value={value}
          onFocus={() => setOpen(true)}
          onChange={(e) => {
            onChange(e.target.value);
            setSearch('');
            if (!open) setOpen(true);
          }}
          placeholder={placeholder}
          className="w-full min-w-0 flex-1 py-2.5 px-1.5 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && (
          <button
            type="button"
            onClick={() => {
              onChange('');
              setSearch('');
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => setOpen((prev) => !prev)}
          aria-label="Toggle role dropdown"
          className="px-3 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {showQuickChips && (
        <div className="flex flex-wrap gap-1.5">
          {[
            'Clinical SAS Programmer',
            'Statistical Programmer',
            'CDISC SDTM / ADaM Programmer',
            'SAS Enterprise Guide Programmer',
            'Biostatistician',
          ].map((presetRole) => {
            const active = value.trim().toLowerCase() === presetRole.toLowerCase();
            return (
              <button
                key={presetRole}
                type="button"
                onClick={() => {
                  onChange(presetRole);
                  setOpen(false);
                }}
                className={`px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${
                  active
                    ? 'bg-indigo-600 text-white border-indigo-600'
                    : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-indigo-50 hover:border-indigo-200'
                }`}
              >
                {presetRole}
              </button>
            );
          })}
        </div>
      )}

      {open && (
        <div className="absolute left-0 right-0 mt-1 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
          <div className="p-2 bg-slate-50 border-b border-slate-200">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search Clinical SAS & Biometrics roles..."
              className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div className="max-h-56 overflow-y-auto divide-y divide-slate-100">
            {filtered.map((roleItem) => (
              <button
                key={roleItem.title}
                type="button"
                onClick={() => {
                  onChange(roleItem.title);
                  setSearch('');
                  setOpen(false);
                }}
                className="w-full text-left px-3 py-2 hover:bg-indigo-50/70 transition-colors flex items-center justify-between gap-2"
              >
                <span className="text-xs font-bold text-slate-900">{roleItem.title}</span>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700">
                  {roleItem.tag}
                </span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

"""
    code = code[: export_match.start()] + domain_and_role_components + code[export_match.start() :]

# 2. Fix Company Board "Domain" and "Careers Page URL" fields + auto-populate Careers URL & Domain from Company Name
board_heading = "Add Company to Intelligence Board"
bh_idx = code.find(board_heading)
if bh_idx != -1:
    save_btn_idx = code.find("Save Company", bh_idx)
    if save_btn_idx != -1:
        section = code[bh_idx:save_btn_idx]

        # Extract the three CompanySearchDropdown tags inside "Add Company to Intelligence Board"
        csd_matches = list(re.finditer(r"<CompanySearchDropdown\s+[^>]*?/>", section, re.DOTALL))
        if len(csd_matches) >= 3:
            comp_tag = csd_matches[0].group(0)
            dom_tag = csd_matches[1].group(0)
            url_tag = csd_matches[2].group(0)

            def extract_val_and_setter(tag_str: str) -> tuple[str, str]:
                vm = re.search(r"value=\{([^}]+)\}", tag_str)
                cm = re.search(r"onChange=\{\(val\)\s*=>\s*([^}]+)\}", tag_str)
                val_v = vm.group(1).strip() if vm else ""
                set_call = cm.group(1).strip() if cm else ""
                setter_fn = set_call.split("(")[0].strip() if "(" in set_call else ""
                return val_v, setter_fn

            comp_val, comp_setter = extract_val_and_setter(comp_tag)
            dom_val, dom_setter = extract_val_and_setter(dom_tag)
            url_val, url_setter = extract_val_and_setter(url_tag)

            if comp_val and comp_setter and dom_val and dom_setter and url_val and url_setter:
                new_comp_tag = f"""<CompanySearchDropdown
                    value={{{comp_val}}}
                    onChange={{(val) => {{
                      {comp_setter}(val);
                      const matched = findMatchingWorldwideCro(val);
                      if (matched) {{
                        {url_setter}(matched.careersUrl);
                        if (!{dom_val} || CLINICAL_DOMAIN_OPTIONS.some((d) => d.name === {dom_val})) {{
                          {dom_setter}(matched.category);
                        }}
                      }}
                    }}}}
                    onSelectCompany={{(selectedName) => {{
                      {comp_setter}(selectedName);
                      const matched = findMatchingWorldwideCro(selectedName);
                      if (matched) {{
                        {url_setter}(matched.careersUrl);
                        {dom_setter}(matched.category);
                        showPopup('info', `Auto-filled Careers URL & Domain for ${{matched.name}}.`, 'Company Matched');
                      }}
                    }}}}
                    placeholder="Company Name (e.g. IQVIA, ICON plc, Parexel)"
                  />"""

                new_dom_tag = f"""<DomainSearchDropdown
                    value={{{dom_val}}}
                    onChange={{(val) => {dom_setter}(val)}}
                    placeholder="Domain (e.g. Tier-1 Global CRO)"
                  />"""

                new_url_tag = f"""<div className="relative flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
                    <span className="pl-3 pr-1.5 text-slate-400 text-xs select-none">🔗</span>
                    <input
                      type="url"
                      value={{{url_val}}}
                      onChange={{(e) => {url_setter}(e.target.value)}}
                      placeholder="Careers Page URL (auto-filled from company)"
                      className="w-full min-w-0 flex-1 py-2.5 px-1 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
                    />
                    {{{url_val} && (
                      <a
                        href={{{url_val}.startsWith('http') ? {url_val} : `https://${{{url_val}}}`}}
                        target="_blank"
                        rel="noopener noreferrer"
                        title="Open Careers Page"
                        className="px-2.5 py-2 text-[11px] font-bold text-indigo-600 hover:text-indigo-800 shrink-0"
                      >
                        Open ↗
                      </a>
                    )}}
                  </div>"""

                section = section.replace(comp_tag, new_comp_tag, 1)
                section = section.replace(dom_tag, new_dom_tag, 1)
                section = section.replace(url_tag, new_url_tag, 1)
                code = code[:bh_idx] + section + code[save_btn_idx:]
                print("Upgraded Company Board: Domain dropdown + Auto-Careers URL from Company Name!")

# 3. Safety sweep: ensure no other Domain or URL field anywhere in page.tsx uses CompanySearchDropdown
def fix_stray_company_dropdowns(src: str) -> str:
    def repl(m: re.Match) -> str:
        tag = m.group(0)
        low = tag.lower()
        vm = re.search(r"value=\{([^}]+)\}", tag)
        cm = re.search(r"onChange=\{\(val\)\s*=>\s*([^}]+)\}", tag)
        if not vm or not cm:
            return tag
        v_expr = vm.group(1).strip()
        c_expr = cm.group(1).strip()
        if "domain" in low or "sector" in low or "industry" in low:
            return f'<DomainSearchDropdown value={{{v_expr}}} onChange={{(val) => {c_expr}}} placeholder="Select or type domain..." />'
        if "url" in low or "career" in low or "link" in low:
            e_body = c_expr.replace("val", "e.target.value")
            return f'<input type="url" value={{{v_expr}}} onChange={{(e) => {e_body}}} placeholder="Careers Page URL (auto-filled from company)" className="w-full px-3 py-2.5 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:border-indigo-500" />'
        return tag

    return re.sub(r"<CompanySearchDropdown\s+[^>]*?/>", repl, src, flags=re.DOTALL)

code = fix_stray_company_dropdowns(code)

# 4. Upgrade Target Role inputs across the app (Find Referrals & Draft Outreach, Interview Calendar, AI Interview Prep, etc.)
def upgrade_role_inputs(src: str) -> tuple[str, int]:
    out = []
    pos = 0
    count = 0
    n = len(src)
    while pos < n:
        lt = src.find("<input", pos)
        if lt == -1:
            out.append(src[pos:])
            break
        if lt + 6 < n and src[lt + 6] not in (" ", "\n", "\r", "\t", "/"):
            out.append(src[pos : lt + 6])
            pos = lt + 6
            continue

        i = lt + 6
        b_depth = 0
        q_char = None
        end_tag = -1
        while i < n:
            ch = src[i]
            if q_char:
                if ch == "\\":
                    i += 2
                    continue
                if ch == q_char:
                    q_char = None
            else:
                if ch in ("'", '"', "`"):
                    q_char = ch
                elif ch == "{":
                    b_depth += 1
                elif ch == "}":
                    b_depth -= 1
                elif b_depth == 0 and ch == "/" and i + 1 < n and src[i + 1] == ">":
                    end_tag = i + 2
                    break
            i += 1

        if end_tag == -1:
            out.append(src[pos : lt + 6])
            pos = lt + 6
            continue

        tag = src[lt:end_tag]
        val_m = re.search(r"\bvalue=\{([^}]+)\}", tag)
        chg_m = re.search(r"\bonChange=\{\(([^)]+)\)\s*=>\s*([^}]+)\}", tag)
        ph_m = re.search(r'\bplaceholder=(?:"([^"]+)"|\'([^\']+)\')', tag)

        val_expr = val_m.group(1).strip() if val_m else ""
        ph_text = (ph_m.group(1) or ph_m.group(2) or "") if ph_m else ""

        is_role_field = (
            val_expr not in ("", "search", "dropdownSearch", "alertSearchFilter", "croSearchQuery")
            and ("role" in val_expr.lower() or "target role" in ph_text.lower() or "role (e.g." in ph_text.lower())
            and "personinput" not in val_expr.lower()
        )

        if is_role_field and val_m and chg_m:
            param = chg_m.group(1).strip()
            body = chg_m.group(2).strip().replace(f"{param}.target.value", "val")
            safe_ph = ph_text.replace('"', "'") or "Target Role (e.g. Clinical SAS Programmer)"
            out.append(src[pos:lt])
            out.append(
                f'<RoleSearchDropdown value={{{val_expr}}} onChange={{(val) => {body}}} placeholder="{safe_ph}" />'
            )
            pos = end_tag
            count += 1
        else:
            out.append(src[pos:end_tag])
            pos = end_tag

    return "".join(out), count

code, role_upgraded = upgrade_role_inputs(code)
print(f"Upgraded {role_upgraded} Target Role input(s) to RoleSearchDropdown with quick suggestions!")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(code, encoding="utf-8")
print("SUCCESS: Domain dropdown, auto-filled Careers URL, and Target Role dropdown/suggestions installed!")
