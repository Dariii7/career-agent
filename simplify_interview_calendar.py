import re
import shutil
from pathlib import Path

page_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(page_file, page_file.with_suffix(".tsx.simple_cal.bak"))
code = page_file.read_text(encoding="utf-8")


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


# 1. Add lightweight status filter state next to atelierSelectedDate
if "atelierStatusFilter" not in code and "const [atelierSelectedDate" in code:
    code = code.replace(
        "const [atelierSelectedDate, setAtelierSelectedDate] = useState<string>('');",
        "const [atelierSelectedDate, setAtelierSelectedDate] = useState<string>('');\n  const [atelierStatusFilter, setAtelierStatusFilter] = useState<'all' | 'upcoming' | 'completed'>('all');",
        1,
    )

# 2. Locate and replace the bulky INTERVIEW ATELIER HERO + MINI-CALENDAR + CHECKLIST block
marker = "{/* INTERVIEW ATELIER HERO + VISUAL MINI-CALENDAR + READINESS CHECKLIST */}"
m_idx = code.find(marker)
if m_idx == -1:
    raise RuntimeError("Could not find the Interview Atelier block in frontend/app/page.tsx")

brace_start = code.find("{(() => {", m_idx)
if brace_start == -1:
    raise RuntimeError("Could not find opening IIFE brace for Interview Atelier block")

# Scan balanced braces to find the exact closing '}' of `{(() => { ... })()}`
depth = 0
q_char = None
i = brace_start
n = len(code)
block_end = -1
while i < n:
    ch = code[i]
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
                block_end = i + 1
                break
    i += 1

if block_end == -1:
    raise RuntimeError("Could not find closing brace for Interview Atelier block")

simple_elegant_calendar_header = r"""{/* MINIMALIST EDITORIAL INTERVIEW CALENDAR HEADER */}
            {(() => {
              const safeInterviews: any[] = Array.isArray(interviews) ? interviews : [];
              const uniqueDates = Array.from(
                new Set(
                  safeInterviews
                    .map((iv: any) => String(iv.interview_date || iv.date || '').slice(0, 10))
                    .filter(Boolean)
                )
              ).sort();

              return (
                <div className="mb-6">
                  <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-3">
                    <div>
                      <p className="text-[11px] font-bold uppercase tracking-[0.18em] text-pink-500 mb-1">
                        Zehra Studio • Schedule
                      </p>
                      <h2 className="font-zehra-display text-2xl md:text-3xl font-bold tracking-tight">
                        Interview Calendar
                      </h2>
                      <p className="text-xs md:text-sm text-slate-500 mt-1">
                        A calm, curated view of your upcoming Clinical SAS &amp; Biometrics conversations.
                      </p>
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      <span className="font-zehra-mono text-xs font-semibold px-3.5 py-1.5 rounded-full border border-pink-200/70 bg-white/80 text-pink-700">
                        {safeInterviews.length} {safeInterviews.length === 1 ? 'Session' : 'Sessions'}
                      </span>
                    </div>
                  </div>

                  <div className="zs-editorial-divider my-4" />

                  {/* Slim, understated filter strip */}
                  <div className="flex flex-wrap items-center gap-2">
                    {[
                      { id: 'all', label: 'All Sessions' },
                      { id: 'upcoming', label: 'Upcoming' },
                      { id: 'completed', label: 'Completed' },
                    ].map((tab) => {
                      const active = atelierStatusFilter === tab.id;
                      return (
                        <button
                          key={tab.id}
                          type="button"
                          onClick={() => setAtelierStatusFilter(tab.id as any)}
                          className={`px-3.5 py-1.5 rounded-full text-xs font-semibold border transition-all ${
                            active
                              ? 'bg-gradient-to-r from-pink-600 to-purple-600 text-white border-transparent shadow-xs'
                              : 'bg-white border-slate-200 text-slate-600 hover:border-pink-300'
                          }`}
                        >
                          {tab.label}
                        </button>
                      );
                    })}

                    {uniqueDates.length > 0 && (
                      <span className="h-4 w-px bg-slate-200 mx-1" />
                    )}

                    {uniqueDates.map((dStr) => {
                      const isPicked = atelierSelectedDate === dStr;
                      const formatted = new Date(`${dStr}T00:00:00`).toLocaleDateString('en-US', {
                        month: 'short',
                        day: 'numeric',
                      });
                      return (
                        <button
                          key={dStr}
                          type="button"
                          onClick={() =>
                            setAtelierSelectedDate((prev) => (prev === dStr ? '' : dStr))
                          }
                          className={`font-zehra-mono px-3 py-1.5 rounded-full text-xs font-semibold border transition-all ${
                            isPicked
                              ? 'bg-pink-100 text-pink-900 border-pink-400'
                              : 'bg-white border-slate-200 text-slate-600 hover:border-pink-300'
                          }`}
                        >
                          {formatted}
                        </button>
                      );
                    })}

                    {atelierSelectedDate && (
                      <button
                        type="button"
                        onClick={() => setAtelierSelectedDate('')}
                        className="text-xs font-semibold text-pink-600 hover:text-pink-800 px-2"
                      >
                        Clear date ×
                      </button>
                    )}
                  </div>
                </div>
              );
            })()}"""

code = code[:m_idx] + simple_elegant_calendar_header + code[block_end:]

# 3. Also connect `atelierStatusFilter` to the interview list filter expression
old_iv_filter = "interviews.filter((iv: any) => !atelierSelectedDate || String(iv.interview_date || iv.date || '').startsWith(atelierSelectedDate)).map("
new_iv_filter = (
    "interviews.filter((iv: any) => {"
    " const matchesDate = !atelierSelectedDate || String(iv.interview_date || iv.date || '').startsWith(atelierSelectedDate);"
    " const st = String(iv.status || 'scheduled').toLowerCase();"
    " const matchesStatus = atelierStatusFilter === 'all' || (atelierStatusFilter === 'completed' ? st === 'completed' : st !== 'completed');"
    " return matchesDate && matchesStatus;"
    "}).map("
)
if old_iv_filter in code:
    code = code.replace(old_iv_filter, new_iv_filter, 1)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Simplified Interview Calendar into a calm, classy editorial layout!")
