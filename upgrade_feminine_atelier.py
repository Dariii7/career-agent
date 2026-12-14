import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.atelier.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.atelier.bak"))

# ==============================================================================
# 1. GENERATE BESPOKE EDITORIAL SVG ARTWORK IN FRONTEND/PUBLIC/IMAGES/
# ==============================================================================
zehra_crest_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" fill="none">
  <defs>
    <linearGradient id="zsCrestGrad" x1="12" y1="10" x2="108" y2="110" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#f472b6"/>
      <stop offset="52%" stop-color="#a855f7"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
    <linearGradient id="zsPetalGrad" x1="20" y1="20" x2="100" y2="100" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fbcfe8" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ddd6fe" stop-opacity="0.20"/>
    </linearGradient>
  </defs>
  <circle cx="60" cy="60" r="54" fill="url(#zsPetalGrad)" stroke="url(#zsCrestGrad)" stroke-width="2.5"/>
  <circle cx="60" cy="60" r="46" stroke="url(#zsCrestGrad)" stroke-width="1" stroke-dasharray="3 3" opacity="0.75"/>
  <!-- Left & Right Botanical Laurels -->
  <path d="M27 78C20 67 20 51 28 39" stroke="url(#zsCrestGrad)" stroke-width="2" stroke-linecap="round"/>
  <path d="M23 68C17 65 16 59 21 56C25 59 25 65 23 68Z" fill="#f472b6" opacity="0.85"/>
  <path d="M22 54C17 50 17 44 22 42C26 45 25 51 22 54Z" fill="#c084fc" opacity="0.85"/>
  <path d="M93 78C100 67 100 51 92 39" stroke="url(#zsCrestGrad)" stroke-width="2" stroke-linecap="round"/>
  <path d="M97 68C103 65 104 59 99 56C95 59 95 65 97 68Z" fill="#f472b6" opacity="0.85"/>
  <path d="M98 54C103 50 103 44 98 42C94 45 95 51 98 54Z" fill="#c084fc" opacity="0.85"/>
  <!-- Crown Sparkle -->
  <path d="M60 15L62.3 21.7L69 24L62.3 26.3L60 33L57.7 26.3L51 24L57.7 21.7L60 15Z" fill="#f59e0b"/>
  <!-- Editorial Serif Z -->
  <path d="M43 42H77L44 79H78" stroke="url(#zsCrestGrad)" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="60" cy="96" r="2.5" fill="#ec4899"/>
