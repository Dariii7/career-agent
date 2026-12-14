import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.themestore.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.themestore.bak"))

# ==============================================================================
# 1. CREATE CUSTOM SVG VECTOR ARTWORK IN FRONTEND/PUBLIC/IMAGES/
# ==============================================================================
christmas_tree_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 210" fill="none">
  <defs>
    <linearGradient id="treeTier1" x1="40" y1="30" x2="140" y2="170" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#86efac"/>
      <stop offset="55%" stop-color="#34d399"/>
      <stop offset="100%" stop-color="#059669"/>
    </linearGradient>
    <linearGradient id="treeStar" x1="78" y1="8" x2="102" y2="34" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fef08a"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
  </defs>
  <!-- Soft Snowy Base -->
  <ellipse cx="90" cy="192" rx="64" ry="12" fill="#e0f2fe" opacity="0.85"/>
  <!-- Tree Trunk -->
  <rect x="78" y="164" width="24" height="26" rx="6" fill="#b45309"/>
  <!-- Layered Evergreen Tiers -->
  <path d="M90 88L32 166H148L90 88Z" fill="url(#treeTier1)"/>
  <path d="M90 56L44 124H136L90 56Z" fill="#6ee7b7"/>
  <path d="M90 28L56 84H124L90 28Z" fill="#a7f3d0"/>
  <!-- Delicate Garland Ribbons -->
  <path d="M58 106C76 116 104 116 122 106" stroke="#fef3c7" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="4 4"/>
  <path d="M46 144C72 156 108 156 134 144" stroke="#fbcfe8" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="4 4"/>
  <!-- Pastel Ornaments -->
  <circle cx="76" cy="70" r="5" fill="#fda4af"/>
  <circle cx="104" cy="74" r="4.5" fill="#c4b5fd"/>
  <circle cx="66" cy="112" r="5.5" fill="#fde68a"/>
  <circle cx="94" cy="102" r="5" fill="#93c5fd"/>
  <circle cx="114" cy="114" r="5" fill="#fda4af"/>
  <circle cx="56" cy="150" r="6" fill="#c4b5fd"/>
  <circle cx="88" cy="142" r="5.5" fill="#fda4af"/>
  <circle cx="122" cy="150" r="6" fill="#fde68a"/>
  <!-- Golden Topper Star -->
  <path d="M90 8L94.2 17.5L104.5 18.8L96.8 25.8L98.8 36L90 30.8L81.2 36L83.2 25.8L75.5 18.8L85.8 17.5L90 8Z" fill="url(#treeStar)"/>
</svg>
"""
(public_images_dir / "theme-christmas-tree.svg").write_text(christmas_tree_svg, encoding="utf-8")

santa_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 190" fill="none">
  <!-- Soft Frost Halo -->
  <circle cx="90" cy="98" r="76" fill="#e0f2fe" opacity="0.55"/>
  <!-- Santa Red-Coral Coat -->
  <path d="M44 166C44 136 64 120 90 120C116 120 136 136 136 166H44Z" fill="#fb7185"/>
  <rect x="83" y="122" width="14" height="44" rx="5" fill="#fff1f2"/>
  <rect x="46" y="148" width="88" height="10" rx="5" fill="#334155"/>
  <rect x="81" y="145" width="18" height="16" rx="4" stroke="#fbbf24" stroke-width="2.5" fill="#fef3c7"/>
  <!-- Waving Hand -->
  <circle cx="142" cy="126" r="11" fill="#fb7185"/>
  <circle cx="146" cy="118" r="8" fill="#ffe4e6"/>
  <!-- Face -->
  <circle cx="90" cy="84" r="28" fill="#fed7aa"/>
  <!-- Rosy Cheeks & Eyes -->
  <circle cx="76" cy="88" r="4.5" fill="#fda4af" opacity="0.75"/>
  <circle cx="104" cy="88" r="4.5" fill="#fda4af" opacity="0.75"/>
  <circle cx="80" cy="78" r="2.8" fill="#1e293b"/>
  <circle cx="100" cy="78" r="2.8" fill="#1e293b"/>
  <circle cx="90" cy="84" r="4" fill="#fb7185"/>
  <!-- Fluffy White Beard & Mustache -->
  <path d="M60 88C58 114 72 130 90 130C108 130 122 114 120 88C114 96 102 98 90 98C78 98 66 96 60 88Z" fill="#ffffff"/>
  <path d="M72 93C78 88 86 89 90 94C94 89 102 88 108 93C103 100 94 100 90 96C86 100 77 100 72 93Z" fill="#f8fafc"/>
  <!-- Santa Hat -->
  <path d="M60 66C64 40 84 26 112 32C126 35 136 46 140 58L124 64C118 54 106 50 92 52L60 66Z" fill="#fb7185"/>
  <rect x="56" y="60" width="68" height="14" rx="7" fill="#ffffff"/>
  <circle cx="142" cy="60" r="9" fill="#ffffff"/>
  <!-- Sparkles -->
  <path d="M36 46L38 52L44 54L38 56L36 62L34 56L28 54L34 52L36 46Z" fill="#fbbf24"/>
  <path d="M148 28L149.8 33.2L155 35L149.8 36.8L148 42L146.2 36.8L141 35L146.2 33.2L148 28Z" fill="#38bdf8"/>
</svg>
"""
(public_images_dir / "theme-santa.svg").write_text(santa_svg, encoding="utf-8")

