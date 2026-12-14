import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
globals_file = root / "frontend" / "app" / "globals.css"
page_file = root / "frontend" / "app" / "page.tsx"
backup_file = root / "frontend" / "app" / "page.tsx.cal_notes2.bak"

# Restore clean pre-error snapshot if available
if backup_file.exists():
    shutil.copy2(backup_file, page_file)
    print("Restored clean baseline from page.tsx.cal_notes2.bak")

# ==============================================================================
# 1. ENSURE EDITORIAL CALENDAR CELL STYLES EXIST IN FRONTEND/APP/GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
cal_marker = "/* === ZEHRA STUDIO EDITORIAL CALENDAR CELLS === */"
if cal_marker in css_code:
    css_code = css_code.split(cal_marker)[0].rstrip()

cal_css = r"""

/* === ZEHRA STUDIO EDITORIAL CALENDAR CELLS === */
.zs-cal-card {
  position: relative;
  overflow: hidden;
  border-radius: 1.5rem;
}

.zs-cal-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #f472b6 0%, #c084fc 45%, #f59e0b 80%, #34d399 100%);
}

[data-theme='light'] .zs-cal-cell {
  background-color: rgba(255, 252, 254, 0.88);
  border-color: rgba(236, 72, 153, 0.14);
}

[data-theme='light'] .zs-cal-cell:hover {
  background-color: #fdf2f8;
  border-color: rgba(236, 72, 153, 0.38);
  transform: translateY(-1px);
}

[data-theme='dark'] .zs-cal-cell {
  background-color: #191428;
  border-color: rgba(244, 114, 182, 0.16);
}

[data-theme='dark'] .zs-cal-cell:hover {
  background-color: #241c3b;
  border-color: rgba(244, 114, 182, 0.42);
  transform: translateY(-1px);
}
"""
globals_file.write_text(css_code + cal_css, encoding="utf-8")

# ==============================================================================
# 2. JSX-SAFE HELPERS (HANDLES SELF-CLOSING <div /> & JS EXPRESSIONS)
# ==============================================================================
def check_ts_and_jsx(src: str) -> tuple[bool, str]:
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
                    return False, f"Negative brace depth at index {i}"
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
    if depth != 0 or return_depth != 1:
        return False, f"Brace mismatch: depth={depth}, return_depth={return_depth}"
    return True, "OK"


def extract_balanced_braces(src: str, open_idx: int) -> int:
    depth = 0
    q_char = None
    i = open_idx
    n = len(src)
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
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    return -1


def parse_opening_tag_end(src: str, lt_idx: int) -> tuple[int, bool]:
    """Given `<tag ...>`, returns (index_after_gt, is_self_closing)."""
    i = lt_idx + 1
    n = len(src)
    b_depth = 0
    q_char = None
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
            elif b_depth == 0 and ch == ">":
                is_self_closing = (i > lt_idx and src[i - 1] == "/")
                return i + 1, is_self_closing
        i += 1
    return -1, False


def find_matching_div_close_safe(src: str, div_open_idx: int) -> int:
    """Finds matching `</div>` for `<div ...>`, properly ignoring self-closing `<div ... />` tags."""
    opens = 0
    i = div_open_idx
    n = len(src)
    while i < n:
        lt = src.find("<", i)
        if lt == -1:
            return -1
        if src.startswith("</div>", lt):
            opens -= 1
            i = lt + 6
            if opens == 0:
                return i
            continue
        if src.startswith("<div", lt) and (lt + 4 < n and src[lt + 4] in (" ", "\n", "\r", "\t", ">", "/")):
            tag_end, is_self_closing = parse_opening_tag_end(src, lt)
            if tag_end == -1:
                return -1
            if not is_self_closing:
                opens += 1
            i = tag_end
            continue
        i = lt + 1
    return -1


code = page_file.read_text(encoding="utf-8")

# 2a. Remove any earlier standalone header block above the calendar if present
old_header_marker = "{/* MINIMALIST EDITORIAL INTERVIEW CALENDAR HEADER */}"
if old_header_marker in code:
    hm_idx = code.find(old_header_marker)
    iife_open = code.find("{(() => {", hm_idx)
    if iife_open != -1:
        iife_end = extract_balanced_braces(code, iife_open)
        if iife_end != -1:
            code = code[:hm_idx] + code[iife_end:]

