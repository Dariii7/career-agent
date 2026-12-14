import re
import shutil
from pathlib import Path

page_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(page_file, page_file.with_suffix(".tsx.tab_vectors_v2.bak"))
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


def find_balanced_end(src: str, start_idx: int, open_ch: str, close_ch: str) -> int:
    depth = 0
    q_char = None
    i = start_idx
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
            elif ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    return -1


# 1. Inject <SidebarTabVector /> component right before `export default function`
if "function SidebarTabVector" not in code:
    export_match = re.search(r"export\s+default\s+function\s+", code)
    if not export_match:
        raise RuntimeError("Could not find 'export default function' in frontend/app/page.tsx")

    sidebar_vector_component = r"""
function SidebarTabVector({
  tabId,
  label,
  theme,
  active = false,
  darkMode = false,
}: {
  tabId?: string;
  label?: string;
  theme: string;
  active?: boolean;
  darkMode?: boolean;
}) {
  const rawKey = `${tabId || ''} ${label || ''}`.toLowerCase();
  const canonical =
    rawKey.includes('alert')
      ? 'alerts'
      : rawKey.includes('kanban') || rawKey.includes('application')
      ? 'kanban'
      : rawKey.includes('analyze') || rawKey.includes('tailor')
      ? 'analyze'
      : rawKey.includes('compan')
      ? 'companies'
      : rawKey.includes('cro') || rawKey.includes('directory')
      ? 'cro'
      : rawKey.includes('review') || rawKey.includes('salary')
      ? 'reviews'
      : rawKey.includes('calendar')
      ? 'calendar'
      : rawKey.includes('prep')
      ? 'prep'
      : rawKey.includes('integrat') || rawKey.includes('connect')
      ? 'apps'
      : 'profile';

  const lightPalette: Record<string, { primary: string; secondary: string; softBg: string }> = {
    winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },
    spiderman: { primary: '#c93b59', secondary: '#345da8', softBg: 'rgba(201, 59, 89, 0.14)' },
    velvet: { primary: '#a65c7a', secondary: '#7b6aa6', softBg: 'rgba(166, 92, 122, 0.14)' },
    lavender: { primary: '#7868a8', secondary: '#5c7fb0', softBg: 'rgba(120, 104, 168, 0.14)' },
    cashmere: { primary: '#9e6e58', secondary: '#8c6b8e', softBg: 'rgba(158, 110, 88, 0.14)' },
  };

  const darkPalette: Record<string, { primary: string; secondary: string; softBg: string }> = {
    winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },
    spiderman: { primary: '#fb7185', secondary: '#7aa7f7', softBg: 'rgba(251, 113, 133, 0.16)' },
    velvet: { primary: '#e8a2bf', secondary: '#c5b2ed', softBg: 'rgba(232, 162, 191, 0.16)' },
    lavender: { primary: '#c7b8f5', secondary: '#9ec0ed', softBg: 'rgba(199, 184, 245, 0.16)' },
    cashmere: { primary: '#e3b7a0', secondary: '#d4b2d6', softBg: 'rgba(227, 183, 160, 0.16)' },
  };

  const activeSet = darkMode ? darkPalette : lightPalette;
  const c = activeSet[theme] || activeSet.winter;
  const p = active ? '#ffffff' : c.primary;
  const s = active ? '#fde68a' : c.secondary;

  const renderGlyph = () => {
    if (theme === 'spiderman') {
      switch (canonical) {
        case 'alerts':
          return (
            <>
              <circle cx="12" cy="12" r="3" fill={p} />
              <path d="M6.5 7.5C4.5 9.8 4.5 14.2 6.5 16.5M17.5 7.5C19.5 9.8 19.5 14.2 17.5 16.5" stroke={s} strokeWidth="1.8" strokeLinecap="round" />
              <path d="M3.8 5C1 8.6 1 15.4 3.8 19M20.2 5C23 8.6 23 15.4 20.2 19" stroke={p} strokeWidth="1.5" strokeLinecap="round" opacity="0.8" />
            </>
          );
        case 'kanban':
          return (
            <>
              <rect x="3.5" y="4.5" width="4.5" height="15" rx="1.5" stroke={p} strokeWidth="1.7" />
              <rect x="9.8" y="4.5" width="4.5" height="11" rx="1.5" stroke={s} strokeWidth="1.7" />
              <rect x="16" y="4.5" width="4.5" height="13" rx="1.5" stroke={p} strokeWidth="1.7" />
              <path d="M3 15L21 8" stroke={s} strokeWidth="1.2" strokeDasharray="2 2" />
            </>
          );
        case 'analyze':
          return (
            <>
              <path d="M3.5 12C4.8 7.8 9.2 8.2 11 12.6C9.4 16 4.8 15.6 3.5 12Z" fill={p} fillOpacity="0.22" stroke={p} strokeWidth="1.8" />
              <path d="M20.5 12C19.2 7.8 14.8 8.2 13 12.6C14.6 16 19.2 15.6 20.5 12Z" fill={s} fillOpacity="0.22" stroke={s} strokeWidth="1.8" />
            </>
          );
        case 'companies':
          return (
            <>
              <path d="M12 2.5V6M8.5 9V6H15.5V9M6 20.5V9H18V20.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
              <path d="M10 13H14M10 16.5H14" stroke={s} strokeWidth="1.7" strokeLinecap="round" />
            </>
          );
        case 'cro':
          return (
            <>
              <circle cx="12" cy="12" r="8.5" stroke={p} strokeWidth="1.7" />
              <path d="M12 3.5V20.5M3.5 12H20.5M6 6L18 18M18 6L6 18" stroke={s} strokeWidth="1.3" opacity="0.85" />
            </>
          );
        case 'reviews':
          return (
            <>
              <path d="M12 3L19 6.2V12.2C19 16.6 16 19.8 12 21C8 19.8 5 16.6 5 12.2V6.2L12 3Z" stroke={p} strokeWidth="1.7" />
              <circle cx="12" cy="11.5" r="2.2" fill={s} />
              <path d="M9 9.5L11 11M15 9.5L13 11M9 14L11 12.5M15 14L13 12.5" stroke={s} strokeWidth="1.4" strokeLinecap="round" />
            </>
          );
        case 'calendar':
          return (
            <>
              <rect x="3.5" y="5" width="17" height="15.5" rx="3" stroke={p} strokeWidth="1.7" />
              <path d="M3.5 9.5H20.5M8 3.2V6.5M16 3.2V6.5" stroke={s} strokeWidth="1.7" strokeLinecap="round" />
              <path d="M14.5 9.5L20.5 15.5M17.5 9.5L20.5 12.5" stroke={s} strokeWidth="1.3" />
            </>
          );
        case 'prep':
          return (
            <>
              <polygon points="12,3 19.5,7.5 19.5,16.5 12,21 4.5,16.5 4.5,7.5" stroke={p} strokeWidth="1.7" fill="none" />
              <circle cx="12" cy="12" r="2.6" fill={s} />
              <path d="M12 3V9.4M19.5 7.5L14.2 10.7M4.5 7.5L9.8 10.7" stroke={s} strokeWidth="1.4" />
            </>
          );
        case 'apps':
          return (
            <>
              <circle cx="6.5" cy="12" r="3" stroke={p} strokeWidth="1.8" />
              <circle cx="17.5" cy="12" r="3" stroke={s} strokeWidth="1.8" />
              <path d="M9.5 11H14.5M9.5 13H14.5" stroke={p} strokeWidth="1.6" strokeLinecap="round" />
            </>
          );
        default:
          return (
            <>
              <circle cx="12" cy="9" r="3.2" stroke={p} strokeWidth="1.7" />
              <path d="M6 19.2C6.8 16.2 9.1 14.8 12 14.8C14.9 14.8 17.2 16.2 18 19.2" stroke={s} strokeWidth="1.7" strokeLinecap="round" />
            </>
          );
      }
    }

    if (theme === 'winter') {
      switch (canonical) {
        case 'alerts':
          return (
            <>
              <path d="M12 3.5V5M7 10C7 7.2 9.2 5 12 5C14.8 5 17 7.2 17 10V14.5L18.8 16.5H5.2L7 14.5V10Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <circle cx="12" cy="19" r="1.6" fill={s} />
            </>
          );
        case 'kanban':
          return (
            <>
              <rect x="3.5" y="4.5" width="4.5" height="15" rx="1.5" stroke={p} strokeWidth="1.7" />
              <rect x="9.8" y="4.5" width="4.5" height="10.5" rx="1.5" stroke={s} strokeWidth="1.7" />
              <rect x="16" y="4.5" width="4.5" height="13" rx="1.5" stroke={p} strokeWidth="1.7" />
            </>
          );
        case 'analyze':
          return (
            <>
              <polygon points="12,3 19,12 12,21 5,12" stroke={p} strokeWidth="1.7" fill="none" />
              <circle cx="12" cy="12" r="2.2" fill={s} />
            </>
          );
        case 'companies':
          return (
            <>
              <path d="M4.5 20.5V8.5L10.5 5.5V20.5M10.5 10.5H19.5V20.5" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <circle cx="15" cy="14.5" r="1.4" fill={s} />
            </>
          );
        case 'cro':
          return (
            <>
              <circle cx="12" cy="12" r="8.5" stroke={p} strokeWidth="1.7" />
              <path d="M12 6.5L13.6 10.4L17.5 12L13.6 13.6L12 17.5L10.4 13.6L6.5 12L10.4 10.4L12 6.5Z" fill={s} />
            </>
          );
        case 'reviews':
          return (
            <>
              <path d="M7.5 4.5H16.5L20 9.5L12 19.5L4 9.5L7.5 4.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <path d="M4 9.5H20" stroke={s} strokeWidth="1.5" />
            </>
          );
        case 'calendar':
          return (
            <>
              <rect x="3.5" y="5" width="17" height="15.5" rx="3" stroke={p} strokeWidth="1.7" />
              <path d="M3.5 9.5H20.5M8 3.2V6.5M16 3.2V6.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" />
              <path d="M12 12V18M9.4 13.5L14.6 16.5M14.6 13.5L9.4 16.5" stroke={s} strokeWidth="1.5" strokeLinecap="round" />
            </>
          );
        case 'prep':
          return (
            <>
              <path d="M12 3.5L13.8 9.2L19.5 11L13.8 12.8L12 18.5L10.2 12.8L4.5 11L10.2 9.2L12 3.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <circle cx="18" cy="17" r="1.5" fill={s} />
            </>
          );
        case 'apps':
          return (
            <>
              <polygon points="9,4 14,7 14,13 9,16 4,13 4,7" stroke={p} strokeWidth="1.6" fill="none" />
              <polygon points="15,8 20,11 20,17 15,20 10,17 10,11" stroke={s} strokeWidth="1.6" fill="none" />
            </>
          );
        default:
          return (
            <>
              <path d="M5 19.5V10.5C5 6.6 8.1 3.5 12 3.5C15.9 3.5 19 6.6 19 10.5V19.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" />
              <circle cx="12" cy="10" r="2.8" stroke={s} strokeWidth="1.6" />
              <path d="M8.2 18C9 15.8 10.4 14.8 12 14.8C13.6 14.8 15 15.8 15.8 18" stroke={s} strokeWidth="1.6" strokeLinecap="round" />
            </>
          );
      }
    }

    switch (canonical) {
      case 'alerts':
        return (
          <>
            <path d="M12 3.5L13.5 8.5L18.5 10L13.5 11.5L12 16.5L10.5 11.5L5.5 10L10.5 8.5L12 3.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <circle cx="17.5" cy="16.5" r="1.8" fill={s} />
          </>
        );
      case 'kanban':
        return (
          <>
            <rect x="3.5" y="4.5" width="4.5" height="15" rx="1.5" stroke={p} strokeWidth="1.7" />
            <rect x="9.8" y="4.5" width="4.5" height="11" rx="1.5" stroke={s} strokeWidth="1.7" />
            <rect x="16" y="4.5" width="4.5" height="13.5" rx="1.5" stroke={p} strokeWidth="1.7" />
          </>
        );
      case 'analyze':
        return (
          <>
            <path d="M16.5 4.5L19.5 7.5L9 18H6V15L16.5 4.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <path d="M14 7L17 10" stroke={s} strokeWidth="1.6" />
          </>
        );
      case 'companies':
        return (
          <>
            <path d="M4.5 20V9L12 4.5L19.5 9V20" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <path d="M9.5 20V13.5H14.5V20" stroke={s} strokeWidth="1.7" strokeLinejoin="round" />
          </>
        );
      case 'cro':
        return (
          <>
            <circle cx="12" cy="12" r="8.5" stroke={p} strokeWidth="1.7" />
            <ellipse cx="12" cy="12" rx="3.8" ry="8.5" stroke={s} strokeWidth="1.5" />
            <path d="M3.8 12H20.2" stroke={p} strokeWidth="1.5" />
          </>
        );
      case 'reviews':
        return (
          <>
            <circle cx="12" cy="12" r="8" stroke={p} strokeWidth="1.7" />
            <path d="M12 7.5L13.3 10.7L16.5 12L13.3 13.3L12 16.5L10.7 13.3L7.5 12L10.7 10.7L12 7.5Z" fill={s} />
          </>
        );
      case 'calendar':
        return (
          <>
            <rect x="3.5" y="5" width="17" height="15.5" rx="3" stroke={p} strokeWidth="1.7" />
            <path d="M3.5 9.5H20.5M8 3.2V6.5M16 3.2V6.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" />
            <circle cx="12" cy="14.8" r="2" fill={s} />
          </>
        );
      case 'prep':
        return (
          <>
            <path d="M5 17C7 11 11 7 19 5C17 13 13 17 5 17Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <circle cx="16.5" cy="16.5" r="2" fill={s} />
          </>
        );
      case 'apps':
        return (
          <>
            <rect x="4" y="6.5" width="9" height="9" rx="4.5" stroke={p} strokeWidth="1.7" />
            <rect x="11" y="8.5" width="9" height="9" rx="4.5" stroke={s} strokeWidth="1.7" />
          </>
        );
      default:
        return (
          <>
            <circle cx="12" cy="12" r="8.2" stroke={p} strokeWidth="1.7" strokeDasharray="2.5 2" />
            <circle cx="12" cy="9.8" r="2.5" stroke={s} strokeWidth="1.6" />
            <path d="M8 17C8.8 14.8 10.2 13.8 12 13.8C13.8 13.8 15.2 14.8 16 17" stroke={s} strokeWidth="1.6" strokeLinecap="round" />
          </>
        );
    }
  };

  return (
    <span
      style={{ backgroundColor: active ? 'rgba(255,255,255,0.18)' : c.softBg }}
      className="w-6 h-6 rounded-lg inline-flex items-center justify-center shrink-0 transition-transform duration-200"
    >
      <svg
        width="15"
        height="15"
        viewBox="0 0 24 24"
        style={{ width: 15, height: 15, display: 'block' }}
        fill="none"
        aria-hidden="true"
      >
        {renderGlyph()}
      </svg>
    </span>
  );
}

"""
    code = code[: export_match.start()] + sidebar_vector_component + code[export_match.start() :]