</svg>
"""
(public_images_dir / "zehra-crest.svg").write_text(zehra_crest_svg, encoding="utf-8")

interview_hero_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 260" fill="none">
  <defs>
    <linearGradient id="bgAura" x1="20" y1="15" x2="400" y2="245" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#f472b6" stop-opacity="0.22"/>
      <stop offset="50%" stop-color="#c084fc" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#fbbf24" stop-opacity="0.18"/>
    </linearGradient>
    <linearGradient id="roseGold" x1="60" y1="30" x2="350" y2="220" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ec4899"/>
      <stop offset="55%" stop-color="#9333ea"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
    <linearGradient id="cardFill" x1="100" y1="45" x2="320" y2="215" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="#fdf2f8" stop-opacity="0.86"/>
    </linearGradient>
  </defs>

  <!-- Soft Botanical Halo -->
  <ellipse cx="210" cy="132" rx="178" ry="104" fill="url(#bgAura)"/>
  <circle cx="92" cy="70" r="34" fill="#f9a8d4" opacity="0.24"/>
  <circle cx="334" cy="184" r="42" fill="#ddd6fe" opacity="0.26"/>

  <!-- Botanical Leaves Left -->
  <path d="M78 198C56 170 55 128 74 96" stroke="url(#roseGold)" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M68 172C48 166 44 148 58 140C70 148 72 162 68 172Z" fill="#f472b6" opacity="0.65"/>
  <path d="M64 138C46 130 44 112 58 106C68 114 68 128 64 138Z" fill="#c084fc" opacity="0.65"/>
  <path d="M72 108C58 98 60 82 72 78C80 86 78 100 72 108Z" fill="#fbbf24" opacity="0.65"/>

  <!-- Botanical Leaves Right -->
  <path d="M342 196C364 166 364 124 344 92" stroke="url(#roseGold)" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M352 170C372 164 376 146 362 138C350 146 348 160 352 170Z" fill="#f472b6" opacity="0.65"/>
  <path d="M356 136C374 128 376 110 362 104C352 112 352 126 356 136Z" fill="#c084fc" opacity="0.65"/>

  <!-- Central Luxury Calendar Card -->
  <rect x="108" y="44" width="204" height="168" rx="24" fill="url(#cardFill)" stroke="url(#roseGold)" stroke-width="2.5"/>
  <path d="M108 68C108 54.7452 118.745 44 132 44H288C301.255 44 312 54.7452 312 68V84H108V68Z" fill="url(#roseGold)"/>

  <!-- Calendar Binding Rings -->
  <rect x="148" y="34" width="8" height="20" rx="4" fill="#fde68a" stroke="#be185d" stroke-width="1.5"/>
  <rect x="206" y="34" width="8" height="20" rx="4" fill="#fde68a" stroke="#be185d" stroke-width="1.5"/>
  <rect x="264" y="34" width="8" height="20" rx="4" fill="#fde68a" stroke="#be185d" stroke-width="1.5"/>

  <!-- Calendar Grid Cells -->
  <rect x="130" y="102" width="32" height="24" rx="7" fill="#fce7f3"/>
  <rect x="172" y="102" width="32" height="24" rx="7" fill="#f3e8ff"/>
  <rect x="214" y="102" width="32" height="24" rx="7" fill="url(#roseGold)"/>
  <circle cx="230" cy="114" r="4" fill="#ffffff"/>
  <rect x="256" y="102" width="32" height="24" rx="7" fill="#fef3c7"/>

  <rect x="130" y="136" width="32" height="24" rx="7" fill="#f3e8ff"/>
  <rect x="172" y="136" width="32" height="24" rx="7" fill="#fce7f3"/>
  <rect x="214" y="136" width="32" height="24" rx="7" fill="#fce7f3"/>
  <rect x="256" y="136" width="32" height="24" rx="7" fill="#f3e8ff"/>

  <!-- Elegant Floating Offer / Confidence Badge -->
  <rect x="132" y="172" width="156" height="24" rx="12" fill="#fdf2f8" stroke="#f472b6" stroke-width="1.4"/>
  <circle cx="148" cy="184" r="5" fill="#ec4899"/>
  <rect x="160" y="181" width="76" height="6" rx="3" fill="#9d174d" opacity="0.75"/>
  <rect x="244" y="181" width="30" height="6" rx="3" fill="#d97706" opacity="0.8"/>

  <!-- Four-Point Champagne & Rose Sparkles -->
  <path d="M98 44L100.5 51.5L108 54L100.5 56.5L98 64L95.5 56.5L88 54L95.5 51.5L98 44Z" fill="#f59e0b"/>
  <path d="M328 52L330 58L336 60L330 62L328 68L326 62L320 60L326 58L328 52Z" fill="#ec4899"/>
  <path d="M318 206L319.8 211.2L325 213L319.8 214.8L318 220L316.2 214.8L311 213L316.2 211.2L318 206Z" fill="#a855f7"/>
</svg>
"""
(public_images_dir / "interview-atelier-hero.svg").write_text(interview_hero_svg, encoding="utf-8")

# ==============================================================================
# 2. ADD EDITORIAL CLASSY STYLES TO FRONTEND/APP/GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
editorial_marker = "/* === ZEHRA STUDIO EDITORIAL & ATELIER FLOURISHES === */"
if editorial_marker in css_code:
    css_code = css_code.split(editorial_marker)[0].rstrip()

