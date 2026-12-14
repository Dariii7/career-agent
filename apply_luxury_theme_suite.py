import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.luxury_suite.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.luxury_suite.bak"))

# ==============================================================================
# 1. REPLACE CARTOON SVGS WITH MINIMALIST ARCHITECTURAL & EDITORIAL LINE-ART
# ==============================================================================
crest_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" fill="none">
  <defs>
    <linearGradient id="zsLuxGrad" x1="16" y1="16" x2="104" y2="104" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#be6a87"/>
      <stop offset="55%" stop-color="#7c6fae"/>
      <stop offset="100%" stop-color="#5d7ea8"/>
    </linearGradient>
  </defs>
  <circle cx="60" cy="60" r="52" stroke="url(#zsLuxGrad)" stroke-width="1.8"/>
  <circle cx="60" cy="60" r="45" stroke="url(#zsLuxGrad)" stroke-width="0.9" stroke-dasharray="2 3" opacity="0.65"/>
  <path d="M42 41H78L42 79H78" stroke="url(#zsLuxGrad)" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="60" cy="22" r="2" fill="#be6a87"/>
  <circle cx="60" cy="98" r="2" fill="#7c6fae"/>
</svg>
"""
(public_images_dir / "zehra-crest.svg").write_text(crest_svg, encoding="utf-8")

winter_emblem_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 140" fill="none">
  <defs>
    <linearGradient id="frostLine" x1="20" y1="20" x2="120" y2="120" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#6488b5"/>
      <stop offset="50%" stop-color="#8b7bb8"/>
      <stop offset="100%" stop-color="#be6a87"/>
    </linearGradient>
  </defs>
  <circle cx="70" cy="70" r="56" stroke="url(#frostLine)" stroke-width="1.2" opacity="0.45"/>
  <circle cx="70" cy="70" r="42" stroke="url(#frostLine)" stroke-width="0.9" stroke-dasharray="3 3" opacity="0.4"/>
  <!-- Architectural Geometric Crystal -->
  <line x1="70" y1="24" x2="70" y2="116" stroke="url(#frostLine)" stroke-width="1.8" stroke-linecap="round"/>
  <line x1="24" y1="70" x2="116" y2="70" stroke="url(#frostLine)" stroke-width="1.8" stroke-linecap="round"/>
  <line x1="37" y1="37" x2="103" y2="103" stroke="url(#frostLine)" stroke-width="1.5" stroke-linecap="round"/>
  <line x1="103" y1="37" x2="37" y2="103" stroke="url(#frostLine)" stroke-width="1.5" stroke-linecap="round"/>
  <polygon points="70,48 92,70 70,92 48,70" stroke="url(#frostLine)" stroke-width="1.5" fill="none"/>
  <circle cx="70" cy="70" r="5" fill="#8b7bb8" opacity="0.7"/>
</svg>
"""
(public_images_dir / "theme-christmas-tree.svg").write_text(winter_emblem_svg, encoding="utf-8")
(public_images_dir / "theme-santa.svg").write_text(winter_emblem_svg, encoding="utf-8")

spider_editorial_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 140" fill="none">
  <defs>
    <linearGradient id="spideyNoirGrad" x1="20" y1="20" x2="120" y2="120" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#be3e5b"/>
      <stop offset="55%" stop-color="#6b5ca5"/>
      <stop offset="100%" stop-color="#355c9c"/>
    </linearGradient>
  </defs>
  <!-- Architectural Spider-Web Geometry -->
  <circle cx="70" cy="70" r="56" stroke="url(#spideyNoirGrad)" stroke-width="1.4" opacity="0.6"/>
  <circle cx="70" cy="70" r="41" stroke="url(#spideyNoirGrad)" stroke-width="1.1" opacity="0.45"/>
  <circle cx="70" cy="70" r="26" stroke="url(#spideyNoirGrad)" stroke-width="1" opacity="0.35"/>
  <line x1="70" y1="14" x2="70" y2="126" stroke="url(#spideyNoirGrad)" stroke-width="1.1" opacity="0.5"/>
  <line x1="14" y1="70" x2="126" y2="70" stroke="url(#spideyNoirGrad)" stroke-width="1.1" opacity="0.5"/>
  <line x1="30" y1="30" x2="110" y2="110" stroke="url(#spideyNoirGrad)" stroke-width="1.1" opacity="0.5"/>
  <line x1="110" y1="30" x2="30" y2="110" stroke="url(#spideyNoirGrad)" stroke-width="1.1" opacity="0.5"/>
  <!-- Minimalist Couture Spider Emblem -->
  <ellipse cx="70" cy="74" rx="7" ry="10" fill="url(#spideyNoirGrad)"/>
  <circle cx="70" cy="60" r="4.5" fill="#be3e5b"/>
  <path d="M63 66C52 60 47 52 46 44M77 66C88 60 93 52 94 44M62 72C49 70 43 66 39 60M78 72C91 70 97 66 101 60M63 78C50 82 44 88 41 96M77 78C90 82 96 88 99 96M65 83C56 91 53 99 52 107M75 83C84 91 87 99 88 107" stroke="url(#spideyNoirGrad)" stroke-width="1.6" stroke-linecap="round"/>