spiderman_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180" fill="none">
  <defs>
    <linearGradient id="spideySuit" x1="35" y1="25" x2="145" y2="155" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#f43f5e"/>
      <stop offset="55%" stop-color="#e11d48"/>
      <stop offset="100%" stop-color="#2563eb"/>
    </linearGradient>
    <linearGradient id="spideyAura" x1="20" y1="20" x2="160" y2="160" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fecdd3" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#bfdbfe" stop-opacity="0.55"/>
    </linearGradient>
  </defs>
  <!-- Soft Spider-Verse Aura & Web Rings -->
  <circle cx="90" cy="90" r="80" fill="url(#spideyAura)"/>
  <circle cx="90" cy="90" r="68" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4 4" opacity="0.6"/>
  <circle cx="90" cy="90" r="54" stroke="#94a3b8" stroke-width="1" stroke-dasharray="3 3" opacity="0.5"/>
  <!-- Silk Thread from Top -->
  <line x1="90" y1="0" x2="90" y2="30" stroke="#cbd5e1" stroke-width="2"/>
  <!-- Stylized Spider-Man Mask -->
  <path d="M90 28C62 28 44 48 44 78C44 114 66 146 90 154C114 146 136 114 136 78C136 48 118 28 90 28Z" fill="url(#spideySuit)" stroke="#1e293b" stroke-width="2.5"/>
  <!-- Subtle Web Lines on Mask -->
  <line x1="90" y1="28" x2="90" y2="154" stroke="#881337" stroke-width="1.4" opacity="0.55"/>
  <line x1="48" y1="62" x2="132" y2="108" stroke="#881337" stroke-width="1.3" opacity="0.45"/>
  <line x1="132" y1="62" x2="48" y2="108" stroke="#881337" stroke-width="1.3" opacity="0.45"/>
  <path d="M54 52C74 62 106 62 126 52" stroke="#881337" stroke-width="1.3" opacity="0.45"/>
  <path d="M52 114C74 104 106 104 128 114" stroke="#881337" stroke-width="1.3" opacity="0.45"/>
  <!-- Expressive Spider-Man Lenses -->
  <path d="M53 76C58 63 74 64 83 80C76 92 58 92 53 76Z" fill="#ffffff" stroke="#0f172a" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M127 76C122 63 106 64 97 80C104 92 122 92 127 76Z" fill="#ffffff" stroke="#0f172a" stroke-width="3.5" stroke-linejoin="round"/>
  <!-- Little Spider Emblem Below -->
  <circle cx="90" cy="126" r="4" fill="#0f172a"/>
  <path d="M82 120L87 125M98 120L93 125M80 127H86M94 127H100M82 134L87 129M98 134L93 129" stroke="#0f172a" stroke-width="1.6" stroke-linecap="round"/>
</svg>
"""
(public_images_dir / "theme-spiderman.svg").write_text(spiderman_svg, encoding="utf-8")

spring_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" fill="none">
  <circle cx="80" cy="80" r="68" fill="#fce7f3" opacity="0.45"/>
  <path d="M40 124C64 96 92 68 122 38" stroke="#6ee7b7" stroke-width="4" stroke-linecap="round"/>
  <circle cx="72" cy="78" r="14" fill="#fbcfe8"/>
  <circle cx="88" cy="78" r="14" fill="#f9a8d4"/>
  <circle cx="80" cy="64" r="14" fill="#fbcfe8"/>
  <circle cx="80" cy="92" r="14" fill="#f9a8d4"/>
  <circle cx="80" cy="78" r="7" fill="#fde047"/>
  <circle cx="114" cy="48" r="9" fill="#ddd6fe"/>
  <circle cx="52" cy="108" r="10" fill="#a7f3d0"/>
</svg>
"""
(public_images_dir / "theme-spring.svg").write_text(spring_svg, encoding="utf-8")

summer_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" fill="none">
  <circle cx="80" cy="80" r="68" fill="#fef3c7" opacity="0.55"/>
  <circle cx="80" cy="74" r="28" fill="#fcd34d"/>
  <path d="M28 118C48 108 68 126 88 116C108 106 122 122 134 116" stroke="#7dd3fc" stroke-width="5" stroke-linecap="round"/>
  <path d="M36 132C54 124 72 138 90 130C108 122 120 134 128 130" stroke="#bae6fd" stroke-width="4" stroke-linecap="round"/>
</svg>
"""
(public_images_dir / "theme-summer.svg").write_text(summer_svg, encoding="utf-8")

autumn_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" fill="none">
  <circle cx="80" cy="80" r="68" fill="#ffedd5" opacity="0.55"/>
  <path d="M80 34L94 60L122 56L104 80L116 106L88 98L80 124L72 98L44 106L56 80L38 56L66 60L80 34Z" fill="#fdba74"/>
  <line x1="80" y1="62" x2="80" y2="136" stroke="#c2410c" stroke-width="3" stroke-linecap="round"/>
</svg>
"""
(public_images_dir / "theme-autumn.svg").write_text(autumn_svg, encoding="utf-8")

# ==============================================================================
# 2. UPDATE FRONTEND/APP/GLOBALS.CSS WITH SOFT PASTEL SYSTEM + SEASONAL/SPIDER-MAN THEMES
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
ts_marker = "/* === ZEHRA STUDIO SOFT PASTEL & SEASONAL THEME STORE === */"
if ts_marker in css_code:
    css_code = css_code.split(ts_marker)[0].rstrip()