editorial_css = r"""

/* === ZEHRA STUDIO EDITORIAL & ATELIER FLOURISHES === */
.zs-editorial-divider {
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(236, 72, 153, 0.38) 30%,
    rgba(245, 158, 11, 0.38) 70%,
    transparent 100%
  );
}

.zs-rose-gold-ring {
  box-shadow: 0 0 0 1px rgba(236, 72, 153, 0.28), 0 10px 28px -10px rgba(190, 24, 93, 0.25);
}

.zs-atelier-ribbon {
  position: relative;
  overflow: hidden;
}

.zs-atelier-ribbon::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background: linear-gradient(180deg, #ec4899 0%, #a855f7 55%, #f59e0b 100%);
}

@keyframes zsFloatSlow {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-4px); }
}

.zs-float-slow {
  animation: zsFloatSlow 5s ease-in-out infinite;
}
"""
globals_file.write_text(css_code + editorial_css, encoding="utf-8")

# ==============================================================================
# 3. UPGRADE FRONTEND/APP/PAGE.TSX (CREST LOGO + FEMININE INTERVIEW CALENDAR)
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


code = page_file.read_text(encoding="utf-8")

# 3a. Inject <ZehraCrestLogo /> component right before `export default function`
if "function ZehraCrestLogo" not in code:
    export_match = re.search(r"export\s+default\s+function\s+", code)
    if not export_match:
        raise RuntimeError("Could not find 'export default function' in frontend/app/page.tsx")

    crest_component_code = r"""
function ZehraCrestLogo({ size = 44 }: { size?: number }) {
  return (
    <div
      style={{ width: size, height: size }}
      className="relative shrink-0 rounded-2xl p-0.5 bg-gradient-to-br from-pink-400 via-purple-500 to-amber-400 shadow-md shadow-pink-500/20 flex items-center justify-center"
    >
      <div className="w-full h-full rounded-[14px] bg-white/95 dark:bg-[#171224] flex items-center justify-center overflow-hidden">
        <img
          src="/images/zehra-crest.svg"
          alt="Zehra Studio Crest"
          width={size - 4}
          height={size - 4}
          className="w-full h-full object-contain"
        />
      </div>
    </div>
  );
}

"""
    code = code[: export_match.start()] + crest_component_code + code[export_match.start() :]

# 3b. Upgrade Sidebar Brand Badge to use <ZehraCrestLogo /> + editorial subtitle
sidebar_logo_re = re.compile(
    r'<div[^>]*>\s*Z\s*</div>\s*<div[^>]*>\s*<div[^>]*>\s*Zehra Studio\s*</div>',
    re.DOTALL,
)
if sidebar_logo_re.search(code):
    code = sidebar_logo_re.sub(
        r"""<ZehraCrestLogo size={44} />
          <div className="min-w-0">
            <div className="font-zehra-display text-base font-extrabold tracking-tight bg-gradient-to-r from-pink-600 via-purple-600 to-amber-600 bg-clip-text text-transparent">
              Zehra Studio
            </div>
            <div className="text-[10px] font-semibold tracking-wider uppercase text-pink-500/90">
              Biometrics Atelier
            </div>""",
        code,
        count=1,
    )
    print("Upgraded sidebar brand header with custom ZehraCrestLogo!")

# 3c. Add ZehraCrestLogo & subtle illustration accent to the Top Welcome Banner
banner_h1_anchor = '<h1 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight">'
if banner_h1_anchor in code and "ZehraCrestLogo size={54}" not in code:
    code = code.replace(
        banner_h1_anchor,
        '<div className="flex items-center gap-3.5 pt-1"><ZehraCrestLogo size={54} /><div><h1 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight">',
        1,
    )
    # Close the flex wrapper right after the subtitle paragraph in the banner
    reloc_p_end = "international relocation.\n              </p>"
    if reloc_p_end in code:
        code = code.replace(reloc_p_end, reloc_p_end + "</div></div>", 1)

