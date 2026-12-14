import shutil
from pathlib import Path

globals_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\globals.css")
shutil.copy2(globals_file, globals_file.with_suffix(".css.low_glare.bak"))

css_code = globals_file.read_text(encoding="utf-8")
marker = "/* === ZEHRA STUDIO LOW-GLARE EYE-COMFORT OVERRIDE === */"
if marker in css_code:
    css_code = css_code.split(marker)[0].rstrip()

low_glare_css = r"""

/* === ZEHRA STUDIO LOW-GLARE EYE-COMFORT OVERRIDE === */

/* 1. Soft, Warm Low-Glare Light Theme (Replaces Stark White Glare) */
[data-theme='light'] {
  --zs-bg: #efe6ee !important;
  --zs-surface: #faf5f9 !important;
  --zs-surface-soft: #e7dce6 !important;
  --zs-sidebar: #f5edf4 !important;
  --zs-border: rgba(157, 23, 77, 0.16) !important;
  --zs-text-primary: #241934 !important;
  --zs-text-secondary: #534469 !important;
  --zs-text-muted: #7c6c94 !important;
  --zs-input-bg: #fdf9fc !important;
}

[data-theme='light'] body,
[data-theme='light'] .bg-slate-50,
[data-theme='light'] .bg-gray-50 {
  background-color: #efe6ee !important;
}

[data-theme='light'] .bg-white,
[data-theme='light'] .bg-white\/95,
[data-theme='light'] .bg-white\/90 {
  background-color: #faf5f9 !important;
}

[data-theme='light'] .bg-slate-100,
[data-theme='light'] .bg-slate-200,
[data-theme='light'] .bg-slate-200\/70,
[data-theme='light'] .bg-slate-200\/80,
[data-theme='light'] .bg-gray-100,
[data-theme='light'] .bg-gray-200 {
  background-color: #e6dce5 !important;
}

/* 2. Deep Low-Glare Dark Theme (Eliminates All Bright Gray Kanban Columns & Pills) */
[data-theme='dark'] {
  --zs-bg: #0c0914 !important;
  --zs-surface: #151122 !important;
  --zs-surface-soft: #1d172e !important;
  --zs-sidebar: #110d1c !important;
  --zs-border: rgba(244, 114, 182, 0.20) !important;
  --zs-text-primary: #ede7f6 !important;
  --zs-text-secondary: #bfb2d6 !important;
  --zs-text-muted: #8c7ca8 !important;
  --zs-input-bg: #1a1429 !important;
}

[data-theme='dark'] body,
[data-theme='dark'] .bg-slate-50,
[data-theme='dark'] .bg-gray-50,
[data-theme='dark'] .bg-zinc-50,
[data-theme='dark'] .bg-neutral-50 {
  background-color: #0c0914 !important;
}

[data-theme='dark'] .bg-slate-100,
[data-theme='dark'] .bg-slate-100\/70,
[data-theme='dark'] .bg-slate-100\/80,
[data-theme='dark'] .bg-slate-200,
[data-theme='dark'] .bg-slate-200\/60,
[data-theme='dark'] .bg-slate-200\/70,
[data-theme='dark'] .bg-slate-200\/80,
[data-theme='dark'] .bg-gray-100,
[data-theme='dark'] .bg-gray-200,
[data-theme='dark'] .bg-zinc-100,
[data-theme='dark'] .bg-zinc-200,
[data-theme='dark'] .bg-neutral-100,
[data-theme='dark'] .bg-neutral-200 {
  background-color: #191428 !important;
  border-color: rgba(244, 114, 182, 0.18) !important;
}

[data-theme='dark'] .bg-white,
[data-theme='dark'] .bg-white\/95,
[data-theme='dark'] .bg-white\/90 {
  background-color: #151122 !important;
}

/* Soften bright pastel badges & buttons inside Dark Mode cards */
[data-theme='dark'] .bg-amber-50,
[data-theme='dark'] .bg-amber-100 {
  background-color: rgba(245, 158, 11, 0.16) !important;
  color: #fcd34d !important;
}

[data-theme='dark'] .bg-sky-50,
[data-theme='dark'] .bg-sky-100,
[data-theme='dark'] .bg-blue-50,
[data-theme='dark'] .bg-blue-100 {
  background-color: rgba(56, 189, 248, 0.16) !important;
  color: #bae6fd !important;
}

[data-theme='dark'] .bg-emerald-50,
[data-theme='dark'] .bg-emerald-100,
[data-theme='dark'] .bg-green-50,
[data-theme='dark'] .bg-green-100 {
  background-color: rgba(16, 185, 129, 0.16) !important;
  color: #a7f3d0 !important;
}

[data-theme='dark'] .bg-pink-50,
[data-theme='dark'] .bg-pink-50\/70,
[data-theme='dark'] .bg-pink-100,
[data-theme='dark'] .bg-purple-50,
[data-theme='dark'] .bg-purple-100 {
  background-color: rgba(236, 72, 153, 0.16) !important;
  color: #fbcfe8 !important;
}
"""

globals_file.write_text(css_code + low_glare_css, encoding="utf-8")
print("SUCCESS: Low-glare Dark & Light background palette applied across all boards and cards!")