soft_pastel_and_seasonal_css = r"""

/* === ZEHRA STUDIO SOFT PASTEL & SEASONAL THEME STORE === */
:root {
  --zs-accent: #9b87c7;
  --zs-accent-2: #7da6c8;
  --zs-accent-soft: rgba(155, 135, 199, 0.14);
  --zs-accent-border: rgba(155, 135, 199, 0.28);
  --zs-btn-grad: linear-gradient(120deg, #a78bfa 0%, #818cf8 52%, #7dd3fc 100%);
  --zs-btn-text: #ffffff;
}

/* Soften all loud hot-pink Tailwind classes across the studio into gentle pastels */
[data-theme='light'] .bg-pink-50,
[data-theme='light'] .bg-pink-50\/70,
[data-theme='light'] .bg-pink-50\/80 {
  background-color: var(--zs-accent-soft) !important;
}
[data-theme='light'] .bg-pink-100 {
  background-color: rgba(155, 135, 199, 0.22) !important;
}
[data-theme='light'] .border-pink-200,
[data-theme='light'] .border-pink-200\/70,
[data-theme='light'] .border-pink-200\/80,
[data-theme='light'] .border-pink-300,
[data-theme='light'] .border-pink-400 {
  border-color: var(--zs-accent-border) !important;
}
[data-theme='light'] .text-pink-500,
[data-theme='light'] .text-pink-600,
[data-theme='light'] .text-pink-700,
[data-theme='light'] .text-pink-800,
[data-theme='light'] .text-pink-900 {
  color: var(--zs-accent) !important;
}

[data-theme='dark'] .border-pink-200,
[data-theme='dark'] .border-pink-200\/70,
[data-theme='dark'] .border-pink-200\/80,
[data-theme='dark'] .border-pink-300,
[data-theme='dark'] .border-pink-400 {
  border-color: var(--zs-accent-border) !important;
}
[data-theme='dark'] .text-pink-500,
[data-theme='dark'] .text-pink-600,
[data-theme='dark'] .text-pink-700,
[data-theme='dark'] .text-pink-800 {
  color: var(--zs-accent-2) !important;
}

/* 1. SOFT PASTEL ATELIER (Default Calm Lavender-Sage-Blush Pastel) */
[data-studio-theme='pastel'][data-theme='light'] {
  --zs-bg: #f3eff7 !important;
  --zs-surface: #fbf9fd !important;
  --zs-surface-soft: #eae4f2 !important;
  --zs-sidebar: #f6f2fa !important;
  --zs-border: rgba(148, 130, 184, 0.22) !important;
  --zs-accent: #8b76b8 !important;
  --zs-accent-2: #769fb6 !important;
  --zs-accent-soft: rgba(167, 139, 250, 0.13) !important;
  --zs-accent-border: rgba(167, 139, 250, 0.28) !important;
  --zs-btn-grad: linear-gradient(120deg, #9d8ec7 0%, #89a8d6 55%, #8ec5b7 100%) !important;
}
[data-studio-theme='pastel'][data-theme='dark'] {
  --zs-bg: #100e18 !important;
  --zs-surface: #181524 !important;
  --zs-surface-soft: #211d30 !important;
  --zs-sidebar: #14111f !important;
  --zs-border: rgba(167, 139, 250, 0.22) !important;
  --zs-accent: #c4b5fd !important;
  --zs-accent-2: #99f6e4 !important;
  --zs-btn-grad: linear-gradient(120deg, #7c69b5 0%, #5b82b8 55%, #569e8e 100%) !important;
}

/* 2. DECEMBER WINTER & CHRISTMAS THEME (Frosty Pastel Ice-Blue, Pine & Cranberry) */
[data-studio-theme='winter'][data-theme='light'] {
  --zs-bg: #edf4fa !important;
  --zs-surface: #f8fbff !important;
  --zs-surface-soft: #e2edf7 !important;
  --zs-sidebar: #f1f7fc !important;
  --zs-border: rgba(100, 149, 196, 0.24) !important;
  --zs-accent: #3b7ea1 !important;
  --zs-accent-2: #c96478 !important;
  --zs-accent-soft: rgba(125, 211, 252, 0.16) !important;
  --zs-accent-border: rgba(59, 126, 161, 0.26) !important;
  --zs-btn-grad: linear-gradient(120deg, #4b8fb3 0%, #5ea394 55%, #d47a8c 100%) !important;
}
[data-studio-theme='winter'][data-theme='dark'] {
  --zs-bg: #0b121c !important;
  --zs-surface: #121c2b !important;
  --zs-surface-soft: #19263a !important;
  --zs-sidebar: #0e1724 !important;
  --zs-border: rgba(125, 211, 252, 0.22) !important;
  --zs-accent: #7dd3fc !important;
  --zs-accent-2: #fda4af !important;
  --zs-btn-grad: linear-gradient(120deg, #2d6f94 0%, #3b8274 55%, #b8566a 100%) !important;
}

/* 3. SPIDER-MAN: SPIDER-VERSE STUDIO THEME (Dedicated for Zehra) */
[data-studio-theme='spiderman'][data-theme='light'] {
  --zs-bg: #eef2f9 !important;
  --zs-surface: #f9fbff !important;
  --zs-surface-soft: #e3e9f5 !important;
  --zs-sidebar: #f2f5fc !important;
  --zs-border: rgba(59, 108, 183, 0.24) !important;
  --zs-accent: #c94a63 !important;
  --zs-accent-2: #3b6cb7 !important;
  --zs-accent-soft: rgba(244, 63, 94, 0.10) !important;
  --zs-accent-border: rgba(59, 108, 183, 0.28) !important;
  --zs-btn-grad: linear-gradient(120deg, #d6566f 0%, #4b79c2 100%) !important;
}
[data-studio-theme='spiderman'][data-theme='dark'] {
  --zs-bg: #0b0f1d !important;
  --zs-surface: #13192e !important;
  --zs-surface-soft: #1b2340 !important;
  --zs-sidebar: #0e1324 !important;
  --zs-border: rgba(96, 165, 250, 0.24) !important;
  --zs-accent: #fb7185 !important;
  --zs-accent-2: #60a5fa !important;
  --zs-btn-grad: linear-gradient(120deg, #be3b56 0%, #2d5da8 100%) !important;
}

/* 4. SPRING BLOSSOM THEME */
[data-studio-theme='spring'][data-theme='light'] {
  --zs-bg: #eff6f2 !important;
  --zs-surface: #fafdfb !important;
  --zs-surface-soft: #e2efe8 !important;
  --zs-sidebar: #f3faf6 !important;
  --zs-border: rgba(92, 158, 128, 0.24) !important;
  --zs-accent: #4e9174 !important;
  --zs-accent-2: #c47d96 !important;
  --zs-accent-soft: rgba(110, 231, 183, 0.16) !important;
  --zs-accent-border: rgba(78, 145, 116, 0.26) !important;
  --zs-btn-grad: linear-gradient(120deg, #5da385 0%, #8fb8d6 55%, #d18ea6 100%) !important;
}
[data-studio-theme='spring'][data-theme='dark'] {
  --zs-bg: #0c1512 !important;
  --zs-surface: #13211c !important;
  --zs-surface-soft: #1b2e27 !important;
  --zs-sidebar: #0f1a16 !important;
  --zs-border: rgba(110, 231, 183, 0.22) !important;
  --zs-accent: #6ee7b7 !important;
  --zs-accent-2: #f9a8d4 !important;
  --zs-btn-grad: linear-gradient(120deg, #3a7d60 0%, #527c9c 55%, #a35d76 100%) !important;
}

/* 5. SUMMER SUNBEAM THEME */
[data-studio-theme='summer'][data-theme='light'] {
  --zs-bg: #f7f3eb !important;
  --zs-surface: #fdfbf7 !important;
  --zs-surface-soft: #eee8dc !important;
  --zs-sidebar: #f9f6ef !important;
  --zs-border: rgba(196, 149, 88, 0.24) !important;
  --zs-accent: #b88246 !important;
  --zs-accent-2: #5b96b5 !important;
  --zs-accent-soft: rgba(251, 191, 36, 0.14) !important;
  --zs-accent-border: rgba(184, 130, 70, 0.26) !important;
  --zs-btn-grad: linear-gradient(120deg, #d19a5a 0%, #6ba3bf 100%) !important;
}
[data-studio-theme='summer'][data-theme='dark'] {
  --zs-bg: #15120c !important;
  --zs-surface: #201b13 !important;
  --zs-surface-soft: #2b2419 !important;
  --zs-sidebar: #1a160f !important;
  --zs-border: rgba(251, 191, 36, 0.22) !important;
  --zs-accent: #fcd34d !important;
  --zs-accent-2: #7dd3fc !important;
  --zs-btn-grad: linear-gradient(120deg, #9e6f38 0%, #3d7591 100%) !important;
}

/* 6. AUTUMN MAPLE THEME */
[data-studio-theme='autumn'][data-theme='light'] {
  --zs-bg: #f6efe9 !important;
  --zs-surface: #fcf9f6 !important;
  --zs-surface-soft: #ece1d8 !important;
  --zs-sidebar: #f8f2ed !important;
  --zs-border: rgba(184, 115, 86, 0.24) !important;
  --zs-accent: #b5684c !important;
  --zs-accent-2: #8a73a8 !important;
  --zs-accent-soft: rgba(251, 146, 60, 0.14) !important;
  --zs-accent-border: rgba(181, 104, 76, 0.26) !important;
  --zs-btn-grad: linear-gradient(120deg, #c7795c 0%, #9b82ba 100%) !important;
}
[data-studio-theme='autumn'][data-theme='dark'] {
  --zs-bg: #16100d !important;
  --zs-surface: #211814 !important;
  --zs-surface-soft: #2d211b !important;
  --zs-sidebar: #1b1310 !important;
  --zs-border: rgba(251, 146, 60, 0.22) !important;
  --zs-accent: #fdba74 !important;
  --zs-accent-2: #c4b5fd !important;
  --zs-btn-grad: linear-gradient(120deg, #9c573e 0%, #6d588a 100%) !important;
}

/* Apply studio theme surface tokens cleanly */
[data-studio-theme] body,
[data-studio-theme] .bg-slate-50,
[data-studio-theme] .bg-gray-50 {
  background-color: var(--zs-bg) !important;
}
[data-studio-theme] .bg-white,
[data-studio-theme] .bg-white\/95,
[data-studio-theme] .bg-white\/90 {
  background-color: var(--zs-surface) !important;
}
[data-studio-theme] aside {
  background-color: var(--zs-sidebar) !important;
}
[data-studio-theme] .zs-pastel-btn {
  background: var(--zs-btn-grad) !important;
  color: var(--zs-btn-text) !important;
  border: none !important;
}

/* Gentle Full-Screen Snowfall & Seasonal Floating Animations (Zero Click Interference) */
@keyframes zsSnowFall {
  0% {
    transform: translate3d(0, -8vh, 0) rotate(0deg);
    opacity: 0;
  }
  12% {
    opacity: 0.9;
  }
  88% {
    opacity: 0.85;
  }
  100% {
    transform: translate3d(26px, 106vh, 0) rotate(360deg);
    opacity: 0;
  }
}

@keyframes zsSantaFloat {
  0%, 100% {
    transform: translateY(0px) rotate(-1.5deg);
  }
  50% {
    transform: translateY(-6px) rotate(1.5deg);
  }
}

.zs-snowflake {
  position: fixed;
  top: -5vh;
  pointer-events: none;
  user-select: none;
  z-index: 40;
  animation-name: zsSnowFall;
  animation-timing-function: linear;
  animation-iteration-count: infinite;
}

.zs-santa-float {
  animation: zsSantaFloat 4.8s ease-in-out infinite;
}
"""
globals_file.write_text(css_code + soft_pastel_and_seasonal_css, encoding="utf-8")