# 3d. Add Sidebar "Studio Momentum" mini-card right above the Midnight Dark / Rose Light toggle
theme_btn_anchor = "onClick={toggleZehraTheme}"
idx_theme_btn = code.find(theme_btn_anchor)
if idx_theme_btn != -1 and "Studio Momentum" not in code:
    open_theme_btn = code.rfind("<button", 0, idx_theme_btn)
    if open_theme_btn != -1:
        momentum_card_jsx = r"""<div className="mb-3 p-3 rounded-2xl border border-pink-200/60 bg-gradient-to-br from-pink-500/10 via-purple-500/10 to-amber-500/10 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-extrabold uppercase tracking-wider text-pink-600">
                ✨ Studio Momentum
              </span>
              <span className="font-zehra-mono text-[11px] font-bold text-purple-600">
                {applications.length} Active
              </span>
            </div>
            <div className="zs-editorial-divider" />
            <div className="flex items-center justify-between text-[11px] text-slate-600">
              <span>Target CROs</span>
              <strong className="font-zehra-mono">
                {(targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean).length}
              </strong>
            </div>
          </div>

          """
        code = code[:open_theme_btn] + momentum_card_jsx + code[open_theme_btn:]

# 3e. Add Interactive Interview Atelier States (Checklist, Mini-Calendar Selected Date, Affirmation Index)
if "atelierSelectedDate" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if active_tab_line:
        atelier_states = r"""  const [atelierSelectedDate, setAtelierSelectedDate] = useState<string>('');
  const [atelierMonthOffset, setAtelierMonthOffset] = useState<number>(0);
  const [atelierAffirmationIdx, setAtelierAffirmationIdx] = useState<number>(0);
  const [atelierPrepChecks, setAtelierPrepChecks] = useState<Record<string, boolean>>({
    cdisc: true,
    resume: true,
    lighting: false,
    questions: false,
  });

  const ATELIER_AFFIRMATIONS = [
    'Your Clinical SAS, CDISC SDTM/ADaM & TLF validation mastery speaks for itself ✨',
    'Poised, prepared, and analytical — every conversation is a step toward your ideal biometrics team 🌸',
    'Walk through your PROC SQL & SAS Macro problem-solving with calm confidence 💜',
    'Great biostatistics teams value clarity, precision, and warmth — you bring all three ✨',
  ];
"""
        pos = active_tab_line.end()
        code = code[:pos] + atelier_states + code[pos:]

# 3f. Locate the Interview Calendar Tab Panel and Enhance it with:
#     - Illustrated Feminine Atelier Hero Banner (using /images/interview-atelier-hero.svg)
#     - Interactive Visual Monthly Mini-Calendar
#     - Pre-Interview Elegance & SAS Readiness Checklist
#     - Illustrated Empty State when no interviews match
tab_panels = list(re.finditer(r"\{\s*activeTab\s*===\s*['\"]([a-zA-Z0-9_-]+)['\"]\s*&&\s*\(", code))
calendar_panel = None
for m in tab_panels:
    tab_key = m.group(1)
    snippet = code[m.start() : m.start() + 3500]
    if "Interview Calendar" in snippet or "Schedule Interview" in snippet or "interviews" in snippet.lower():
        calendar_panel = m
        break