# 2b. Add 31 unique daily positive thoughts + persistent per-day small notes state
if "ZEHRA_DAILY_THOUGHTS" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if not active_tab_line:
        raise RuntimeError("Could not locate activeTab state declaration in frontend/app/page.tsx")

    daily_thoughts_and_notes_state = r"""
  const ZEHRA_DAILY_THOUGHTS: string[] = [
    'Begin this month with quiet confidence — your Clinical SAS foundation is strong and unmistakable ✨',
    'Clarity in code and grace in communication set you apart in every biometrics room 🌸',
    'Small, consistent steps today create extraordinary career milestones tomorrow 💜',
    'Your precision with SDTM, ADaM & SAS Macros brings real value to clinical research ✨',
    'Trust the preparation you have already poured into your craft — you are ready 🌷',
    'Every thoughtful outreach message opens a door to a team that needs your talent 💫',
    'Calm focus turns complex clinical datasets into clear, regulatory-ready stories ✨',
    'You belong in rooms where analytical excellence and warmth are celebrated 🌸',
    'Progress does not need to be loud to be powerful — keep moving forward gracefully 💜',
    'Your dedication to clean, reproducible SAS programming speaks louder than any resume line ✨',
    'Step into every conversation knowing your skills solve real clinical trial challenges 🌷',
    'Patience and persistence are your quiet superpowers — the right role is aligning 💫',
    'Celebrate how far you have come in mastering clinical programming and global standards ✨',
    'Today is a wonderful day to show up with poise, curiosity, and self-belief 🌸',
    'Great biometrics teams look for reliability, attention to detail, and heart — you have all three 💜',
    'Give yourself credit for every concept mastered, every macro debugged, and every application sent ✨',
    'Confidence grows each time you articulate your Clinical SAS work clearly and calmly 🌷',
    'Your career path is uniquely yours — let elegance and focus guide your next step 💫',
    'Even a single focused hour today compounds into lasting professional momentum ✨',
    'Stay open to global possibilities — your skills travel across borders effortlessly 🌸',
    'Kindness toward yourself keeps your mind sharp, creative, and resilient 💜',
    'You bring structure to complexity and clarity to clinical data — own that strength ✨',
    'Every interview is simply a two-way conversation about how you can help a team succeed 🌷',
    'Let go of hurry; steady, intentional action always finds its reward 💫',
    'Your analytical mind and calm presence are a rare and valuable combination ✨',
    'Today holds fresh opportunities — meet them with an open mind and a warm smile 🌸',
    'Behind every validated TLF is discipline and care — qualities every sponsor admires 💜',
    'You are building a career of substance, elegance, and lasting impact ✨',
    'Breathe deeply, trust your preparation, and let your natural competence shine 🌷',
    'End the month proud of your resilience, growth, and unwavering dedication 💫',
    'New chapters reward those who prepare with heart and step forward with courage ✨',
  ];

  const [calNotesByDate, setCalNotesByDate] = useState<Record<string, string>>({});
  const [calNoteDraft, setCalNoteDraft] = useState<string>('');
  const [calViewDate, setCalViewDate] = useState<Date>(() => new Date(2026, 11, 1));
  const [calSelectedIso, setCalSelectedIso] = useState<string>(() => {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, '0');
    const d = String(now.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  });

  useEffect(() => {
    try {
      const savedNotes = window.localStorage.getItem('zehra_calendar_notes_v1');
      if (savedNotes) {
        const parsed = JSON.parse(savedNotes);
        if (parsed && typeof parsed === 'object') {
          setCalNotesByDate(parsed);
          setCalNoteDraft(parsed[calSelectedIso] || '');
        }
      }
    } catch {
      // Ignore storage read issue
    }
  }, []);

  const handleSaveCalDayNote = (isoDate: string, textValue: string) => {
    setCalNoteDraft(textValue);
    setCalNotesByDate((prev) => {
      const next = { ...prev };
      if (textValue.trim()) {
        next[isoDate] = textValue;
      } else {
        delete next[isoDate];
      }
      try {
        window.localStorage.setItem('zehra_calendar_notes_v1', JSON.stringify(next));
      } catch {
        // Ignore storage write issue
      }
      return next;
    });
  };
"""
    pos = active_tab_line.end()
    code = code[:pos] + daily_thoughts_and_notes_state + code[pos:]