# ==============================================================================
# 3. UPDATE FRONTEND/APP/PAGE.TSX (SOFT PASTELS + THEME STORE + WINTER/SPIDERMAN)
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

# 3a. Soften loud hot-pink Tailwind button/badge strings across page.tsx into soft pastel classes
code = code.replace(
    "bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 text-white",
    "zs-pastel-btn text-white",
)
code = code.replace(
    "bg-gradient-to-r from-pink-600 to-purple-600 text-white",
    "zs-pastel-btn text-white",
)
code = code.replace(
    "bg-gradient-to-r from-pink-500 to-purple-600 text-white",
    "zs-pastel-btn text-white",
)
code = code.replace(
    "from-pink-600 via-purple-600 to-amber-600",
    "from-violet-600 via-sky-600 to-rose-500",
)

# 3b. Add Theme Store state, Season Auto-Detection, Snowfall Particles & Theme Catalog
if "studioThemeMode" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if not active_tab_line:
        raise RuntimeError("Could not locate activeTab state declaration in frontend/app/page.tsx")

    theme_store_state_code = r"""
  type StudioThemeId = 'pastel' | 'winter' | 'spiderman' | 'spring' | 'summer' | 'autumn';
  const [studioThemeMode, setStudioThemeMode] = useState<'auto' | StudioThemeId>('auto');
  const [resolvedStudioTheme, setResolvedStudioTheme] = useState<StudioThemeId>('winter');
  const [themeStoreOpen, setThemeStoreOpen] = useState<boolean>(false);

  const getSeasonThemeForMonth = (monthIndex0: number): StudioThemeId => {
    // Dec (11), Jan (0), Feb (1) -> Winter & December Holiday
    if (monthIndex0 === 11 || monthIndex0 === 0 || monthIndex0 === 1) return 'winter';
    // Mar (2), Apr (3), May (4) -> Spring Blossom
    if (monthIndex0 >= 2 && monthIndex0 <= 4) return 'spring';
    // Jun (5), Jul (6), Aug (7) -> Summer Sunbeam
    if (monthIndex0 >= 5 && monthIndex0 <= 7) return 'summer';
    // Sep (8), Oct (9), Nov (10) -> Autumn Maple
    return 'autumn';
  };

  useEffect(() => {
    const now = new Date();
    const seasonalDefault = getSeasonThemeForMonth(now.getMonth());
    try {
      const savedMode = window.localStorage.getItem('zehra_studio_theme_store_mode') as
        | 'auto'
        | StudioThemeId
        | null;
      const modeToApply = savedMode || 'auto';
      setStudioThemeMode(modeToApply);
      const effective: StudioThemeId = modeToApply === 'auto' ? seasonalDefault : modeToApply;
      setResolvedStudioTheme(effective);
      document.documentElement.setAttribute('data-studio-theme', effective);
    } catch {
      setResolvedStudioTheme(seasonalDefault);
      document.documentElement.setAttribute('data-studio-theme', seasonalDefault);
    }
  }, []);

  const applyStudioTheme = (nextMode: 'auto' | StudioThemeId) => {
    setStudioThemeMode(nextMode);
    const now = new Date();
    const effective: StudioThemeId =
      nextMode === 'auto' ? getSeasonThemeForMonth(now.getMonth()) : nextMode;
    setResolvedStudioTheme(effective);
    try {
      window.localStorage.setItem('zehra_studio_theme_store_mode', nextMode);
      document.documentElement.setAttribute('data-studio-theme', effective);
    } catch {
      // Ignore storage error
    }
    const labels: Record<string, string> = {
      auto: `Auto-Season Enabled (${effective.toUpperCase()}) ✨`,
      winter: 'December Winter, Snowfall & Santa Theme ❄️🎄🎅',
      spiderman: 'Spider-Man: Spider-Verse Edition Activated 🕷️🕸️',
      pastel: 'Soft Pastel Atelier Activated 🌸',
      spring: 'Spring Blossom Pastel Activated 🌷',
      summer: 'Summer Sunbeam Pastel Activated ☀️',
      autumn: 'Autumn Maple Pastel Activated 🍁',
    };
    showPopup('success', labels[nextMode] || 'Theme updated!', 'Zehra Theme Store');
  };

  const ZEHRA_THEME_STORE_ITEMS: Array<{
    id: StudioThemeId;
    name: string;
    badge: string;
    subtitle: string;
    vectorSrc: string;
    swatches: string[];
  }> = [
    {
      id: 'winter',
      name: 'December Winter & Santa',
      badge: 'Current Season • Dec',
      subtitle: 'Gentle snowfall across the website, decorated Christmas tree & Santa vectors in soft frost-blue pastels.',
      vectorSrc: '/images/theme-christmas-tree.svg',
      swatches: ['#edf4fa', '#7dd3fc', '#34d399', '#fda4af'],
    },
    {
      id: 'spiderman',
      name: 'Spider-Man • Spider-Verse',
      badge: "Zehra's Favorite 🕷️",
      subtitle: 'Custom Spider-Man mask & web vectors with soft crimson-coral and Spider-Verse cobalt accents.',
      vectorSrc: '/images/theme-spiderman.svg',
      swatches: ['#eef2f9', '#fb7185', '#60a5fa', '#cbd5e1'],
    },
    {
      id: 'pastel',
      name: 'Soft Pastel Atelier',
      badge: 'Calm & Airy',
      subtitle: 'Soothing lavender mist, sage, and powder blue with zero harsh neon glare.',
      vectorSrc: '/images/zehra-crest.svg',
      swatches: ['#f3eff7', '#c4b5fd', '#99f6e4', '#bae6fd'],
    },
    {
      id: 'spring',
      name: 'Spring Cherry Blossom',
      badge: 'Mar – May Season',
      subtitle: 'Soft sage leaves and pastel blossom petals for a fresh botanical workspace.',
      vectorSrc: '/images/theme-spring.svg',
      swatches: ['#eff6f2', '#6ee7b7', '#fbcfe8', '#fde047'],
    },
    {
      id: 'summer',
      name: 'Summer Sunbeam & Breeze',
      badge: 'Jun – Aug Season',
      subtitle: 'Warm apricot cream, golden sunbeams, and sky-blue coastal pastels.',
      vectorSrc: '/images/theme-summer.svg',
      swatches: ['#f7f3eb', '#fcd34d', '#7dd3fc', '#fed7aa'],
    },
    {
      id: 'autumn',
      name: 'Autumn Maple Latte',
      badge: 'Sep – Nov Season',
      subtitle: 'Cozy oat-latte surfaces with muted terracotta peach and soft plum accents.',
      vectorSrc: '/images/theme-autumn.svg',
      swatches: ['#f6efe9', '#fdba74', '#c4b5fd', '#fed7aa'],
    },
  ];

  // Deterministic snowflake coordinates (zero SSR hydration mismatch)
  const ZEHRA_SNOWFLAKES = [
    { left: '4%', size: 14, dur: '11s', delay: '0s', char: '❄' },
    { left: '11%', size: 10, dur: '14s', delay: '2s', char: '❅' },
    { left: '19%', size: 16, dur: '12s', delay: '4s', char: '❆' },
    { left: '27%', size: 11, dur: '15s', delay: '1s', char: '❄' },
    { left: '35%', size: 15, dur: '13s', delay: '5s', char: '❅' },
    { left: '43%', size: 10, dur: '16s', delay: '3s', char: '•' },
    { left: '51%', size: 16, dur: '11.5s', delay: '6s', char: '❄' },
    { left: '59%', size: 12, dur: '14.5s', delay: '2.5s', char: '❆' },
    { left: '67%', size: 15, dur: '12.5s', delay: '4.5s', char: '❅' },
    { left: '75%', size: 11, dur: '15.5s', delay: '1.5s', char: '❄' },
    { left: '83%', size: 16, dur: '13.5s', delay: '3.5s', char: '❆' },
    { left: '91%', size: 12, dur: '12s', delay: '5.5s', char: '❄' },
    { left: '96%', size: 10, dur: '14s', delay: '0.8s', char: '❅' },
  ];
"""
    pos = active_tab_line.end()
    code = code[:pos] + theme_store_state_code + code[pos:]