</svg>
"""
(public_images_dir / "theme-spiderman.svg").write_text(spider_editorial_svg, encoding="utf-8")

velvet_rose_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 140" fill="none">
  <defs>
    <linearGradient id="velvetGrad" x1="25" y1="25" x2="115" y2="115" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#c0738b"/>
      <stop offset="100%" stop-color="#8b6fa8"/>
    </linearGradient>
  </defs>
  <circle cx="70" cy="70" r="54" stroke="url(#velvetGrad)" stroke-width="1.3" opacity="0.55"/>
  <path d="M70 30C84 48 84 92 70 110C56 92 56 48 70 30Z" stroke="url(#velvetGrad)" stroke-width="1.5"/>
  <path d="M30 70C48 56 92 56 110 70C92 84 48 84 30 70Z" stroke="url(#velvetGrad)" stroke-width="1.5"/>
  <circle cx="70" cy="70" r="6" fill="#c0738b" opacity="0.75"/>
</svg>
"""
(public_images_dir / "theme-spring.svg").write_text(velvet_rose_svg, encoding="utf-8")
(public_images_dir / "theme-summer.svg").write_text(velvet_rose_svg, encoding="utf-8")
(public_images_dir / "theme-autumn.svg").write_text(velvet_rose_svg, encoding="utf-8")

# ==============================================================================
# 2. UPDATE FRONTEND/APP/GLOBALS.CSS — ZERO GREEN GRADIENTS, LUXURY PALETTES
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
ts_marker = "/* === ZEHRA STUDIO SOFT PASTEL & SEASONAL THEME STORE === */"
if ts_marker in css_code:
    css_code = css_code.split(ts_marker)[0].rstrip()