# 2c. Locate the monthly calendar container using self-closing-safe div matching
prev_matches = [m.start() for m in re.finditer(r">\s*Prev\s*<", code)]
if not prev_matches:
    prev_matches = [m.start() for m in re.finditer(r"\bPrev\b", code)]

card_start = -1
card_end = -1

for p_idx in prev_matches:
    sun_m = re.search(r"['\">]\s*Sun\s*['\"<]", code[p_idx : p_idx + 2500])
    if not sun_m:
        continue
    sun_idx = p_idx + sun_m.start()

    lookback_start = max(0, p_idx - 1200)
    div_starts = [m.start() + lookback_start for m in re.finditer(r"<div\b", code[lookback_start:p_idx])]
    for d_start in reversed(div_starts):
        d_end = find_matching_div_close_safe(code, d_start)
        if d_end != -1 and d_end > sun_idx + 100:
            # Verify we did NOT cross `</section>`
            if "</section>" not in code[d_start:d_end]:
                card_start = d_start
                card_end = d_end
                break
    if card_start != -1:
        break

if card_start == -1 or card_end == -1:
    raise RuntimeError("Could not safely isolate monthly calendar card inside <section>.")

classy_colorful_calendar_jsx = r"""<div className="zs-cal-card rounded-3xl bg-white border border-pink-200/70 p-5 md:p-6 shadow-sm">
                {(() => {
                  const yearNum = calViewDate.getFullYear();
                  const monthNum = calViewDate.getMonth();
                  const monthHeading = calViewDate.toLocaleString('en-US', {
                    month: 'long',
                    year: 'numeric',
                  });
                  const firstWeekday = new Date(yearNum, monthNum, 1).getDay();
                  const daysInMonth = new Date(yearNum, monthNum + 1, 0).getDate();

                  const nowObj = new Date();
                  const todayIso = `${nowObj.getFullYear()}-${String(nowObj.getMonth() + 1).padStart(2, '0')}-${String(nowObj.getDate()).padStart(2, '0')}`;

                  const safeInterviews: any[] = Array.isArray(interviews) ? interviews : [];
                  const interviewsByDate: Record<string, any[]> = {};
                  for (const iv of safeInterviews) {
                    const dKey = String(iv.interview_date || iv.date || '').slice(0, 10);
                    if (dKey) {
                      if (!interviewsByDate[dKey]) interviewsByDate[dKey] = [];
                      interviewsByDate[dKey].push(iv);
                    }
                  }

                  const selectedDayNum = Number(calSelectedIso.split('-')[2] || '1');
                  const dailyThought =
                    ZEHRA_DAILY_THOUGHTS[(Math.max(1, selectedDayNum) - 1) % ZEHRA_DAILY_THOUGHTS.length];
                  const selectedDateLabel = (() => {
                    try {
                      return new Date(`${calSelectedIso}T00:00:00`).toLocaleDateString('en-US', {
                        weekday: 'long',
                        month: 'long',
                        day: 'numeric',
                        year: 'numeric',
                      });
                    } catch {
                      return calSelectedIso;
                    }
                  })();
                  const selectedInterviews = interviewsByDate[calSelectedIso] || [];

                  const dayHeaderStyles = [
                    { label: 'Sun', cls: 'text-rose-500 bg-rose-500/10' },
                    { label: 'Mon', cls: 'text-purple-600 bg-purple-500/10' },
                    { label: 'Tue', cls: 'text-indigo-600 bg-indigo-500/10' },
                    { label: 'Wed', cls: 'text-pink-600 bg-pink-500/10' },
                    { label: 'Thu', cls: 'text-violet-600 bg-violet-500/10' },
                    { label: 'Fri', cls: 'text-fuchsia-600 bg-fuchsia-500/10' },
                    { label: 'Sat', cls: 'text-amber-600 bg-amber-500/10' },
                  ];

                  return (
                    <div className="space-y-4">
                      {/* Classy Editorial Header */}
                      <div className="flex flex-wrap items-center justify-between gap-3">
                        <div>
                          <span className="text-[10px] font-extrabold uppercase tracking-[0.2em] text-pink-500">
                            Zehra Studio • Monthly Journal
                          </span>
                          <h3 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight bg-gradient-to-r from-pink-600 via-purple-600 to-amber-600 bg-clip-text text-transparent">
                            {monthHeading}
                          </h3>
                        </div>

                        <div className="flex items-center gap-2">
                          <button
                            type="button"
                            onClick={() => {
                              const t = new Date();
                              setCalViewDate(new Date(t.getFullYear(), t.getMonth(), 1));
                              setCalSelectedIso(todayIso);
                              setCalNoteDraft(calNotesByDate[todayIso] || '');
                            }}
                            className="px-3.5 py-2 rounded-xl border border-pink-200 bg-pink-50/70 text-pink-700 text-xs font-bold hover:bg-pink-100 transition-colors"
                          >
                            Today ✨
                          </button>
                          <button
                            type="button"
                            onClick={() =>
                              setCalViewDate(new Date(yearNum, monthNum - 1, 1))
                            }
                            className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold hover:border-pink-300 transition-colors"
                          >
                            ‹ Prev
                          </button>
                          <button
                            type="button"
                            onClick={() =>
                              setCalViewDate(new Date(yearNum, monthNum + 1, 1))
                            }
                            className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold hover:border-pink-300 transition-colors"
                          >
                            Next ›
                          </button>
                        </div>
                      </div>

                      {/* Colorful Soft Pastel Weekday Pills */}
                      <div className="grid grid-cols-7 gap-2 text-center">
                        {dayHeaderStyles.map((d) => (
                          <div
                            key={d.label}
                            className={`py-1.5 rounded-xl text-[11px] font-extrabold uppercase tracking-wider ${d.cls}`}
                          >
                            {d.label}
                          </div>
                        ))}
                      </div>

                      {/* 7-Column Editorial Calendar Grid */}
                      <div className="grid grid-cols-7 gap-2">
                        {Array.from({ length: firstWeekday }).map((_, emptyIdx) => (
                          <div
                            key={`empty-${emptyIdx}`}
                            className="min-h-[82px] rounded-2xl border border-dashed border-pink-200/40 opacity-40"
                          />
                        ))}

                        {Array.from({ length: daysInMonth }).map((_, idx) => {
                          const dayNum = idx + 1;
                          const isoStr = `${yearNum}-${String(monthNum + 1).padStart(2, '0')}-${String(dayNum).padStart(2, '0')}`;
                          const isSelected = calSelectedIso === isoStr;
                          const isToday = todayIso === isoStr;
                          const dayInterviews = interviewsByDate[isoStr] || [];
                          const savedNote = (calNotesByDate[isoStr] || '').trim();

                          return (
                            <button
                              key={isoStr}
                              type="button"
                              onClick={() => {
                                setCalSelectedIso(isoStr);
                                setCalNoteDraft(calNotesByDate[isoStr] || '');
                              }}
                              className={`zs-cal-cell min-h-[82px] p-2.5 rounded-2xl border text-left flex flex-col justify-between transition-all ${
                                isSelected
                                  ? 'ring-2 ring-pink-500 border-pink-400 bg-gradient-to-br from-pink-500/12 via-purple-500/10 to-amber-500/10 shadow-sm'
                                  : isToday
                                  ? 'border-amber-400/80 ring-1 ring-amber-400/50'
                                  : ''
                              }`}
                            >
                              <div className="w-full flex items-center justify-between gap-1">
                                <span
                                  className={`font-zehra-mono text-xs font-extrabold px-2 py-0.5 rounded-full ${
                                    isSelected
                                      ? 'bg-gradient-to-r from-pink-600 to-purple-600 text-white'
                                      : isToday
                                      ? 'bg-amber-400/25 text-amber-700'
                                      : 'text-slate-700'
                                  }`}
                                >
                                  {dayNum}
                                </span>

                                <div className="flex items-center gap-1">
                                  {savedNote && (
                                    <span
                                      title="Has personal note"
                                      className="text-[11px] text-amber-500 font-bold"
                                    >
                                      ✦
                                    </span>
                                  )}
                                  {isToday && (
                                    <span className="text-[9px] font-extrabold uppercase tracking-wider text-pink-600">
                                      Today
                                    </span>
                                  )}
                                </div>
                              </div>

                              <div className="w-full space-y-1 mt-1.5">
                                {dayInterviews.slice(0, 2).map((iv: any, ivIdx: number) => (
                                  <div
                                    key={ivIdx}
                                    className="px-1.5 py-0.5 rounded-md bg-gradient-to-r from-pink-500/15 to-purple-500/15 border border-pink-300/40 text-[10px] font-bold text-pink-800 truncate"
                                  >
                                    {iv.company_name || 'Interview'}
                                  </div>
                                ))}

                                {savedNote && dayInterviews.length === 0 && (
                                  <p className="text-[10px] text-slate-500 line-clamp-2 leading-tight">
                                    {savedNote}
                                  </p>
                                )}
                              </div>
                            </button>
                          );
                        })}
                      </div>

                      <div className="zs-editorial-divider my-2" />

                      {/* Classy Daily Positive Thought & Small Personal Note Bar */}
                      <div
                        style={{
                          background:
                            zehraTheme === 'dark'
                              ? 'linear-gradient(120deg, rgba(236,72,153,0.12) 0%, rgba(139,92,246,0.14) 55%, rgba(245,158,11,0.10) 100%)'
                              : 'linear-gradient(120deg, #fff5fa 0%, #f8f3ff 55%, #fffbeb 100%)',
                        }}
                        className="rounded-2xl border border-pink-200/70 p-4 grid grid-cols-1 lg:grid-cols-12 gap-4 items-center"
                      >
                        <div className="lg:col-span-7 space-y-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="text-[10px] font-extrabold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-gradient-to-r from-pink-500 to-purple-600 text-white">
                              ✨ Positive Thought • Day {selectedDayNum}
                            </span>
                            <span className="text-xs font-semibold text-slate-500">
                              {selectedDateLabel}
                            </span>
                          </div>
                          <p className="font-zehra-display text-base md:text-lg font-semibold italic leading-snug pt-0.5">
                            &ldquo;{dailyThought}&rdquo;
                          </p>
                          {selectedInterviews.length > 0 && (
                            <p className="text-xs font-bold text-pink-600 pt-0.5">
                              Scheduled: {selectedInterviews.map((s: any) => `${s.company_name} (${s.interview_time || s.time || 'TBD'})`).join(' • ')}
                            </p>
                          )}
                        </div>

                        <div className="lg:col-span-5 space-y-1.5">
                          <div className="flex items-center justify-between">
                            <label className="text-[11px] font-extrabold uppercase tracking-wider text-purple-600">
                              📝 Small Note for {selectedDateLabel.split(',')[0]}
                            </label>
                            {calNoteDraft.trim() && (
                              <span className="text-[10px] font-bold text-emerald-600">
                                Saved ✓
                              </span>
                            )}
                          </div>
                          <div className="flex items-center gap-2">
                            <input
                              type="text"
                              value={calNoteDraft}
                              onChange={(e) => handleSaveCalDayNote(calSelectedIso, e.target.value)}
                              placeholder="Add a small note, follow-up, or reminder..."
                              className="w-full px-3.5 rounded-xl border border-pink-200 bg-white text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-pink-500/30"
                            />
                            {calNoteDraft && (
                              <button
                                type="button"
                                onClick={() => handleSaveCalDayNote(calSelectedIso, '')}
                                title="Clear note"
                                className="h-11 px-3 rounded-xl border border-slate-200 bg-white text-xs font-bold text-slate-500 hover:text-rose-600 shrink-0"
                              >
                                ×
                              </button>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })()}
              </div>"""

code = code[:card_start] + classy_colorful_calendar_jsx + code[card_end:]

ok, msg = check_ts_and_jsx(code)
if not ok:
    raise RuntimeError(f"Structure check failed: {msg}")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Fixed JSX tag balance and applied the classy Interview Calendar with daily positive thoughts & notes!")
