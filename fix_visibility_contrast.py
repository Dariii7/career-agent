import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
globals_file = root / "frontend" / "app" / "globals.css"
page_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.visibility.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.visibility.bak"))

# ==============================================================================
# 1. UPDATE FRONTEND/APP/GLOBALS.CSS WITH HIGH-CONTRAST VISIBILITY SYSTEM
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
vis_marker = "/* === ZEHRA STUDIO HIGH-CONTRAST VISIBILITY & READABILITY SYSTEM === */"
if vis_marker in css_code:
    css_code = css_code.split(vis_marker)[0].rstrip()

visibility_css = r"""

/* === ZEHRA STUDIO HIGH-CONTRAST VISIBILITY & READABILITY SYSTEM === */

/* 1. Optical Typography Readability Boost for Cormorant Garamond + Montserrat */
h1,
.font-zehra-display.text-2xl,
.font-zehra-display.text-3xl {
  font-size: clamp(1.75rem, 2.3vw, 2.25rem) !important;
  line-height: 1.2 !important;
  font-weight: 700 !important;
}

h2 {
  font-size: 1.45rem !important;
  line-height: 1.28 !important;
  font-weight: 700 !important;
}

h3 {
  font-size: 1.22rem !important;
  line-height: 1.32 !important;
  font-weight: 600 !important;
}

aside button,
label,
select,
input {
  font-weight: 500;
}

/* 2. Complete High-Contrast Token Matrix Across All 8 Themes (Light & Dark) */
[data-studio-theme='couture_ivory'][data-theme='light'],
[data-theme='light'] {
  --zs-bg: #f4f0e8 !important;
  --zs-surface: #ffffff !important;
  --zs-surface-soft: #ebe5da !important;
  --zs-sidebar: #ede8de !important;
  --zs-border: #cfc6b6 !important;
  --zs-text-primary: #1a1715 !important;
  --zs-text-secondary: #3d3833 !important;
  --zs-text-muted: #5e574f !important;
  --zs-input-bg: #ffffff !important;
  --zs-accent: #785a36 !important;
  --zs-accent-2: #231f1e !important;
  --zs-accent-soft: #efe9de !important;
  --zs-accent-border: #c9beab !important;
  --zs-solid-btn: #231f1e !important;
  --zs-solid-btn-hover: #3a3432 !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #2b2624 0%, #6e5332 100%) !important;
}

[data-studio-theme='couture_ivory'][data-theme='dark'],
[data-theme='dark'] {
  --zs-bg: #0f0e0e !important;
  --zs-surface: #181716 !important;
  --zs-surface-soft: #22201e !important;
  --zs-sidebar: #131211 !important;
  --zs-border: #383430 !important;
  --zs-text-primary: #f7f4ed !important;
  --zs-text-secondary: #d6cfc2 !important;
  --zs-text-muted: #a69e90 !important;
  --zs-input-bg: #1f1d1b !important;
  --zs-accent: #e0b982 !important;
  --zs-accent-2: #f0e9dc !important;
  --zs-accent-soft: #26231f !important;
  --zs-accent-border: #4a443d !important;
  --zs-solid-btn: #cfa56b !important;
  --zs-solid-btn-hover: #deb67d !important;
  --zs-solid-btn-text: #141210 !important;
  --zs-btn-grad: linear-gradient(125deg, #cfa56b 0%, #9e7a47 100%) !important;
}

[data-studio-theme='champagne_silk'][data-theme='light'] {
  --zs-bg: #f5efeb !important;
  --zs-surface: #ffffff !important;
  --zs-surface-soft: #ece1da !important;
  --zs-sidebar: #efe6e0 !important;
  --zs-border: #d4c3b8 !important;
  --zs-text-primary: #21181a !important;
  --zs-text-secondary: #4a3b3e !important;
  --zs-text-muted: #6b585c !important;
  --zs-input-bg: #ffffff !important;
  --zs-accent: #73424e !important;
  --zs-accent-2: #87693e !important;
  --zs-accent-soft: #f2e6e9 !important;
  --zs-accent-border: #d1b7be !important;
  --zs-solid-btn: #73424e !important;
  --zs-solid-btn-hover: #5e343e !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #73424e 0%, #8c6c42 100%) !important;
}

[data-studio-theme='champagne_silk'][data-theme='dark'] {
  --zs-bg: #120e0f !important;
  --zs-surface: #1c1618 !important;
  --zs-surface-soft: #261e21 !important;
  --zs-sidebar: #151012 !important;
  --zs-border: #3d3034 !important;
  --zs-text-primary: #f8f0f2 !important;
  --zs-text-secondary: #d9c7cc !important;
  --zs-text-muted: #ab969c !important;
  --zs-input-bg: #221b1d !important;
  --zs-accent: #e3a6b4 !important;
  --zs-accent-2: #e0c292 !important;
  --zs-accent-soft: #2b2124 !important;
  --zs-accent-border: #4d3b40 !important;
  --zs-solid-btn: #d492a1 !important;
  --zs-solid-btn-hover: #e0a2b0 !important;
  --zs-solid-btn-text: #171012 !important;
  --zs-btn-grad: linear-gradient(125deg, #b87383 0%, #9e7e4f 100%) !important;
}

[data-studio-theme='botanical_linen'][data-theme='light'] {
  --zs-bg: #eff2ec !important;
  --zs-surface: #ffffff !important;
  --zs-surface-soft: #e3e8df !important;
  --zs-sidebar: #e8ede4 !important;
  --zs-border: #c5cfc3 !important;
  --zs-text-primary: #18211d !important;
  --zs-text-secondary: #3b4742 !important;
  --zs-text-muted: #5a6962 !important;
  --zs-input-bg: #ffffff !important;
  --zs-accent: #334a42 !important;
  --zs-accent-2: #78664e !important;
  --zs-accent-soft: #e6ede9 !important;
  --zs-accent-border: #bcc9c2 !important;
  --zs-solid-btn: #334a42 !important;
  --zs-solid-btn-hover: #263832 !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #334a42 0%, #6b5b45 100%) !important;
}

[data-studio-theme='botanical_linen'][data-theme='dark'] {
  --zs-bg: #0e1211 !important;
  --zs-surface: #161c1a !important;
  --zs-surface-soft: #202825 !important;
  --zs-sidebar: #111614 !important;
  --zs-border: #323e3a !important;
  --zs-text-primary: #f0f5f2 !important;
  --zs-text-secondary: #c7d4ce !important;
  --zs-text-muted: #95a69f !important;
  --zs-input-bg: #1b2220 !important;
  --zs-accent: #a5c4b8 !important;
  --zs-accent-2: #d6c1a3 !important;
  --zs-accent-soft: #202926 !important;
  --zs-accent-border: #3b4a45 !important;
  --zs-solid-btn: #95b5a8 !important;
  --zs-solid-btn-hover: #a6c4b8 !important;
  --zs-solid-btn-text: #0f1412 !important;
  --zs-btn-grad: linear-gradient(125deg, #5d8073 0%, #8a775c 100%) !important;
}

[data-studio-theme='winter'][data-theme='light'] {
  --zs-bg: #ebf0f7 !important;
  --zs-surface: #ffffff !important;
  --zs-surface-soft: #dfe7f2 !important;
  --zs-sidebar: #e5ecf5 !important;
  --zs-border: #bdcae0 !important;
  --zs-text-primary: #141c2b !important;
  --zs-text-secondary: #36435c !important;
  --zs-text-muted: #546482 !important;
  --zs-input-bg: #ffffff !important;
  --zs-accent: #3d5a94 !important;
  --zs-accent-2: #9e4b6a !important;
  --zs-accent-soft: #e6edf7 !important;
  --zs-accent-border: #b8c7e0 !important;
  --zs-solid-btn: #3d5a94 !important;
  --zs-solid-btn-hover: #2f4778 !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #4968a6 0%, #755ea6 55%, #a35271 100%) !important;
}

[data-studio-theme='winter'][data-theme='dark'] {
  --zs-bg: #0b0f19 !important;
  --zs-surface: #131929 !important;
  --zs-surface-soft: #1b243b !important;
  --zs-sidebar: #0e1320 !important;
  --zs-border: #2e3b5c !important;
  --zs-text-primary: #f2f5fc !important;
  --zs-text-secondary: #c8d3eb !important;
  --zs-text-muted: #96a5c7 !important;
  --zs-input-bg: #182033 !important;
  --zs-accent: #9bb8f2 !important;
  --zs-accent-2: #eba2be !important;
  --zs-accent-soft: #1d263d !important;
  --zs-accent-border: #37476e !important;
  --zs-solid-btn: #4968a6 !important;
  --zs-solid-btn-hover: #5879ba !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #476299 0%, #6d589c 55%, #99526e 100%) !important;
}

[data-studio-theme='spiderman'][data-theme='light'] {
  --zs-bg: #ecf0f7 !important;
  --zs-surface: #ffffff !important;
  --zs-surface-soft: #e0e6f2 !important;
  --zs-sidebar: #e6ecf5 !important;
  --zs-border: #bcc7de !important;
  --zs-text-primary: #131826 !important;
  --zs-text-secondary: #343f59 !important;
  --zs-text-muted: #526080 !important;
  --zs-input-bg: #ffffff !important;
  --zs-accent: #b0304b !important;
  --zs-accent-2: #2f5296 !important;
  --zs-accent-soft: #fae8ec !important;
  --zs-accent-border: #d9b4be !important;
  --zs-solid-btn: #b0304b !important;
  --zs-solid-btn-hover: #94243c !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #bd3a56 0%, #385ca3 100%) !important;
}

[data-studio-theme='spiderman'][data-theme='dark'] {
  --zs-bg: #090d17 !important;
  --zs-surface: #121829 !important;
  --zs-surface-soft: #1a233b !important;
  --zs-sidebar: #0c111f !important;
  --zs-border: #2e3d63 !important;
  --zs-text-primary: #f4f7fc !important;
  --zs-text-secondary: #cad4eb !important;
  --zs-text-muted: #98a7c9 !important;
  --zs-input-bg: #171f36 !important;
  --zs-accent: #f27993 !important;
  --zs-accent-2: #82a9f5 !important;
  --zs-accent-soft: #261a29 !important;
  --zs-accent-border: #453559 !important;
  --zs-solid-btn: #b83753 !important;
  --zs-solid-btn-hover: #cc4361 !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #b83753 0%, #345491 100%) !important;
}

[data-studio-theme='velvet'][data-theme='light'],
[data-studio-theme='lavender'][data-theme='light'],
[data-studio-theme='cashmere'][data-theme='light'] {
  --zs-text-primary: #1c1721 !important;
  --zs-text-secondary: #433a4d !important;
  --zs-text-muted: #655973 !important;
  --zs-border: #cfc5d9 !important;
  --zs-input-bg: #ffffff !important;
  --zs-solid-btn: #6f4e7c !important;
  --zs-solid-btn-hover: #5b3e66 !important;
  --zs-solid-btn-text: #ffffff !important;
}

[data-studio-theme='velvet'][data-theme='dark'],
[data-studio-theme='lavender'][data-theme='dark'],
[data-studio-theme='cashmere'][data-theme='dark'] {
  --zs-text-primary: #f5f1fa !important;
  --zs-text-secondary: #cfc6db !important;
  --zs-text-muted: #9f93b0 !important;
  --zs-border: #3a3147 !important;
  --zs-input-bg: #1f1a26 !important;
  --zs-solid-btn: #7d588c !important;
  --zs-solid-btn-hover: #9169a1 !important;
  --zs-solid-btn-text: #ffffff !important;
}

/* 3. Universal Surface, Text, Input & Native Select Contrast Enforcement */
.zs-main-workspace {
  color: var(--zs-text-primary) !important;
}

.zs-main-workspace h1,
.zs-main-workspace h2,
.zs-main-workspace h3,
.zs-main-workspace h4,
.zs-main-workspace .text-slate-900,
.zs-main-workspace .text-slate-800,
.zs-main-workspace .text-gray-900,
.zs-main-workspace .text-gray-800 {
  color: var(--zs-text-primary) !important;
}

.zs-main-workspace p,
.zs-main-workspace label,
.zs-main-workspace .text-slate-700,
.zs-main-workspace .text-slate-600,
.zs-main-workspace .text-gray-700,
.zs-main-workspace .text-gray-600 {
  color: var(--zs-text-secondary) !important;
}

.zs-main-workspace .text-slate-500,
.zs-main-workspace .text-slate-400,
.zs-main-workspace .text-gray-500,
.zs-main-workspace .text-gray-400 {
  color: var(--zs-text-muted) !important;
}

.zs-main-workspace input,
.zs-main-workspace textarea,
.zs-main-workspace select {
  background-color: var(--zs-input-bg) !important;
  color: var(--zs-text-primary) !important;
  border-color: var(--zs-border) !important;
}

.zs-main-workspace select option {
  background-color: var(--zs-surface) !important;
  color: var(--zs-text-primary) !important;
}

.zs-main-workspace input::placeholder,
.zs-main-workspace textarea::placeholder {
  color: var(--zs-text-muted) !important;
  opacity: 0.85 !important;
}

/* 4. Safe Solid-Matte Rules: Apply --zs-solid-btn ONLY to Buttons/Links, NEVER to Layout Divs */
[data-surface-finish='solid'] button.zs-pastel-btn,
[data-surface-finish='solid'] a.zs-pastel-btn,
[data-surface-finish='solid'] button.bg-gradient-to-r,
[data-surface-finish='solid'] button.bg-gradient-to-br {
  background-image: none !important;
  background-color: var(--zs-solid-btn) !important;
  color: var(--zs-solid-btn-text) !important;
}

[data-surface-finish='solid'] button.zs-pastel-btn:hover,
[data-surface-finish='solid'] a.zs-pastel-btn:hover,
[data-surface-finish='solid'] button.bg-gradient-to-r:hover,
[data-surface-finish='solid'] button.bg-gradient-to-br:hover {
  background-color: var(--zs-solid-btn-hover) !important;
}

[data-surface-finish='solid'] div.bg-gradient-to-r,
[data-surface-finish='solid'] div.bg-gradient-to-br,
[data-surface-finish='solid'] span.bg-gradient-to-r,
[data-surface-finish='solid'] span.bg-gradient-to-br {
  background-image: none !important;
  background-color: var(--zs-accent-soft) !important;
  color: var(--zs-accent) !important;
  border: 1px solid var(--zs-accent-border) !important;
}

/* Keep solid-button text high-contrast even inside .zs-main-workspace */
.zs-main-workspace button.zs-pastel-btn,
.zs-main-workspace button.zs-pastel-btn span,
.zs-main-workspace button.bg-gradient-to-r,
.zs-main-workspace button.bg-gradient-to-r span {
  color: var(--zs-solid-btn-text, #ffffff) !important;
}

/* 5. High-Contrast Status Pills & Badges Across Light & Dark Modes */
[data-theme='light'] .bg-emerald-50,
[data-theme='light'] .bg-green-50 {
  background-color: #e6f4ee !important;
  color: #165b3e !important;
  border-color: #b4decb !important;
}
[data-theme='dark'] .bg-emerald-50,
[data-theme='dark'] .bg-green-50 {
  background-color: rgba(16, 185, 129, 0.20) !important;
  color: #a7f3d0 !important;
  border-color: rgba(52, 211, 153, 0.35) !important;
}

[data-theme='light'] .bg-indigo-50,
[data-theme='light'] .bg-indigo-50\/70,
[data-theme='light'] .bg-indigo-50\/80,
[data-theme='light'] .bg-purple-50 {
  background-color: var(--zs-accent-soft) !important;
  color: var(--zs-accent) !important;
  border-color: var(--zs-accent-border) !important;
}
[data-theme='dark'] .bg-indigo-50,
[data-theme='dark'] .bg-indigo-50\/70,
[data-theme='dark'] .bg-indigo-50\/80,
[data-theme='dark'] .bg-purple-50 {
  background-color: var(--zs-accent-soft) !important;
  color: var(--zs-accent) !important;
  border-color: var(--zs-accent-border) !important;
}

[data-theme='light'] .bg-amber-50,
[data-theme='light'] .bg-amber-100 {
  background-color: #fbf0da !important;
  color: #78480a !important;
  border-color: #e6cfa1 !important;
}
[data-theme='dark'] .bg-amber-50,
[data-theme='dark'] .bg-amber-100 {
  background-color: rgba(245, 158, 11, 0.22) !important;
  color: #fde68a !important;
  border-color: rgba(251, 191, 36, 0.38) !important;
}
"""

