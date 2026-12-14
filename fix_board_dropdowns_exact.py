import re
import shutil
from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.jsx_tag_fix.bak"))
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


def find_self_closing_jsx_tags(src: str, tag_name: str) -> list[tuple[int, int, str]]:
    """Find every <TagName ... /> with full brace & quote awareness (handles => inside props)."""
    results = []
    pos = 0
    n = len(src)
    needle = f"<{tag_name}"
    while pos < n:
        lt = src.find(needle, pos)
        if lt == -1:
            break
        after_name = lt + len(needle)
        if after_name < n and src[after_name] not in (" ", "\n", "\r", "\t", "/"):
            pos = after_name
            continue

        i = after_name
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
            pos = after_name
            continue

        results.append((lt, end_tag, src[lt:end_tag]))
        pos = end_tag
    return results


def parse_prop_expr(tag: str, prop_name: str) -> str:
    """Extract balanced {...} expression for prop_name={...}."""
    idx = tag.find(f"{prop_name}={{")
    if idx == -1:
        return ""
    brace_start = tag.find("{", idx)
    depth = 0
    q_char = None
    i = brace_start
    while i < len(tag):
        ch = tag[i]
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
                    return tag[brace_start + 1 : i].strip()
        i += 1
    return ""


def parse_setter_name(onchange_expr: str) -> str:
    m = re.search(r"=>\s*([a-zA-Z0-9_$.]+)\s*\(", onchange_expr)
    return m.group(1) if m else ""


# 1. Locate all <CompanySearchDropdown ... /> tags across the entire file
all_csd = find_self_closing_jsx_tags(code, "CompanySearchDropdown")
print(f"Found {len(all_csd)} <CompanySearchDropdown /> tags in page.tsx")

# Identify the 3 tags inside "Add Company to Intelligence Board"
bh_idx = code.find("Add Company to Intelligence Board")
save_btn_idx = code.find("Save Company", bh_idx) if bh_idx != -1 else -1

board_tags = [
    t for t in all_csd if bh_idx != -1 and save_btn_idx != -1 and bh_idx < t[0] < save_btn_idx
]

replacements: list[tuple[int, int, str]] = []

if len(board_tags) >= 3:
    comp_t, dom_t, url_t = board_tags[0], board_tags[1], board_tags[2]
    comp_val = parse_prop_expr(comp_t[2], "value")
    comp_setter = parse_setter_name(parse_prop_expr(comp_t[2], "onChange"))
    dom_val = parse_prop_expr(dom_t[2], "value")
    dom_setter = parse_setter_name(parse_prop_expr(dom_t[2], "onChange"))
    url_val = parse_prop_expr(url_t[2], "value")
    url_setter = parse_setter_name(parse_prop_expr(url_t[2], "onChange"))

    print(f"Intelligence Board state vars -> company: {comp_val}/{comp_setter}, domain: {dom_val}/{dom_setter}, url: {url_val}/{url_setter}")

    if comp_val and comp_setter and dom_val and dom_setter and url_val and url_setter:
        new_comp_jsx = f"""<CompanySearchDropdown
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

        new_dom_jsx = f"""<DomainSearchDropdown
                    value={{{dom_val}}}
                    onChange={{(val) => {dom_setter}(val)}}
                    placeholder="Domain (e.g. Tier-1 Global CRO)"
                  />"""

        new_url_jsx = f"""<div className="relative flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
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
                        title="Open Careers Portal"
                        className="px-2.5 py-2 text-[11px] font-bold text-indigo-600 hover:text-indigo-800 shrink-0"
                      >
                        Open ↗
                      </a>
                    )}}
                  </div>"""

        replacements.append((comp_t[0], comp_t[1], new_comp_jsx))
        replacements.append((dom_t[0], dom_t[1], new_dom_jsx))
        replacements.append((url_t[0], url_t[1], new_url_jsx))

# 2. Also fix any other stray Domain or URL <CompanySearchDropdown /> tags anywhere else in the file
handled_starts = {r[0] for r in replacements}
for start, end, tag_str in all_csd:
    if start in handled_starts:
        continue
    low = tag_str.lower()
    v_expr = parse_prop_expr(tag_str, "value")
    c_expr = parse_prop_expr(tag_str, "onChange")
    s_fn = parse_setter_name(c_expr)
    if not v_expr or not s_fn:
        continue
    if "domain" in low or "sector" in low or "industry" in low:
        replacements.append((
            start,
            end,
            f'<DomainSearchDropdown value={{{v_expr}}} onChange={{(val) => {s_fn}(val)}} placeholder="Select or type domain..." />',
        ))
    elif "url" in low or "career" in low or "link" in low:
        replacements.append((
            start,
            end,
            f'<input type="url" value={{{v_expr}}} onChange={{(e) => {s_fn}(e.target.value)}} placeholder="Careers Page URL (auto-filled from company)" className="w-full px-3 py-2.5 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:border-indigo-500" />',
        ))

# Apply replacements in reverse offset order
for start, end, new_text in sorted(replacements, key=lambda x: x[0], reverse=True):
    code = code[:start] + new_text + code[end:]

print(f"Replaced {len(replacements)} tags cleanly.")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(code, encoding="utf-8")
print("SUCCESS: Domain dropdown and auto-filled Careers Page URL are now live!")