luxury_theme_css = r"""

/* === ZEHRA STUDIO SOFT PASTEL & SEASONAL THEME STORE === */
:root {
  --zs-accent: #7a6aa8;
  --zs-accent-2: #b56582;
  --zs-accent-soft: rgba(122, 106, 168, 0.12);
  --zs-accent-border: rgba(122, 106, 168, 0.24);
  --zs-btn-grad: linear-gradient(125deg, #8b74b8 0%, #6d82bd 100%);
  --zs-btn-text: #ffffff;
}

/* Harmonize legacy utility classes with active luxury palette */
[data-theme='light'] .bg-pink-50,
[data-theme='light'] .bg-pink-50\/70,
[data-theme='light'] .bg-pink-50\/80 {
  background-color: var(--zs-accent-soft) !important;
}
[data-theme='light'] .bg-pink-100 {
  background-color: rgba(122, 106, 168, 0.18) !important;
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

/* 1. DECEMBER FROST & SILVER (Current Season — Zero Green, Crisp Periwinkle & Dusty Rose) */
[data-studio-theme='winter'][data-theme='light'] {
  --zs-bg: #eef2f8 !important;
  --zs-surface: #f9fbfe !important;
  --zs-surface-soft: #e4eaf3 !important;
  --zs-sidebar: #f3f6fb !important;
  --zs-border: rgba(103, 125, 168, 0.22) !important;
  --zs-accent: #5672a8 !important;
  --zs-accent-2: #b36682 !important;
  --zs-accent-soft: rgba(103, 125, 168, 0.12) !important;
  --zs-accent-border: rgba(103, 125, 168, 0.25) !important;
  --zs-btn-grad: linear-gradient(125deg, #647fb5 0%, #8b74b8 55%, #b86c88 100%) !important;
}
[data-studio-theme='winter'][data-theme='dark'] {
  --zs-bg: #0c101a !important;
  --zs-surface: #141a29 !important;
  --zs-surface-soft: #1c2438 !important;
  --zs-sidebar: #0f1421 !important;
  --zs-border: rgba(148, 172, 219, 0.20) !important;
  --zs-accent: #9bb4e8 !important;
  --zs-accent-2: #e29ab5 !important;
  --zs-btn-grad: linear-gradient(125deg, #476299 0%, #6d589c 55%, #99526e 100%) !important;
}

/* 2. SPIDER-VERSE NOIR & CRIMSON (Zehra's Signature Spider-Man Edition) */
[data-studio-theme='spiderman'][data-theme='light'] {
  --zs-bg: #eef1f7 !important;
  --zs-surface: #fafbfe !important;
  --zs-surface-soft: #e3e8f2 !important;
  --zs-sidebar: #f2f5fb !important;
  --zs-border: rgba(65, 95, 158, 0.22) !important;
  --zs-accent: #b8425c !important;
  --zs-accent-2: #3d5f9e !important;
  --zs-accent-soft: rgba(184, 66, 92, 0.10) !important;
  --zs-accent-border: rgba(65, 95, 158, 0.25) !important;
  --zs-btn-grad: linear-gradient(125deg, #bd4862 0%, #4466a6 100%) !important;
}
[data-studio-theme='spiderman'][data-theme='dark'] {
  --zs-bg: #0a0e19 !important;
  --zs-surface: #121829 !important;
  --zs-surface-soft: #1a2238 !important;
  --zs-sidebar: #0d1220 !important;
  --zs-border: rgba(110, 148, 224, 0.22) !important;
  --zs-accent: #e8748d !important;
  --zs-accent-2: #7da3eb !important;
  --zs-btn-grad: linear-gradient(125deg, #a3364f 0%, #345491 100%) !important;
}

/* 3. VELVET ROSE & CASHMERE (Editorial Rose-Mauve & Plum) */
[data-studio-theme='velvet'][data-theme='light'] {
  --zs-bg: #f4eef3 !important;
  --zs-surface: #fcf9fb !important;
  --zs-surface-soft: #eae0e8 !important;
  --zs-sidebar: #f7f1f6 !important;
  --zs-border: rgba(163, 110, 140, 0.22) !important;
  --zs-accent: #a65c7a !important;
  --zs-accent-2: #7b6aa6 !important;
  --zs-accent-soft: rgba(166, 92, 122, 0.11) !important;
  --zs-accent-border: rgba(166, 92, 122, 0.25) !important;
  --zs-btn-grad: linear-gradient(125deg, #b36886 0%, #8370ad 100%) !important;
}
[data-studio-theme='velvet'][data-theme='dark'] {
  --zs-bg: #130d14 !important;
  --zs-surface: #1c141e !important;
  --zs-surface-soft: #261b29 !important;
  --zs-sidebar: #161018 !important;
  --zs-border: rgba(212, 148, 178, 0.20) !important;
  --zs-accent: #df9ab6 !important;
  --zs-accent-2: #bba8e3 !important;
  --zs-btn-grad: linear-gradient(125deg, #914d69 0%, #65538f 100%) !important;
}

/* 4. FRENCH LAVENDER & MIST (Calm Violet-Slate) */
[data-studio-theme='lavender'][data-theme='light'] {
  --zs-bg: #f1eff7 !important;
  --zs-surface: #faf9fd !important;
  --zs-surface-soft: #e6e2f0 !important;
  --zs-sidebar: #f5f3fa !important;
  --zs-border: rgba(130, 116, 173, 0.22) !important;
  --zs-accent: #7868a8 !important;
  --zs-accent-2: #6482b0 !important;
  --zs-accent-soft: rgba(120, 104, 168, 0.12) !important;
  --zs-accent-border: rgba(120, 104, 168, 0.25) !important;
  --zs-btn-grad: linear-gradient(125deg, #8676b8 0%, #6d8ab8 100%) !important;
}
[data-studio-theme='lavender'][data-theme='dark'] {
  --zs-bg: #0f0d17 !important;
  --zs-surface: #171424 !important;
  --zs-surface-soft: #201c30 !important;
  --zs-sidebar: #12101c !important;
  --zs-border: rgba(169, 154, 219, 0.20) !important;
  --zs-accent: #beb0eb !important;
  --zs-accent-2: #9db8e3 !important;
  --zs-btn-grad: linear-gradient(125deg, #685899 0%, #4e6b99 100%) !important;
}

/* 5. WARM CASHMERE & ROSEWOOD (Golden Hour Champagne) */
[data-studio-theme='cashmere'][data-theme='light'] {
  --zs-bg: #f5f0eb !important;
  --zs-surface: #fcfaf7 !important;
  --zs-surface-soft: #ebe3db !important;
  --zs-sidebar: #f8f4ef !important;
  --zs-border: rgba(166, 128, 106, 0.22) !important;
  --zs-accent: #9e6e58 !important;
  --zs-accent-2: #8c6b8e !important;
  --zs-accent-soft: rgba(158, 110, 88, 0.11) !important;
  --zs-accent-border: rgba(158, 110, 88, 0.25) !important;
  --zs-btn-grad: linear-gradient(125deg, #ab7963 0%, #947296 100%) !important;
}
[data-studio-theme='cashmere'][data-theme='dark'] {
  --zs-bg: #14100d !important;
  --zs-surface: #1f1915 !important;
  --zs-surface-soft: #2b231d !important;
  --zs-sidebar: #181310 !important;
  --zs-border: rgba(214, 174, 152, 0.20) !important;
  --zs-accent: #d9ae98 !important;
  --zs-accent-2: #c9a7cc !important;
  --zs-btn-grad: linear-gradient(125deg, #8a5e4a 0%, #735675 100%) !important;
}

/* Apply active studio surface & button gradients cleanly */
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

/* Whisper-faint ambient winter frost motes (zero click interference) */
@keyframes zsFrostDrift {
  0% {
    transform: translate3d(0, -6vh, 0);
    opacity: 0;
  }
  18% {
    opacity: 0.42;
  }
  82% {
    opacity: 0.35;
  }
  100% {
    transform: translate3d(18px, 104vh, 0);
    opacity: 0;
  }
}

.zs-snowflake {
  position: fixed;
  top: -4vh;
  pointer-events: none;
  user-select: none;
  z-index: 25;
  animation-name: zsFrostDrift;
  animation-timing-function: linear;
  animation-iteration-count: infinite;
}
"""
globals_file.write_text(css_code + luxury_theme_css, encoding="utf-8")