globals_file.write_text(css_code + visibility_css, encoding="utf-8")

# ==============================================================================
# 2. UPDATE SIDEBAR TAB VECTOR & BANNER VISIBILITY IN FRONTEND/APP/PAGE.TSX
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

# Make active SidebarTabVector inherit currentColor so icons are always sharp against any active button fill
code = code.replace(
    "const p = active ? '#ffffff' : c.primary;\n  const s = active ? '#fde68a' : c.secondary;",
    "const p = active ? 'currentColor' : c.primary;\n  const s = active ? 'currentColor' : c.secondary;",
    1,
)

# Ensure active SidebarTabVector icon pill has subtle contrast ring
code = code.replace(
    "style={{ backgroundColor: active ? 'rgba(255,255,255,0.18)' : c.softBg }}",
    "style={{ backgroundColor: active ? 'rgba(128,128,128,0.16)' : c.softBg }}",
    1,
)

# Ensure Top Welcome Banner uses `var(--zs-surface)` in solid mode so it matches every theme's exact Light/Dark contrast
code = code.replace(
    "surfaceFinish === 'solid'\n                  ? zehraTheme === 'dark'\n                    ? '#191817'\n                    : '#ffffff'",
    "surfaceFinish === 'solid'\n                  ? 'var(--zs-surface)'",
    1,
)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: High-contrast visibility, readable typography, and theme-wide contrast applied!")