# 3c. Add "🎨 Theme Store" Button in Sidebar right above Midnight Dark / Rose Light toggle
theme_btn_anchor = "onClick={toggleZehraTheme}"
idx_theme_btn = code.find(theme_btn_anchor)
if idx_theme_btn != -1 and "setThemeStoreOpen(true)" not in code:
    open_theme_btn = code.rfind("<button", 0, idx_theme_btn)
    if open_theme_btn != -1:
        theme_store_sidebar_btn = r"""<button
            type="button"
            onClick={() => setThemeStoreOpen(true)}
            className="w-full mb-2 flex items-center justify-between px-3.5 py-2.5 rounded-2xl border border-slate-200 bg-white/80 text-xs font-bold hover:scale-[1.01] transition-all shadow-2xs"
          >
            <span className="flex items-center gap-2">
              <span>{resolvedStudioTheme === 'spiderman' ? '🕷️' : resolvedStudioTheme === 'winter' ? '🎄' : '🎨'}</span>
              <span>Theme Store</span>
            </span>
            <span className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 text-[10px] font-extrabold capitalize">
              {studioThemeMode === 'auto' ? `Auto • ${resolvedStudioTheme}` : resolvedStudioTheme}
            </span>
          </button>

          """
        code = code[:open_theme_btn] + theme_store_sidebar_btn + code[open_theme_btn:]