# ==============================================================================
# 3. UPDATE FRONTEND/APP/PAGE.TSX — CLEAN EDITORIAL THEME SUITE & NO STICKERS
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

# 3a. Replace the previous Theme Store state & catalog with the 5 refined luxury themes
old_ts_block_re = re.compile(
    r"type StudioThemeId = .*?const ZEHRA_SNOWFLAKES = \[.*?\];",
    re.DOTALL,
)

refined_ts_block = r"""type StudioThemeId = 'winter' | 'spiderman' | 'velvet' | 'lavender' | 'cashmere';
  const [studioThemeMode, setStudioThemeMode] = useState<'auto' | StudioThemeId>('auto');
  const [resolvedStudioTheme, setResolvedStudioTheme] = useState<StudioThemeId>('winter');
  const [themeStoreOpen, setThemeStoreOpen] = useState<boolean>(false);

  const getSeasonThemeForMonth = (monthIndex0: number): StudioThemeId => {
    if (monthIndex0 === 11 || monthIndex0 === 0 || monthIndex0 === 1) return 'winter';
    if (monthIndex0 >= 2 && monthIndex0 <= 4) return 'lavender';
    if (monthIndex0 >= 5 && monthIndex0 <= 7) return 'cashmere';
    return 'velvet';
  };

  useEffect(() => {
    const now = new Date();
    const seasonalDefault = getSeasonThemeForMonth(now.getMonth());
    try {
      const savedMode = window.localStorage.getItem('zehra_studio_theme_store_v2') as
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
      window.localStorage.setItem('zehra_studio_theme_store_v2', nextMode);
      document.documentElement.setAttribute('data-studio-theme', effective);
    } catch {
      // Ignore storage error
    }
    const labels: Record<string, string> = {
      auto: `Auto-Season Sync Enabled (${effective.toUpperCase()}) ✨`,
      winter: 'December Frost & Silver Edition Applied ❄️',
      spiderman: 'Spider-Verse Noir & Crimson Edition Applied 🕷️',
      velvet: 'Velvet Rose & Cashmere Edition Applied 🌸',
      lavender: 'French Lavender & Mist Edition Applied 💜',
      cashmere: 'Warm Cashmere & Rosewood Edition Applied ✨',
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
      name: 'December Frost & Silver',
      badge: 'Current Season • Dec',
      subtitle: 'Glacial pearl surfaces, periwinkle-slate accents, and whisper-faint winter frost motes.',
      vectorSrc: '/images/theme-christmas-tree.svg',
      swatches: ['#eef2f8', '#647fb5', '#8b74b8', '#b86c88'],
    },
    {
      id: 'spiderman',
      name: 'Spider-Verse Noir & Crimson',
      badge: "Zehra's Signature 🕷️",
      subtitle: 'Architectural spider-web linework with velvet crimson-rose and midnight sapphire tones.',
      vectorSrc: '/images/theme-spiderman.svg',
      swatches: ['#eef1f7', '#bd4862', '#4466a6', '#1a2238'],
    },
    {
      id: 'velvet',
      name: 'Velvet Rose & Cashmere',
      badge: 'Editorial Couture',
      subtitle: 'Warm alabaster canvas paired with muted dusty rose-mauve and soft plum.',
      vectorSrc: '/images/theme-spring.svg',
      swatches: ['#f4eef3', '#b36886', '#8370ad', '#eae0e8'],
    },
    {
      id: 'lavender',
      name: 'French Lavender & Mist',
      badge: 'Calm & Serene',
      subtitle: 'Airy pale lavender, dove slate, and soft iris for effortless long-session focus.',
      vectorSrc: '/images/zehra-crest.svg',
      swatches: ['#f1eff7', '#8676b8', '#6d8ab8', '#e6e2f0'],
    },
    {
      id: 'cashmere',
      name: 'Warm Cashmere & Rosewood',
      badge: 'Golden Hour',
      subtitle: 'Creamy oat-linen surfaces with warm rosewood-bronze and muted plum accents.',
      vectorSrc: '/images/theme-autumn.svg',
      swatches: ['#f5f0eb', '#ab7963', '#947296', '#ebe3db'],
    },
  ];

  // Subtle ambient frost motes (delicate dots, zero emojis)
  const ZEHRA_SNOWFLAKES = [
    { left: '6%', size: 5, dur: '14s', delay: '0s', char: '•' },
    { left: '16%', size: 4, dur: '17s', delay: '2.5s', char: '•' },
    { left: '28%', size: 6, dur: '15s', delay: '4.5s', char: '•' },
    { left: '41%', size: 4, dur: '18s', delay: '1.5s', char: '•' },
    { left: '54%', size: 5, dur: '16s', delay: '5.5s', char: '•' },
    { left: '66%', size: 4, dur: '19s', delay: '3s', char: '•' },
    { left: '78%', size: 6, dur: '15.5s', delay: '6s', char: '•' },
    { left: '89%', size: 5, dur: '17.5s', delay: '2s', char: '•' },
  ];"""