if calendar_panel and "INTERVIEW ATELIER HERO" not in code:
    after_cal_open = code[calendar_panel.end() :]
    first_gt = after_cal_open.find(">")
    if first_gt != -1:
        insert_cal_pos = calendar_panel.end() + first_gt + 1

        interview_atelier_jsx = r"""
            {/* INTERVIEW ATELIER HERO + VISUAL MINI-CALENDAR + READINESS CHECKLIST */}
            {(() => {
              const safeInterviews: any[] = Array.isArray(interviews) ? interviews : [];
              const nowRef = new Date();
              const viewDate = new Date(nowRef.getFullYear(), nowRef.getMonth() + atelierMonthOffset, 1);
              const yearNum = viewDate.getFullYear();
              const monthNum = viewDate.getMonth();
              const monthLabel = viewDate.toLocaleString('en-US', { month: 'long', year: 'numeric' });
              const firstWeekday = new Date(yearNum, monthNum, 1).getDay();
              const daysInMonth = new Date(yearNum, monthNum + 1, 0).getDate();

              const interviewDatesSet = new Set(
                safeInterviews
                  .map((iv: any) => (iv.interview_date || iv.date || '').slice(0, 10))
                  .filter(Boolean)
              );

              const upcomingSorted = [...safeInterviews]
                .filter((iv: any) => (iv.status || 'scheduled').toLowerCase() !== 'completed')
                .sort((a: any, b: any) =>
                  String(a.interview_date || a.date || '').localeCompare(String(b.interview_date || b.date || ''))
                );
              const nextSession = upcomingSorted[0];

              const checklistItems = [
                { id: 'cdisc', label: 'Review CDISC SDTM / ADaM & SAS Macro examples' },
                { id: 'resume', label: 'Keep tailored Clinical SAS PDF resume open' },
                { id: 'lighting', label: 'Test camera framing, soft lighting & audio' },
                { id: 'questions', label: 'Prepare 2 thoughtful questions for Biometrics lead' },
              ];
              const completedChecks = checklistItems.filter((c) => atelierPrepChecks[c.id]).length;

              return (
                <div className="space-y-5 mb-6">
                  {/* 1. Feminine Illustrated Atelier Hero Card */}
                  <div
                    style={{
                      background:
                        zehraTheme === 'dark'
                          ? 'linear-gradient(125deg, #241335 0%, #371642 52%, #1d1936 100%)'
                          : 'linear-gradient(125deg, #fff0f7 0%, #f7f0ff 52%, #fffbeb 100%)',
                    }}
                    className="rounded-3xl border border-pink-200/80 p-5 md:p-6 shadow-sm grid grid-cols-1 lg:grid-cols-12 gap-5 items-center"
                  >
                    <div className="lg:col-span-7 space-y-3">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-gradient-to-r from-pink-500 via-purple-500 to-amber-500 text-white text-[11px] font-bold shadow-xs">
                          🌸 Zehra&apos;s Interview Atelier
                        </span>
                        <span className="font-zehra-mono text-[11px] font-bold px-3 py-1 rounded-full bg-white/85 border border-pink-200 text-pink-700">
                          {safeInterviews.length} Scheduled
                        </span>
                      </div>

                      <h2 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight">
                        Poised, Prepared &amp; Ready to Shine ✨
                      </h2>

                      <p className="text-xs md:text-sm opacity-85 leading-relaxed">
                        Organize every Clinical SAS &amp; Biometrics interview round, track your pre-call elegance checklist, and jump straight into AI-tailored practice questions.
                      </p>

                      <button
                        type="button"
                        onClick={() =>
                          setAtelierAffirmationIdx((prev) => (prev + 1) % ATELIER_AFFIRMATIONS.length)
                        }
                        className="inline-flex items-center gap-2 text-left text-xs font-semibold px-3.5 py-2 rounded-2xl bg-white/85 border border-pink-200/80 text-purple-900 hover:scale-[1.01] transition-all"
                      >
                        <span>💖</span>
                        <span>{ATELIER_AFFIRMATIONS[atelierAffirmationIdx]}</span>
                      </button>

                      {nextSession && (
                        <div className="pt-1 flex flex-wrap items-center gap-2 text-xs">
                          <span className="px-3 py-1.5 rounded-xl bg-emerald-500/15 border border-emerald-400/30 text-emerald-700 font-bold">
                            Next Up: {nextSession.company_name} — {nextSession.job_title || nextSession.round_type || 'Interview'} ({nextSession.interview_date || nextSession.date} {nextSession.interview_time || nextSession.time || ''})
                          </span>
                        </div>
                      )}
                    </div>

                    <div className="lg:col-span-5 flex justify-center">
                      <div className="relative w-full max-w-[340px] rounded-2xl p-2 bg-white/60 border border-pink-200/70 zs-float-slow">
                        <img
                          src="/images/interview-atelier-hero.svg"
                          alt="Zehra Interview Calendar Atelier Illustration"
                          className="w-full h-auto rounded-xl object-contain"
                        />
                      </div>
                    </div>
                  </div>

                  {/* 2. Visual Monthly Mini-Calendar + Pre-Interview Readiness Checklist */}
                  <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
                    {/* Interactive Mini-Calendar */}
                    <div className="lg:col-span-7 rounded-2xl bg-white border border-slate-200 p-4 md:p-5">
                      <div className="flex items-center justify-between gap-2 mb-3">
                        <div>
                          <h3 className="font-zehra-display text-base font-bold">
                            📅 {monthLabel}
                          </h3>
                          <p className="text-[11px] text-slate-500">
                            Highlighted dates have interviews • Click a date to filter
                          </p>
                        </div>
                        <div className="flex items-center gap-1.5">
                          {atelierSelectedDate && (
                            <button
                              type="button"
                              onClick={() => setAtelierSelectedDate('')}
                              className="px-2.5 py-1 rounded-lg bg-pink-50 text-pink-700 border border-pink-200 text-[11px] font-bold"
                            >
                              Show All ({safeInterviews.length})
                            </button>
                          )}
                          <button
                            type="button"
                            onClick={() => setAtelierMonthOffset((m) => m - 1)}
                            className="w-8 h-8 rounded-xl border border-slate-200 bg-slate-50 hover:bg-pink-50 text-xs font-bold"
                          >
                            ‹
                          </button>
                          <button
                            type="button"
                            onClick={() => setAtelierMonthOffset((m) => m + 1)}
                            className="w-8 h-8 rounded-xl border border-slate-200 bg-slate-50 hover:bg-pink-50 text-xs font-bold"
                          >
                            ›
                          </button>
                        </div>
                      </div>

                      <div className="grid grid-cols-7 gap-1 text-center text-[10px] font-extrabold uppercase tracking-wider text-pink-600 mb-1.5">
                        {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((d) => (
                          <div key={d} className="py-1">{d}</div>
                        ))}
                      </div>

                      <div className="grid grid-cols-7 gap-1.5">
                        {Array.from({ length: firstWeekday }).map((_, emptyIdx) => (
                          <div key={`empty-${emptyIdx}`} className="h-9" />
                        ))}
                        {Array.from({ length: daysInMonth }).map((_, dayIdx) => {
                          const dayNum = dayIdx + 1;
                          const isoStr = `${yearNum}-${String(monthNum + 1).padStart(2, '0')}-${String(dayNum).padStart(2, '0')}`;
                          const hasInterview = interviewDatesSet.has(isoStr);
                          const isSelected = atelierSelectedDate === isoStr;
                          const isToday =
                            nowRef.getFullYear() === yearNum &&
                            nowRef.getMonth() === monthNum &&
                            nowRef.getDate() === dayNum;

                          return (
                            <button
                              key={isoStr}
                              type="button"
                              onClick={() =>
                                setAtelierSelectedDate((prev) => (prev === isoStr ? '' : isoStr))
                              }
                              className={`h-9 rounded-xl text-xs font-bold flex flex-col items-center justify-center relative transition-all border ${
                                isSelected
                                  ? 'bg-gradient-to-r from-pink-600 to-purple-600 text-white border-pink-600 shadow-sm'
                                  : hasInterview
                                  ? 'bg-pink-50 text-pink-800 border-pink-300 zs-rose-gold-ring'
                                  : isToday
                                  ? 'border-amber-400 bg-amber-50/60 text-slate-900'
                                  : 'border-transparent hover:bg-slate-50 text-slate-700'
                              }`}
                            >
                              <span>{dayNum}</span>
                              {hasInterview && (
                                <span
                                  className={`w-1.5 h-1.5 rounded-full mt-0.5 ${
                                    isSelected ? 'bg-amber-200' : 'bg-pink-500'
                                  }`}
                                />
                              )}
                            </button>
                          );
                        })}
                      </div>
                    </div>

                    {/* Pre-Interview Elegance & SAS Readiness Checklist */}
                    <div className="lg:col-span-5 rounded-2xl bg-white border border-slate-200 p-4 md:p-5 flex flex-col justify-between gap-3">
                      <div>
                        <div className="flex items-center justify-between gap-2 mb-1">
                          <h3 className="font-zehra-display text-base font-bold">
                            ✨ Pre-Interview Checklist
                          </h3>
                          <span className="font-zehra-mono text-xs font-bold text-pink-600">
                            {completedChecks}/{checklistItems.length}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-500 mb-3">
                          Tap each item as you prepare for your biometrics interview
                        </p>

                        <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden mb-3">
                          <div
                            style={{ width: `${(completedChecks / checklistItems.length) * 100}%` }}
                            className="h-full rounded-full bg-gradient-to-r from-pink-500 via-purple-500 to-amber-400 transition-all duration-300"
                          />
                        </div>

                        <div className="space-y-2">
                          {checklistItems.map((item) => {
                            const checked = !!atelierPrepChecks[item.id];
                            return (
                              <button
                                key={item.id}
                                type="button"
                                onClick={() =>
                                  setAtelierPrepChecks((prev) => ({
                                    ...prev,
                                    [item.id]: !prev[item.id],
                                  }))
                                }
                                className={`w-full text-left px-3 py-2 rounded-xl border text-xs font-medium flex items-center gap-2.5 transition-all ${
                                  checked
                                    ? 'bg-pink-50/80 border-pink-200 text-pink-900'
                                    : 'bg-slate-50/70 border-slate-200 text-slate-700 hover:bg-pink-50/40'
                                }`}
                              >
                                <span
                                  className={`w-4 h-4 rounded-md flex items-center justify-center text-[10px] font-bold shrink-0 ${
                                    checked
                                      ? 'bg-gradient-to-r from-pink-500 to-purple-600 text-white'
                                      : 'border border-slate-300 bg-white'
                                  }`}
                                >
                                  {checked ? '✓' : ''}
                                </span>
                                <span className={checked ? 'line-through opacity-80' : ''}>
                                  {item.label}
                                </span>
                              </button>
                            );
                          })}
                        </div>
                      </div>

                      <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-[11px]">
                        <span className="text-slate-500">Need role-specific Q&amp;A?</span>
                        <button
                          type="button"
                          onClick={() => setActiveTab('prep' as any)}
                          className="font-bold text-pink-600 hover:text-pink-800"
                        >
                          Open AI Interview Prep →
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })()}
"""
        code = code[:insert_cal_pos] + interview_atelier_jsx + code[insert_cal_pos:]
        print("Upgraded Interview Calendar with Feminine Atelier Hero, Mini-Calendar, Artwork & Checklist!")

# 3g. Apply selected date filter & ribbon styling to scheduled interview cards if rendered via `interviews.map`
if "atelierSelectedDate" in code:
    code = code.replace(
        "interviews.map(",
        "interviews.filter((iv: any) => !atelierSelectedDate || String(iv.interview_date || iv.date || '').startsWith(atelierSelectedDate)).map(",
        1,
    )

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Zehra Studio Crest Logo, Editorial Artwork, and Feminine Interview Calendar installed!")