# 3d. Soften Top Welcome Banner background & add Theme Store trigger + active theme vector
old_banner_style = re.compile(
    r"style=\{\{\s*background:\s*zehraTheme === 'dark'\s*\?\s*'linear-gradient\(120deg, #251538 0%, #3b1749 48%, #1e1b4b 100%\)'\s*:\s*'linear-gradient\(120deg, #fff1f7 0%, #f5f0ff 52%, #fffbeb 100%\)',\s*\}\}",
    re.DOTALL,
)
soft_banner_style = """style={{
              background:
                resolvedStudioTheme === 'spiderman'
                  ? zehraTheme === 'dark'
                    ? 'linear-gradient(125deg, #161d36 0%, #2b1829 52%, #131c33 100%)'
                    : 'linear-gradient(125deg, #f3f6fc 0%, #fdf2f4 52%, #eef4ff 100%)'
                  : resolvedStudioTheme === 'winter'
                  ? zehraTheme === 'dark'
                    ? 'linear-gradient(125deg, #102033 0%, #172b3a 52%, #1f1b2e 100%)'
                    : 'linear-gradient(125deg, #eef6fc 0%, #f2faf7 52%, #fdf4f6 100%)'
                  : zehraTheme === 'dark'
                  ? 'linear-gradient(125deg, #1a162b 0%, #221d36 52%, #162229 100%)'
                  : 'linear-gradient(125deg, #f5f1fa 0%, #eef6f8 52%, #f4f9f5 100%)',
            }}"""
