import re
import shutil
from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.dynamic_dropdowns.bak"))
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


# 1. Replace CompanySearchDropdown, DomainSearchDropdown, RoleSearchDropdown & add LocationSearchDropdown
#    with dynamic reset-on-reopen behavior (full list opens every time; picking another clears previous selection)
csd_start = code.find("interface CompanySearchDropdownProps")
export_fn_idx = code.find("export default function ")
if csd_start == -1 or export_fn_idx == -1:
    raise RuntimeError("Could not locate dropdown component section in frontend/app/page.tsx")

upgraded_dropdown_components = r"""interface CompanySearchDropdownProps {
  value: string;
  onChange: (val: string) => void;
  onSelectCompany?: (companyName: string) => void;
  placeholder?: string;
  allowAllOption?: boolean;
  allLabel?: string;
  selectedCompanies?: string[];
  multiAddMode?: boolean;
  extraOptions?: string[];
  alertCountsByCompany?: Record<string, number>;
}

function CompanySearchDropdown({
  value,
  onChange,
  onSelectCompany,
  placeholder = 'Type or select any worldwide CRO...',
  allowAllOption = false,
  allLabel = 'All Companies',
  selectedCompanies = [],
  multiAddMode = false,
  extraOptions = [],
  alertCountsByCompany,
}: CompanySearchDropdownProps) {
  const [open, setOpen] = useState(false);
  const [dropdownSearch, setDropdownSearch] = useState('');
  const [isTypingMain, setIsTypingMain] = useState(false);
  const [regionTab, setRegionTab] = useState<string>('All World');
  const wrapperRef = useRef<HTMLDivElement | null>(null);
  const innerInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    const handleOutside = (e: MouseEvent) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
      }
    };
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, []);

  const mergedDirectory: WorldwideCroItem[] = [...WORLDWIDE_CRO_DIRECTORY];
  const knownLower = new Set(mergedDirectory.map((c) => c.name.toLowerCase()));
  for (const extra of extraOptions) {
    const clean = (extra || '').trim();
    if (clean && !knownLower.has(clean.toLowerCase())) {
      knownLower.add(clean.toLowerCase());
      mergedDirectory.push({
        name: clean,
        category: 'Active Alert Company',
        regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'],
        locations: ['Global'],
        focus: 'Clinical SAS / Biometrics',
        careersUrl: '#',
      });
    }
  }

  // Only filter by main input while actively typing; opening dropdown always shows full dynamic list
  const activeQuery = (
    dropdownSearch || (isTypingMain && value !== 'ALL' ? value : '')
  ).trim().toLowerCase();

  const exactMatch =
    value && value !== 'ALL'
      ? mergedDirectory.find((c) => c.name.toLowerCase() === value.trim().toLowerCase())
      : undefined;
  const prefixOrPartialMatch =
    !exactMatch && value && value !== 'ALL' && value.trim().length >= 2
      ? mergedDirectory.find((c) => c.name.toLowerCase().includes(value.trim().toLowerCase()))
      : undefined;

  const filteredList = mergedDirectory.filter((item) => {
    const matchesRegion =
      regionTab === 'All World' || item.regions.includes(regionTab);
    const matchesQuery =
      !activeQuery ||
      item.name.toLowerCase().includes(activeQuery) ||
      item.category.toLowerCase().includes(activeQuery) ||
      item.locations.some((l) => l.toLowerCase().includes(activeQuery)) ||
      item.focus.toLowerCase().includes(activeQuery);
    return matchesRegion && matchesQuery;
  });

  const selectedLower = new Set(selectedCompanies.map((s) => s.toLowerCase()));

  const handlePick = (name: string) => {
    setDropdownSearch('');
    setIsTypingMain(false);
    if (onSelectCompany) {
      onSelectCompany(name);
    }
    if (multiAddMode) {
      onChange('');
    } else {
      // Clear previous selection and replace with newly picked item
      onChange(name);
      setOpen(false);
    }
  };

  const handleClear = () => {
    setDropdownSearch('');
    setIsTypingMain(false);
    onChange(allowAllOption ? 'ALL' : '');
  };

  return (
    <div ref={wrapperRef} className="relative w-full max-w-full min-w-0">
      <div className="flex items-center w-full max-w-full min-w-0 rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500 transition-all shadow-2xs">
        <span className="pl-3 pr-1.5 text-slate-400 text-xs select-none">🔍</span>
        <input
          type="text"
          value={value === 'ALL' ? '' : value}
          onFocus={() => {
            setIsTypingMain(false);
            setDropdownSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setDropdownSearch('');
            onChange(e.target.value);
            if (!open) setOpen(true);
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault();
              if (exactMatch) {
                handlePick(exactMatch.name);
              } else if (prefixOrPartialMatch && filteredList.length === 1) {
                handlePick(prefixOrPartialMatch.name);
              } else if (value.trim() && value !== 'ALL') {
                handlePick(value.trim());
              }
            }
          }}
          placeholder={allowAllOption && value === 'ALL' ? allLabel : placeholder}
          className="w-full min-w-0 flex-1 py-2.5 px-1.5 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && value !== 'ALL' && (
          <button
            type="button"
            onClick={handleClear}
            title="Clear selection"
            className="px-2 text-slate-400 hover:text-rose-600 text-sm font-bold"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            const next = !open;
            setIsTypingMain(false);
            setDropdownSearch('');
            setOpen(next);
            if (next) {
              setTimeout(() => innerInputRef.current?.focus(), 40);
            }
          }}
          aria-label="Toggle worldwide CRO dropdown"
          className="px-3 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 hover:text-indigo-700 rounded-r-xl text-xs font-bold shrink-0 transition-colors"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {/* LIVE TYPING MATCH STATUS PILL */}
      {value && value !== 'ALL' && value.trim().length > 0 && (
        <div className="mt-1 flex flex-wrap items-center justify-between gap-1 text-[11px]">
          {exactMatch ? (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
              ✓ Matched CRO: <strong>{exactMatch.name}</strong> ({exactMatch.category})
            </span>
          ) : prefixOrPartialMatch ? (
            <button
              type="button"
              onClick={() => handlePick(prefixOrPartialMatch.name)}
              className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 font-semibold hover:bg-indigo-100"
            >
              ↳ Closest CRO match: <strong>{prefixOrPartialMatch.name}</strong> (Click to select)
            </button>
          ) : (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200 font-medium">
              Custom company: &ldquo;{value.trim()}&rdquo;
            </span>
          )}
        </div>
      )}

      {/* SEARCHABLE WORLDWIDE CRO DROPDOWN PANEL */}
      {open && (
        <div className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden max-w-full">
          {!multiAddMode && value && value !== 'ALL' && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">
                Selected: <strong>{value}</strong> (pick another below to replace)
              </span>
              <button
                type="button"
                onClick={() => {
                  handleClear();
                  innerInputRef.current?.focus();
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}

          <div className="p-2.5 bg-slate-50 border-b border-slate-200 space-y-2">
            <input
              ref={innerInputRef}
              type="text"
              value={dropdownSearch}
              onChange={(e) => setDropdownSearch(e.target.value)}
              placeholder={`Search ${mergedDirectory.length} worldwide CROs by name, country, or skill...`}
              className="w-full px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
            />
            <div className="flex flex-wrap gap-1">
              {['All World', 'India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'].map((reg) => (
                <button
                  key={reg}
                  type="button"
                  onClick={() => setRegionTab(reg)}
                  className={`px-2 py-0.5 rounded-full text-[10px] font-bold border transition-colors ${
                    regionTab === reg
                      ? 'bg-indigo-600 text-white border-indigo-600'
                      : 'bg-white text-slate-600 border-slate-200 hover:bg-indigo-50'
                  }`}
                >
                  {reg}
                </button>
              ))}
            </div>
          </div>

          <div className="max-h-60 overflow-y-auto divide-y divide-slate-100">
            {allowAllOption && (
              <button
                type="button"
                onClick={() => handlePick('ALL')}
                className="w-full text-left px-3.5 py-2 text-xs font-bold text-indigo-700 bg-indigo-50/40 hover:bg-indigo-50 flex items-center justify-between"
              >
                <span>{allLabel}</span>
                {value === 'ALL' && <span>✓</span>}
              </button>
            )}

            {filteredList.length === 0 ? (
              <div className="p-3 text-xs text-slate-500 text-center space-y-1.5">
                <p>No listed CRO matched &ldquo;{activeQuery}&rdquo; in {regionTab}.</p>
                {activeQuery && (
                  <button
                    type="button"
                    onClick={() => handlePick((dropdownSearch || value).trim())}
                    className="px-3 py-1 rounded-lg bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700"
                  >
                    + Use &ldquo;{(dropdownSearch || value).trim()}&rdquo;
                  </button>
                )}
              </div>
            ) : (
              filteredList.map((cro) => {
                const isAlreadySelected =
                  selectedLower.has(cro.name.toLowerCase()) ||
                  (!multiAddMode && value.toLowerCase() === cro.name.toLowerCase());
                return (
                  <button
                    key={cro.name}
                    type="button"
                    onClick={() => handlePick(cro.name)}
                    className={`w-full text-left px-3.5 py-2 hover:bg-indigo-50/70 transition-colors flex items-start justify-between gap-2 ${
                      isAlreadySelected ? 'bg-emerald-50/40' : ''
                    }`}
                  >
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        <span className="text-xs font-bold text-slate-900">{cro.name}</span>
                        <span className="text-[10px] font-semibold px-1.5 py-0.2 rounded bg-slate-100 text-slate-600">
                          {cro.category}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500 truncate mt-0.5">
                        {cro.locations.slice(0, 4).join(' • ')}
                      </p>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      {alertCountsByCompany && (() => {
                        const baseKey = cro.name.toLowerCase().split('(')[0].replace(/\bplc\b|\bdrug development\b|\blife sciences\b/g, '').trim();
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
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </div>
      )}
    </div>
  );
}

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
  { title: 'Statistical Programmer I', tag: 'Entry / Mid' },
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

const WORLDWIDE_LOCATION_OPTIONS: Array<{ name: string; badge: string }> = [
  { name: 'Chennai', badge: 'India Hub' },
  { name: 'Thiruvananthapuram', badge: 'India Hub' },
  { name: 'Bengaluru', badge: 'India Hub' },
  { name: 'Hyderabad', badge: 'India Hub' },
  { name: 'Mumbai / Pune / NCR', badge: 'India Hub' },
  { name: 'Pan India / Hybrid', badge: 'India' },
  { name: 'Global / Overseas Remote', badge: 'Remote' },
  { name: 'Overseas / Relocation', badge: 'Relocation' },
  { name: 'USA (Remote / Relocation)', badge: 'North America' },
  { name: 'UK & Ireland (Remote / Relocation)', badge: 'Europe' },
  { name: 'Europe / Switzerland / Germany', badge: 'Europe' },
  { name: 'Canada (Remote / Relocation)', badge: 'North America' },
  { name: 'Australia & APAC', badge: 'APAC' },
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
  const [isTypingMain, setIsTypingMain] = useState(false);
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || (isTypingMain ? value : '')).trim().toLowerCase();
  const filtered = CLINICAL_DOMAIN_OPTIONS.filter(
    (d) => !q || d.name.toLowerCase().includes(q) || d.desc.toLowerCase().includes(q)
  );

  return (
    <div ref={boxRef} className="relative w-full min-w-0">
      <div className="flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
        <input
          type="text"
          value={value}
          onFocus={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setSearch('');
            onChange(e.target.value);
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
              setIsTypingMain(false);
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen((prev) => !prev);
          }}
          aria-label="Toggle domain dropdown"
          className="px-2.5 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {open && (
        <div className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
          {value && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">Selected: <strong>{value}</strong></span>
              <button
                type="button"
                onClick={() => {
                  onChange('');
                  setSearch('');
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}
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
                  setIsTypingMain(false);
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
  placeholder = 'Job Title / Target Role (e.g. Clinical SAS Programmer)',
  showQuickChips = true,
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
  showQuickChips?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [isTypingMain, setIsTypingMain] = useState(false);
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || (isTypingMain ? value : '')).trim().toLowerCase();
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
          onFocus={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setSearch('');
            onChange(e.target.value);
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
              setIsTypingMain(false);
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen((prev) => !prev);
          }}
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
            'Statistical Programmer I',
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
                  setSearch('');
                  setIsTypingMain(false);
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
          {value && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">Selected: <strong>{value}</strong></span>
              <button
                type="button"
                onClick={() => {
                  onChange('');
                  setSearch('');
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}
          <div className="p-2 bg-slate-50 border-b border-slate-200">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search Clinical SAS & Biometrics job titles..."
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
                  setIsTypingMain(false);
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

function LocationSearchDropdown({
  value,
  onChange,
  placeholder = 'Select or type location (e.g. Chennai / Remote)...',
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [isTypingMain, setIsTypingMain] = useState(false);
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || (isTypingMain ? value : '')).trim().toLowerCase();
  const filtered = WORLDWIDE_LOCATION_OPTIONS.filter(
    (loc) => !q || loc.name.toLowerCase().includes(q) || loc.badge.toLowerCase().includes(q)
  );

  return (
    <div ref={boxRef} className="relative w-full min-w-0">
      <div className="flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
        <span className="pl-3 pr-1 text-slate-400 text-xs select-none">📍</span>
        <input
          type="text"
          value={value}
          onFocus={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setSearch('');
            onChange(e.target.value);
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
              setIsTypingMain(false);
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen((prev) => !prev);
          }}
          aria-label="Toggle location dropdown"
          className="px-3 py-2.5 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {open && (
        <div className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
          {value && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">Selected: <strong>{value}</strong></span>
              <button
                type="button"
                onClick={() => {
                  onChange('');
                  setSearch('');
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}
          <div className="p-2 bg-slate-50 border-b border-slate-200">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search Indian hubs, Global Remote, or Relocation..."
              className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div className="max-h-56 overflow-y-auto divide-y divide-slate-100">
            {filtered.map((locItem) => (
              <button
                key={locItem.name}
                type="button"
                onClick={() => {
                  onChange(locItem.name);
                  setSearch('');
                  setIsTypingMain(false);
                  setOpen(false);
                }}
                className="w-full text-left px-3 py-2 hover:bg-indigo-50/70 transition-colors flex items-center justify-between gap-2"
              >
                <span className="text-xs font-bold text-slate-900">{locItem.name}</span>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700">
                  {locItem.badge}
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

code = code[:csd_start] + upgraded_dropdown_components + code[export_fn_idx:]

# 2. Scan the component body (after `export default function`) and upgrade every remaining
#    Job Title / Target Role input -> RoleSearchDropdown
#    and every Location input -> LocationSearchDropdown (including Analyze & Tailor Resume!)
body_start = code.find("export default function ")
head_part = code[:body_start]
body_part = code[body_start:]

def upgrade_role_and_location_inputs(src: str) -> tuple[str, int, int]:
    out = []
    pos = 0
    role_cnt = 0
    loc_cnt = 0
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
        low_tag = tag.lower()

        # Skip non-text inputs (file, url, date, time, number, checkbox, etc.)
        type_m = re.search(r'\btype=(?:"([^"]+)"|\'([^\']+)\')', low_tag)
        inp_type = (type_m.group(1) or type_m.group(2) or "text") if type_m else "text"
        if inp_type not in ("text", "search"):
            out.append(src[pos:end_tag])
            pos = end_tag
            continue

        val_m = re.search(r"\bvalue=\{([^}]+)\}", tag)
        chg_m = re.search(r"\bonChange=\{\(([^)]+)\)\s*=>\s*([^}]+)\}", tag)
        ph_m = re.search(r'\bplaceholder=(?:"([^"]+)"|\'([^\']+)\')', tag)

        val_expr = val_m.group(1).strip() if val_m else ""
        ph_text = (ph_m.group(1) or ph_m.group(2) or "") if ph_m else ""
        low_ph = ph_text.lower()
        low_val = val_expr.lower()

        # Check preceding label context (within 220 chars before <input)
        context_before = src[max(0, lt - 220) : lt].lower()

        excluded_vars = {
            "",
            "search",
            "dropdownsearch",
            "alertsearchfilter",
            "crosearchquery",
            "targetcompaniesinput",
            "personinput.name",
            "personinput.reply",
        }

        if val_m and chg_m and low_val not in excluded_vars and "filter alerts by sas skill" not in low_ph and "search cro" not in low_ph:
            param = chg_m.group(1).strip()
            body = chg_m.group(2).strip().replace(f"{param}.target.value", "val")
            safe_ph = ph_text.replace('"', "'")

            is_role = (
                "title" in low_val
                or "role" in low_val
                or "statistical programmer" in low_ph
                or "clinical sas" in low_ph
                or "job title" in context_before
                or "target role" in context_before
            ) and "personinput" not in low_val

            is_loc = (
                "location" in low_val
                or "city" in low_val
                or "chennai" in low_ph
                or "bengaluru" in low_ph
                or "location" in context_before
            )

            if is_role:
                out.append(src[pos:lt])
                out.append(
                    f'<RoleSearchDropdown value={{{val_expr}}} onChange={{(val) => {body}}} placeholder="{safe_ph or "Job Title (e.g. Statistical Programmer I)"}" />'
                )
                pos = end_tag
                role_cnt += 1
                continue

            if is_loc:
                out.append(src[pos:lt])
                out.append(
                    f'<LocationSearchDropdown value={{{val_expr}}} onChange={{(val) => {body}}} placeholder="{safe_ph or "e.g. Chennai / Bengaluru / Remote"}" />'
                )
                pos = end_tag
                loc_cnt += 1
                continue

        out.append(src[pos:end_tag])
        pos = end_tag

    return "".join(out), role_cnt, loc_cnt

body_part, n_roles, n_locs = upgrade_role_and_location_inputs(body_part)
code = head_part + body_part
print(f"Upgraded {n_roles} Job Title/Role input(s) and {n_locs} Location input(s) to dynamic searchable dropdowns!")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(code, encoding="utf-8")
print("SUCCESS: Dynamic reset-on-reopen dropdowns applied across Job Title, Company, Domain, and Location!")