if old_ts_block_re.search(code):
    code = old_ts_block_re.sub(refined_ts_block, code, count=1)
    print("Updated Theme Store catalog to refined luxury themes with zero green gradients.")

# 3b. Fix the sidebar top-left logo so it uses the sleek ZehraCrestLogo instead of the green-gradient `Z` circle
sidebar_z_circle_re = re.compile(
    r'<div[^>]*>\s*Z\s*</div>',
    re.DOTALL,
)
if sidebar_z_circle_re.search(code):
    code = sidebar_z_circle_re.sub('<ZehraCrestLogo size={42} />', code, count=1)
    print("Replaced sidebar green-gradient Z circle with crisp ZehraCrestLogo.")

# 3c. Clean up Top Welcome Banner: remove cartoon Christmas tree / Santa / Spider-Man icon box
#     and replace with a sleek, minimal editorial theme badge
old_banner_icons_re = re.compile(
    r'<div className="flex items-center gap-2 mr-1">.*?</div>\s*(?=<button\s+type="button"\s+onClick=\{\(\) => setThemeStoreOpen\(true\)\})',
    re.DOTALL,
)
clean_banner_pill = r"""<span className="hidden xl:inline-flex items-center gap-1.5 px-3 py-2 rounded-2xl bg-white/75 border border-slate-200/80 text-[11px] font-semibold text-slate-600">
                <span className="w-2 h-2 rounded-full zs-pastel-btn" />
                <span>
                  {resolvedStudioTheme === 'spiderman'
                    ? 'Spider-Verse Noir'
                    : resolvedStudioTheme === 'winter'
                    ? 'December Frost'
                    : resolvedStudioTheme === 'velvet'
                    ? 'Velvet Rose'
                    : resolvedStudioTheme === 'lavender'
                    ? 'French Lavender'
                    : 'Warm Cashmere'}
                </span>
              </span>

              """