if old_banner_style.search(code):
    code = old_banner_style.sub(soft_banner_style, code, count=1)

# Add Theme Store button + active seasonal/Spider-Man vector emblem inside the top banner action group
if "onClick={toggleZehraTheme}" in code and "🎨 Theme Store" not in code:
    banner_theme_btn_anchor = "onClick={toggleZehraTheme}"
    second_occ = code.find(banner_theme_btn_anchor, code.find(banner_theme_btn_anchor) + 20)
    if second_occ != -1:
        b_open = code.rfind("<button", 0, second_occ)
        if b_open != -1:
            banner_store_btn = r"""<div className="flex items-center gap-2 mr-1">
                {resolvedStudioTheme === 'winter' && (
                  <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-2xl bg-white/75 border border-sky-200/70">
                    <img src="/images/theme-christmas-tree.svg" alt="Christmas Tree" className="w-8 h-8 object-contain" />
                    <img src="/images/theme-santa.svg" alt="Santa" className="w-8 h-8 object-contain zs-santa-float" />
                  </div>
                )}
                {resolvedStudioTheme === 'spiderman' && (
                  <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-2xl bg-white/75 border border-blue-200/70">
                    <img src="/images/theme-spiderman.svg" alt="Spider-Man" className="w-8 h-8 object-contain zs-santa-float" />
                    <span className="text-[11px] font-extrabold text-rose-600">Spider-Verse</span>
                  </div>
                )}
                {resolvedStudioTheme === 'spring' && (
                  <img src="/images/theme-spring.svg" alt="Spring Blossom" className="w-9 h-9 object-contain" />
                )}
                {resolvedStudioTheme === 'summer' && (
                  <img src="/images/theme-summer.svg" alt="Summer Sun" className="w-9 h-9 object-contain" />
                )}
                {resolvedStudioTheme === 'autumn' && (
                  <img src="/images/theme-autumn.svg" alt="Autumn Maple" className="w-9 h-9 object-contain" />
                )}
              </div>

              <button
                type="button"
                onClick={() => setThemeStoreOpen(true)}
                className="px-3.5 py-2.5 rounded-2xl bg-white/85 border border-slate-200 text-xs font-bold hover:scale-[1.02] transition-all shadow-2xs"
              >
                🎨 Theme Store
              </button>

              """
            code = code[:b_open] + banner_store_btn + code[b_open:]

