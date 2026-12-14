import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
globals_file = root / "frontend" / "app" / "globals.css"
page_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.caret_fix.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.caret_fix.bak"))

# ==============================================================================
# 1. UPDATE FRONTEND/APP/GLOBALS.CSS (CARET, CURSOR & DARK-MODE BADGE CONTRAST)
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
caret_marker = "/* === ZEHRA STUDIO CARET & CURSOR POLISH === */"
if caret_marker in css_code:
    css_code = css_code.split(caret_marker)[0].rstrip()

caret_and_polish_css = r"""

/* === ZEHRA STUDIO CARET & CURSOR POLISH === */
*,
*::before,
*::after {
  caret-color: transparent !important;
}

input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="file"]):not([type="range"]),
textarea,
[contenteditable="true"] {
  caret-color: #db2777 !important;
  cursor: text !important;
  user-select: text !important;
}

[data-theme='dark'] input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="file"]):not([type="range"]),
[data-theme='dark'] textarea,
[data-theme='dark'] [contenteditable="true"] {
  caret-color: #f472b6 !important;
}

button,
[role="button"],
a,
select,
label,
aside,
nav,
h1,
h2,
h3,
h4 {
  user-select: none;
}

button,
[role="button"],
a,
select {
  cursor: pointer;
}

p,
span,
div,
li {
  cursor: default;
}

/* Seamless inner input inside custom dropdown shells in Dark Mode */
[data-theme='dark'] .zs-main-workspace .zs-dropdown-shell input {
  background-color: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

/* Crisp Dark Mode contrast for frosted header pills & sidebar count badges */
[data-theme='dark'] .bg-white\/80,
[data-theme='dark'] .bg-white\/85 {
  background-color: #261c3d !important;
  color: #f8f4ff !important;
  border-color: rgba(244, 114, 182, 0.32) !important;
}

[data-theme='dark'] aside span.rounded-full,
[data-theme='dark'] .bg-indigo-100,
[data-theme='dark'] .bg-slate-100 {
  background-color: #2b2045 !important;
  color: #f5d0fe !important;
}
"""
globals_file.write_text(css_code + caret_and_polish_css, encoding="utf-8")

# ==============================================================================
# 2. COMPLETE SIDEBAR "Z / ZEHRA STUDIO" MONOGRAM IN FRONTEND/APP/PAGE.TSX
# ==============================================================================
code = page_file.read_text(encoding="utf-8")

code = re.sub(r">\s*CA\s*<", ">Z<", code)
code = re.sub(r">\s*Career Agent\s*<", ">Zehra Studio<", code)

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Fixed blinking text caret across the website and polished Dark Mode badges & sidebar!")