if old_banner_icons_re.search(code):
    code = old_banner_icons_re.sub(clean_banner_pill, code, count=1)

# 3d. Remove the floating bottom-left Santa/Tree & Spider-Man stickers completely so nothing overlaps the sidebar!
old_overlay_re = re.compile(
    r"\{\s*/\*\s*ZEHRA GLOBAL SEASONAL & SPIDER-MAN OVERLAY.*?\{\s*/\*\s*ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL\s*\*/\s*\}",
    re.DOTALL,
)
clean_subtle_overlay = r"""{/* AMBIENT WINTER FROST & ARCHITECTURAL WEB FILIGREE (ZERO STICKERS, ZERO OVERLAP) */}
      {resolvedStudioTheme === 'winter' && (
        <div aria-hidden="true" className="fixed inset-0 pointer-events-none overflow-hidden z-20">
          {ZEHRA_SNOWFLAKES.map((sf, idx) => (
            <span
              key={idx}
              style={{
                left: sf.left,
                fontSize: `${sf.size * 2.2}px`,
                animationDuration: sf.dur,
                animationDelay: sf.delay,
                color: zehraTheme === 'dark' ? 'rgba(186, 214, 255, 0.35)' : 'rgba(100, 127, 181, 0.32)',
              }}
              className="zs-snowflake"
            >
              {sf.char}
            </span>
          ))}
        </div>
      )}

      {resolvedStudioTheme === 'spiderman' && (
        <svg
          aria-hidden="true"
          viewBox="0 0 180 180"
          className="fixed top-0 right-0 w-40 h-40 pointer-events-none z-20 opacity-20"
          fill="none"
        >
          <path d="M180 0L45 45M180 0L80 100M180 0L135 135M180 0L0 18M180 0L162 180" stroke="#64748b" strokeWidth="1" />
          <path d="M135 12C140 36 155 50 174 56" stroke="#64748b" strokeWidth="1" />
          <path d="M96 20C108 62 130 84 168 96" stroke="#64748b" strokeWidth="1" />
          <path d="M56 32C76 90 106 118 158 135" stroke="#64748b" strokeWidth="1" />
        </svg>
      )}

      {/* ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL */}"""

if old_overlay_re.search(code):
    code = old_overlay_re.sub(clean_subtle_overlay, code, count=1)
    print("Removed floating corner stickers and replaced with whisper-subtle architectural accents.")

# 3e. Update the Theme Store Modal header text to remove green-related descriptions
code = code.replace(
    "Automatically switches between December Winter (Snowfall &amp; Santa), Spring Blossom, Summer Sunbeam, and Autumn Maple.",
    "Automatically adapts across December Frost, French Lavender, Warm Cashmere, and Velvet Rose—or lock in your Spider-Verse Noir edition anytime.",
)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Refined luxury theme suite installed with zero childish vectors and zero green gradients!")