# 3e. Inject Global Non-Blocking Snowfall, Christmas Tree & Santa / Spider-Man Corner Vectors + Theme Store Modal
#     right before the closing `</div>` of the root workspace container
if "ZEHRA GLOBAL SEASONAL & SPIDER-MAN OVERLAY" not in code:
    # Locate the end of the main component return block
    last_div_close = code.rfind("    </div>\n  );\n}")
    if last_div_close == -1:
        last_div_close = code.rfind("</div>")

    if last_div_close != -1:
        overlay_and_modal_jsx = r"""
      {/* ZEHRA GLOBAL SEASONAL & SPIDER-MAN OVERLAY (NON-BLOCKING POINTER-EVENTS-NONE) */}
      {resolvedStudioTheme === 'winter' && (
        <>
          <div aria-hidden="true" className="fixed inset-0 pointer-events-none overflow-hidden z-40">
            {ZEHRA_SNOWFLAKES.map((sf, idx) => (
              <span
                key={idx}
                style={{
                  left: sf.left,
                  fontSize: `${sf.size}px`,
                  animationDuration: sf.dur,
                  animationDelay: sf.delay,
                  color: zehraTheme === 'dark' ? '#e0f2fe' : '#7dd3fc',
                  textShadow: '0 1px 4px rgba(14, 116, 144, 0.25)',
                }}
                className="zs-snowflake"
              >
                {sf.char}
              </span>
            ))}
          </div>

          {/* Festive Bottom-Left Christmas Tree & Santa Vector Scene */}
          <div
            aria-hidden="true"
            className="fixed bottom-3 left-3 z-30 pointer-events-none hidden sm:flex items-end gap-1 opacity-95"
          >
            <img
              src="/images/theme-christmas-tree.svg"
              alt=""
              className="w-16 h-20 object-contain drop-shadow-sm"
            />
            <img
              src="/images/theme-santa.svg"
              alt=""
              className="w-16 h-16 object-contain zs-santa-float drop-shadow-sm -ml-2"
            />
          </div>
        </>
      )}

      {resolvedStudioTheme === 'spiderman' && (
        <>
          {/* Subtle Geometric Spider-Web Corner Filigree */}
          <svg
            aria-hidden="true"
            viewBox="0 0 160 160"
            className="fixed top-0 right-0 w-36 h-36 pointer-events-none z-30 opacity-30"
            fill="none"
          >
            <path d="M160 0L40 40M160 0L70 90M160 0L120 120M160 0L0 15M160 0L145 160" stroke="#64748b" strokeWidth="1.2" />
            <path d="M120 10C125 32 138 45 155 50" stroke="#64748b" strokeWidth="1.2" />
            <path d="M85 18C95 55 115 75 150 85" stroke="#64748b" strokeWidth="1.2" />
            <path d="M50 28C68 80 95 105 142 120" stroke="#64748b" strokeWidth="1.2" />
          </svg>

          {/* Swinging Spider-Man Vector Emblem */}
          <div
            aria-hidden="true"
            className="fixed bottom-3 left-4 z-30 pointer-events-none hidden sm:flex items-center gap-2"
          >
            <img
              src="/images/theme-spiderman.svg"
              alt=""
              className="w-16 h-16 object-contain zs-santa-float drop-shadow-sm"
            />
          </div>
        </>
      )}

      {/* ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL */}
      {themeStoreOpen && (
        <div
          onClick={() => setThemeStoreOpen(false)}
          className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-xs flex items-center justify-center p-4"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-4xl max-h-[88vh] overflow-y-auto rounded-3xl bg-white border border-slate-200 p-6 md:p-7 shadow-2xl space-y-5"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <span className="text-[11px] font-extrabold uppercase tracking-[0.2em] text-indigo-600">
                  Zehra Studio • Personalization
                </span>
                <h2 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight">
                  🎨 Seasonal &amp; Spider-Verse Theme Store
                </h2>
                <p className="text-xs md:text-sm text-slate-500 mt-1">
                  Soft pastel palettes that adapt automatically with the seasons—plus a custom Spider-Man edition made for Zehra.
                </p>
              </div>

              <button
                type="button"
                onClick={() => setThemeStoreOpen(false)}
                className="px-3.5 py-2 rounded-xl border border-slate-200 bg-slate-50 text-xs font-bold hover:bg-slate-100"
              >
                Close ✕
              </button>
            </div>

            {/* Auto-Season Banner Control + Light/Dark Switch */}
            <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div className="space-y-0.5">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-extrabold">🗓️ Auto-Season Theme Sync</span>
                  <span className="px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-700 text-[10px] font-extrabold">
                    {studioThemeMode === 'auto' ? 'ACTIVE (DEC WINTER)' : 'MANUAL'}
                  </span>
                </div>
                <p className="text-xs text-slate-500">
                  Automatically switches between December Winter (Snowfall &amp; Santa), Spring Blossom, Summer Sunbeam, and Autumn Maple.
                </p>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <button
                  type="button"
                  onClick={toggleZehraTheme}
                  className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold"
                >
                  {zehraTheme === 'light' ? '🌙 Dark Mode' : '☀️ Light Mode'}
                </button>
                <button
                  type="button"
                  onClick={() => applyStudioTheme('auto')}
                  className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                    studioThemeMode === 'auto'
                      ? 'zs-pastel-btn text-white shadow-sm'
                      : 'border border-slate-200 bg-white text-slate-700 hover:bg-slate-100'
                  }`}
                >
                  {studioThemeMode === 'auto' ? '✓ Auto-Season On' : 'Enable Auto-Season'}
                </button>
              </div>
            </div>

            {/* Theme Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {ZEHRA_THEME_STORE_ITEMS.map((item) => {
                const isSelected = resolvedStudioTheme === item.id;
                return (
                  <div
                    key={item.id}
                    className={`rounded-2xl border p-4 flex flex-col justify-between gap-3 transition-all ${
                      isSelected
                        ? 'ring-2 ring-indigo-500 border-indigo-400 bg-indigo-50/30'
                        : 'border-slate-200 bg-white hover:border-indigo-300'
                    }`}
                  >
                    <div className="space-y-2.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 text-[10px] font-extrabold">
                          {item.badge}
                        </span>
                        <div className="flex items-center gap-1">
                          {item.swatches.map((hex) => (
                            <span
                              key={hex}
                              style={{ backgroundColor: hex }}
                              className="w-3.5 h-3.5 rounded-full border border-slate-300/80"
                            />
                          ))}
                        </div>
                      </div>

                      <div className="h-24 rounded-xl bg-slate-50/90 border border-slate-200/70 flex items-center justify-center p-2">
                        <img
                          src={item.vectorSrc}
                          alt={item.name}
                          className="h-20 w-auto object-contain"
                        />
                      </div>

                      <div>
                        <h3 className="font-zehra-display text-base font-bold">
                          {item.name}
                        </h3>
                        <p className="text-xs text-slate-500 leading-relaxed mt-1">
                          {item.subtitle}
                        </p>
                      </div>
                    </div>

                    <button
                      type="button"
                      onClick={() => applyStudioTheme(item.id)}
                      className={`w-full py-2.5 rounded-xl text-xs font-bold transition-all ${
                        isSelected
                          ? 'zs-pastel-btn text-white shadow-xs'
                          : 'border border-slate-200 bg-slate-50 text-slate-800 hover:bg-indigo-50'
                      }`}
                    >
                      {isSelected ? '✓ Active Theme' : `Apply ${item.name.split('•')[0].trim()}`}
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
"""
        code = code[:last_div_close] + overlay_and_modal_jsx + code[last_div_close:]
        print("Injected Global December Snowfall, Christmas Tree, Santa, Spider-Man vectors, and Theme Store modal!")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Soft pastels, Seasonal Theme Store, December Snowfall/Santa/Tree & Spider-Man theme installed!")