# 2. Locate the sidebar region (from <aside to </aside>, or from Zehra Studio to Sign Out)
aside_start = code.find("<aside")
aside_end = code.find("</aside>", aside_start) if aside_start != -1 else -1
if aside_start != -1 and aside_end != -1:
    region_start = aside_start
    region_end = aside_end + len("</aside>")
else:
    zs_idx = code.find("Zehra Studio")
    so_idx = code.find("Sign Out", zs_idx)
    if zs_idx == -1 or so_idx == -1:
        raise RuntimeError("Could not locate sidebar container in frontend/app/page.tsx")
    region_start = max(0, zs_idx - 400)
    region_end = so_idx + 100

sidebar_html = code[region_start:region_end]

# 3. Find every <button ...>...</button> inside the sidebar that triggers `setActiveTab(...)`
btn_matches = list(re.finditer(r"<button\b", sidebar_html))
replacements: list[tuple[int, int, str]] = []

for bm in btn_matches:
    b_start = bm.start()
    # Find end of opening <button ...> tag (brace-aware)
    i = b_start + 7
    b_depth = 0
    q_char = None
    open_tag_end = -1
    while i < len(sidebar_html):
        ch = sidebar_html[i]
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
                open_tag_end = i + 1
                break
        i += 1

    if open_tag_end == -1:
        continue

    open_tag = sidebar_html[b_start:open_tag_end]
    if "setActiveTab(" not in open_tag or "SidebarTabVector" in sidebar_html[b_start : b_start + 800]:
        continue

    close_tag_idx = sidebar_html.find("</button>", open_tag_end)
    if close_tag_idx == -1:
        continue

    # Extract exact expression inside setActiveTab(...)
    sat_idx = open_tag.find("setActiveTab(")
    paren_start = sat_idx + len("setActiveTab")
    paren_end = find_balanced_end(open_tag, paren_start, "(", ")")
    if paren_end == -1:
        continue
    tab_id_expr = open_tag[paren_start + 1 : paren_end - 1].strip()

    inner = sidebar_html[open_tag_end:close_tag_idx]
    inner_stripped = inner.strip()

    # Check if inner starts with `<span>...</span>` (e.g. `<span>{item.label}</span>` + optional badge `<span>{item.count}</span>`)
    first_span_m = re.match(r"^\s*<span\b[^>]*>(.*?)</span>(.*)$", inner, re.DOTALL)
    if first_span_m:
        lbl_raw = first_span_m.group(1).strip()
        rest_html = first_span_m.group(2)
        if lbl_raw.startswith("{") and lbl_raw.endswith("}"):
            lbl_prop_expr = f"String({lbl_raw[1:-1].strip()})"
        else:
            safe_lbl = lbl_raw.replace('"', "'")
            lbl_prop_expr = f'"{safe_lbl}"'

        new_inner = (
            f'\n            <span className="flex items-center gap-2.5 min-w-0 truncate">'
            f'<SidebarTabVector tabId={{String({tab_id_expr})}} label={{{lbl_prop_expr}}} theme={{resolvedStudioTheme}} active={{activeTab === ({tab_id_expr})}} darkMode={{zehraTheme === \'dark\'}} />'
            f'<span className="truncate">{lbl_raw}</span>'
            f"</span>{rest_html}"
        )
        replacements.append((open_tag_end, close_tag_idx, new_inner))
    else:
        # Inner starts with text or `{expr}` followed by optional badge `<span...>`
        split_badge_m = re.match(r"^(.*?)(<span\b.*)$", inner_stripped, re.DOTALL)
        if split_badge_m:
            lbl_raw = split_badge_m.group(1).strip()
            rest_html = "\n            " + split_badge_m.group(2)
        else:
            lbl_raw = inner_stripped
            rest_html = "\n          "

        if lbl_raw.startswith("{") and lbl_raw.endswith("}"):
            lbl_prop_expr = f"String({lbl_raw[1:-1].strip()})"
        else:
            safe_lbl = lbl_raw.replace('"', "'")
            lbl_prop_expr = f'"{safe_lbl}"'

        new_inner = (
            f'\n            <span className="flex items-center gap-2.5 min-w-0 truncate">'
            f'<SidebarTabVector tabId={{String({tab_id_expr})}} label={{{lbl_prop_expr}}} theme={{resolvedStudioTheme}} active={{activeTab === ({tab_id_expr})}} darkMode={{zehraTheme === \'dark\'}} />'
            f'<span className="truncate">{lbl_raw}</span>'
            f"</span>{rest_html}"
        )
        replacements.append((open_tag_end, close_tag_idx, new_inner))

if not replacements:
    raise RuntimeError("No setActiveTab buttons found in sidebar.")

for s_off, e_off, rep_str in sorted(replacements, key=lambda x: x[0], reverse=True):
    sidebar_html = sidebar_html[:s_off] + rep_str + sidebar_html[e_off:]

print(f"Attached themed <SidebarTabVector /> to {len(replacements)} sidebar navigation button(s)!")

code = code[:region_start] + sidebar_html + code[region_end:]

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Themed vectors are now live next to every sidebar tab!")
