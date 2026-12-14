import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.moonlit_xmas.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.moonlit_xmas.bak"))

# ==============================================================================
# 1. CREATE MOONLIT CHRISTMAS SCENE & THEME STORE CARD SVG ARTWORK
# ==============================================================================
moonlit_scene_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" fill="none">
  <defs>
    <!-- Deep Midnight Starry Sky -->
    <linearGradient id="mlSky" x1="800" y1="0" x2="800" y2="900" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#050817"/>
      <stop offset="42%" stop-color="#0d1538"/>
      <stop offset="78%" stop-color="#172354"/>
      <stop offset="100%" stop-color="#0c1330"/>
    </linearGradient>

    <!-- Soft Vertical Moonlight Rays -->
    <linearGradient id="mlRay" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#bae6fd" stop-opacity="0.14"/>
      <stop offset="65%" stop-color="#93c5fd" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="#93c5fd" stop-opacity="0"/>
    </linearGradient>

    <!-- Luminous Full Moon Halo & Disc -->
    <radialGradient id="mlMoonHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e0f2fe" stop-opacity="0.95"/>
      <stop offset="28%" stop-color="#bae6fd" stop-opacity="0.55"/>
      <stop offset="62%" stop-color="#60a5fa" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#3b82f6" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="mlMoonDisc" cx="42%" cy="38%" r="58%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#e0f2fe"/>
      <stop offset="85%" stop-color="#bae6fd"/>
      <stop offset="100%" stop-color="#93c5fd"/>
    </radialGradient>

    <!-- Sparkling Ice-Blue Christmas Tree Gradients -->
    <radialGradient id="mlTreeAura" cx="50%" cy="52%" r="50%">
      <stop offset="0%" stop-color="#bae6fd" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#60a5fa" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#1d4ed8" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="mlTreeSilverBlue" x1="1150" y1="260" x2="1420" y2="760" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#f0f9ff"/>
      <stop offset="35%" stop-color="#bae6fd"/>
      <stop offset="72%" stop-color="#7dd3fc"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
    <linearGradient id="mlTreeShadowBlue" x1="1150" y1="300" x2="1420" y2="760" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#60a5fa"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </linearGradient>

    <!-- Rolling Moonlit Snowdrifts -->
    <linearGradient id="mlSnowBack" x1="800" y1="690" x2="800" y2="900" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#273970" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#111a3d" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="mlSnowMid" x1="800" y1="735" x2="800" y2="900" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#4c6ba8" stop-opacity="0.65"/>
      <stop offset="55%" stop-color="#25366b" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#0f1738" stop-opacity="0.98"/>
    </linearGradient>
    <linearGradient id="mlSnowFront" x1="800" y1="780" x2="800" y2="900" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#bae6fd" stop-opacity="0.48"/>
      <stop offset="40%" stop-color="#6488c7" stop-opacity="0.68"/>
      <stop offset="100%" stop-color="#16224d" stop-opacity="0.98"/>
    </linearGradient>

    <!-- Warm Village Candlelight Glow -->
    <radialGradient id="mlVillageGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef3c7" stop-opacity="1"/>
      <stop offset="45%" stop-color="#f59e0b" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- 1. Midnight Starry Sky -->
  <rect width="1600" height="900" fill="url(#mlSky)"/>

  <!-- 2. Atmospheric Moonlight Beams -->
  <polygon points="420,0 560,0 640,680 340,680" fill="url(#mlRay)"/>
  <polygon points="780,0 960,0 1080,720 700,720" fill="url(#mlRay)"/>
  <polygon points="1140,0 1320,0 1440,700 1060,700" fill="url(#mlRay)"/>

  <!-- 3. Starfield & Soft Glowing Bokeh Orbs -->
  <g fill="#e0f2fe">
    <circle cx="290" cy="110" r="1.8" opacity="0.85"/>
    <circle cx="365" cy="210" r="1.4" opacity="0.7"/>
    <circle cx="480" cy="85" r="2.2" opacity="0.9"/>
    <circle cx="590" cy="175" r="1.5" opacity="0.75"/>
    <circle cx="685" cy="95" r="2" opacity="0.85"/>
    <circle cx="760" cy="240" r="1.6" opacity="0.65"/>
    <circle cx="890" cy="120" r="2.4" opacity="0.9"/>
    <circle cx="1390" cy="130" r="2" opacity="0.85"/>
    <circle cx="1480" cy="220" r="1.6" opacity="0.75"/>
    <circle cx="1520" cy="95" r="2.2" opacity="0.8"/>
    <circle cx="340" cy="390" r="4" opacity="0.22"/>
    <circle cx="520" cy="320" r="6" opacity="0.16"/>
    <circle cx="840" cy="360" r="5" opacity="0.18"/>
    <circle cx="1040" cy="290" r="7" opacity="0.14"/>
    <circle cx="1470" cy="410" r="5" opacity="0.2"/>
  </g>

  <!-- 4. Luminous Full Moon in Upper-Right Sky -->
  <circle cx="1110" cy="215" r="215" fill="url(#mlMoonHalo)"/>
  <circle cx="1110" cy="215" r="88" fill="url(#mlMoonDisc)"/>
  <!-- Subtle Moon Mare Shading -->
  <circle cx="1086" cy="196" r="22" fill="#93c5fd" opacity="0.24"/>
  <circle cx="1132" cy="232" r="16" fill="#93c5fd" opacity="0.2"/>
  <circle cx="1122" cy="186" r="11" fill="#93c5fd" opacity="0.18"/>

  <!-- 5. Santa Claus & Reindeer Silhouette Flying Across the Full Moon -->
  <g transform="translate(955, 168) rotate(-8) scale(0.84)" fill="#0b122e" opacity="0.92">
    <!-- Sleigh Silhouette -->
    <path d="M18 68H96C104 68 109 63 109 57C109 53 105 51 102 54" stroke="#0b122e" stroke-width="2.6" stroke-linecap="round" fill="none"/>
    <path d="M34 68L38 58M62 68L62 58M86 68L83 58" stroke="#0b122e" stroke-width="2.2"/>
    <path d="M22 36C25 50 32 58 46 58H88C95 58 99 52 98 45C92 47 85 47 78 44C70 40 62 42 52 42C40 42 32 32 22 36Z"/>
    <!-- Gift Sack & Santa Silhouette -->
    <circle cx="42" cy="34" r="9"/>
    <path d="M56 44C56 29 64 22 74 22C82 22 88 28 89 37L82 44H56Z"/>
    <circle cx="74" cy="17" r="5.5"/>
    <path d="M68 14C70 8 77 7 82 11L76 14H68Z"/>
    <!-- Reins -->
    <path d="M88 34C122 40 160 38 228 30" stroke="#0b122e" stroke-width="1.3" fill="none"/>
    <!-- Reindeer 1 -->
    <g transform="translate(124, 16)">
      <ellipse cx="22" cy="22" rx="13" ry="6" transform="rotate(-10 22 22)"/>
      <path d="M31 18L37 9L41 11L35 21Z"/>
      <circle cx="39.5" cy="9.5" r="3.5"/>
      <path d="M38 6L36 0M40 6L42 0" stroke="#0b122e" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M12 25L4 33M16 26L11 36M30 21L39 28M32 19L42 23" stroke="#0b122e" stroke-width="2.2" stroke-linecap="round"/>
    </g>
    <!-- Reindeer 2 -->
    <g transform="translate(174, 10)">
      <ellipse cx="22" cy="22" rx="13" ry="6" transform="rotate(-12 22 22)"/>
      <path d="M31 18L37 9L41 11L35 21Z"/>
      <circle cx="39.5" cy="9.5" r="3.5"/>
      <path d="M38 6L36 0M40 6L42 0" stroke="#0b122e" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M12 25L4 33M16 26L11 36M30 21L39 28M32 19L42 23" stroke="#0b122e" stroke-width="2.2" stroke-linecap="round"/>
    </g>
    <!-- Lead Reindeer -->
    <g transform="translate(222, 4)">
      <ellipse cx="22" cy="22" rx="13.5" ry="6" transform="rotate(-14 22 22)"/>
      <path d="M31 18L37 9L41 11L35 21Z"/>
      <circle cx="39.5" cy="9.5" r="3.5"/>
      <path d="M38 6L36 0M40 6L42 0" stroke="#0b122e" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M12 25L4 33M16 26L11 36M30 21L39 28M32 19L42 23" stroke="#0b122e" stroke-width="2.2" stroke-linecap="round"/>
    </g>
  </g>

  <!-- 6. Distant Snow-Dusted Pine Silhouettes Along Horizon -->
  <g fill="#0c1536" opacity="0.88">
    <polygon points="310,745 270,635 350,635"/>
    <polygon points="310,675 260,565 360,565"/>
    <polygon points="395,755 360,660 430,660"/>
    <polygon points="620,760 590,685 650,685"/>
    <polygon points="1485,755 1445,640 1525,640"/>
    <polygon points="1485,680 1435,570 1535,570"/>
  </g>

  <!-- 7. Sparkling Ice-Blue Frosted Christmas Tree (Right-Center Background) -->
  <g>
    <circle cx="1310" cy="520" r="245" fill="url(#mlTreeAura)"/>
    <!-- Shadow Layer Boughs -->
    <path d="M1310 315L1175 735H1445L1310 315Z" fill="url(#mlTreeShadowBlue)" opacity="0.68"/>
    <!-- Frosted Silver-Blue Evergreen Tiers -->
    <path d="M1310 510C1258 585 1195 658 1142 728C1198 716 1254 732 1310 730C1366 732 1422 716 1478 728C1425 658 1362 585 1310 510Z" fill="url(#mlTreeSilverBlue)" opacity="0.92"/>
    <path d="M1310 430C1266 495 1214 560 1168 622C1216 612 1262 625 1310 624C1358 625 1404 612 1452 622C1406 560 1354 495 1310 430Z" fill="url(#mlTreeSilverBlue)" opacity="0.95"/>
    <path d="M1310 355C1274 410 1232 466 1194 518C1234 510 1272 520 1310 519C1348 520 1386 510 1426 518C1388 466 1346 410 1310 355Z" fill="#e0f2fe"/>
    <path d="M1310 285C1282 328 1252 372 1222 414C1252 408 1280 415 1310 414C1340 415 1368 408 1398 414C1368 372 1338 328 1310 285Z" fill="#f0f9ff"/>

    <!-- Sparkling Ice-Crystal Garland & Starlight Flares -->
    <path d="M1244 394C1286 412 1334 412 1376 394" stroke="#ffffff" stroke-width="2" stroke-dasharray="3 5" opacity="0.9"/>
    <path d="M1212 492C1274 516 1346 516 1408 492" stroke="#ffffff" stroke-width="2.2" stroke-dasharray="4 6" opacity="0.9"/>
    <path d="M1184 594C1264 624 1356 624 1436 594" stroke="#ffffff" stroke-width="2.4" stroke-dasharray="4 6" opacity="0.9"/>
    <path d="M1158 698C1254 732 1366 732 1462 698" stroke="#ffffff" stroke-width="2.6" stroke-dasharray="5 7" opacity="0.9"/>

    <!-- Glowing Star Topper -->
    <circle cx="1310" cy="264" r="34" fill="url(#mlMoonHalo)"/>
    <path d="M1310 238L1316 257L1335 263L1316 269L1310 288L1304 269L1285 263L1304 257L1310 238Z" fill="#ffffff"/>

    <!-- Twinkling Frost Lights on Tree -->
    <g fill="#ffffff">
      <circle cx="1282" cy="368" r="3.5"/>
      <circle cx="1338" cy="382" r="3"/>
      <circle cx="1256" cy="468" r="4"/>
      <circle cx="1314" cy="456" r="3.5"/>
      <circle cx="1364" cy="476" r="4"/>
      <circle cx="1226" cy="574" r="4.2"/>
      <circle cx="1290" cy="564" r="3.8"/>
      <circle cx="1346" cy="580" r="4"/>
      <circle cx="1396" cy="568" r="3.8"/>
      <circle cx="1198" cy="676" r="4.5"/>
      <circle cx="1268" cy="668" r="4"/>
      <circle cx="1334" cy="682" r="4.5"/>
      <circle cx="1412" cy="672" r="4.2"/>
    </g>
  </g>

  <!-- 8. Rolling Moonlit Snowdrifts & Distant Warm Golden Village Lights -->
  <path d="M0 725C240 695 490 742 760 715C1030 688 1310 738 1600 706V900H0V725Z" fill="url(#mlSnowBack)"/>

  <!-- Warm Golden Village Lights Glowing Along the Distant Snow Horizon -->
  <g>
    <circle cx="790" cy="722" r="14" fill="url(#mlVillageGlow)"/>
    <rect x="787" y="719" width="6" height="5" rx="1" fill="#fef3c7"/>
    <circle cx="818" cy="726" r="11" fill="url(#mlVillageGlow)"/>
    <rect x="816" y="724" width="5" height="4" rx="1" fill="#fde68a"/>
    <circle cx="912" cy="718" r="15" fill="url(#mlVillageGlow)"/>
    <rect x="909" y="715" width="6" height="5" rx="1" fill="#fef3c7"/>
    <circle cx="944" cy="722" r="12" fill="url(#mlVillageGlow)"/>
    <rect x="942" y="720" width="5" height="4" rx="1" fill="#fde68a"/>
    <circle cx="1015" cy="728" r="12" fill="url(#mlVillageGlow)"/>
    <rect x="1013" y="726" width="5" height="4" rx="1" fill="#fef3c7"/>
  </g>

  <!-- Foreground Smooth Snowdrifts -->
  <path d="M0 765C280 735 560 788 860 758C1160 728 1390 776 1600 752V900H0V765Z" fill="url(#mlSnowMid)"/>
  <path d="M0 812C320 784 640 832 960 804C1240 780 1440 818 1600 802V900H0V812Z" fill="url(#mlSnowFront)"/>
</svg>
"""
(public_images_dir / "moonlit-christmas-scene.svg").write_text(moonlit_scene_svg, encoding="utf-8")

moonlit_card_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160" fill="none">
  <defs>
    <radialGradient id="mlCardSky" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#1e2d6b"/>
      <stop offset="65%" stop-color="#0d1538"/>
      <stop offset="100%" stop-color="#06091c"/>
    </radialGradient>
    <radialGradient id="mlCardMoon" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="50%" stop-color="#bae6fd"/>
      <stop offset="100%" stop-color="#60a5fa" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <circle cx="80" cy="80" r="72" fill="url(#mlCardSky)" stroke="#93c5fd" stroke-width="2"/>
  <circle cx="106" cy="52" r="24" fill="url(#mlCardMoon)"/>
  <circle cx="106" cy="52" r="14" fill="#e0f2fe"/>
  <!-- Mini Santa Silhouette -->
  <path d="M88 52H104M92 49L100 48L108 46" stroke="#090e26" stroke-width="2" stroke-linecap="round"/>
  <!-- Frosted Ice-Blue Tree -->
  <path d="M56 42L32 114H80L56 42Z" fill="#bae6fd"/>
  <path d="M56 34L38 84H74L56 34Z" fill="#e0f2fe"/>
  <path d="M56 26L58 32L64 34L58 36L56 42L54 36L48 34L54 32L56 26Z" fill="#ffffff"/>
  <!-- Snow Ground -->
  <path d="M16 114C46 104 114 104 144 114C134 138 108 152 80 152C52 152 26 138 16 114Z" fill="#93c5fd" opacity="0.45"/>
</svg>
"""
(public_images_dir / "moonlit-tree-card.svg").write_text(moonlit_card_svg, encoding="utf-8")

# ==============================================================================
# 2. ADD MOONLIT CHRISTMAS EVE PALETTE & GLASS STYLES IN GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
ml_marker = "/* === ZEHRA STUDIO MOONLIT CHRISTMAS EVE THEME === */"
if ml_marker in css_code:
    css_code = css_code.split(ml_marker)[0].rstrip()

moonlit_css = r"""

/* === ZEHRA STUDIO MOONLIT CHRISTMAS EVE THEME === */
[data-studio-theme='moonlit_christmas'][data-theme='dark'],
[data-studio-theme='moonlit_christmas'] {
  --zs-bg: #070b1e !important;
  --zs-surface: rgba(14, 21, 52, 0.84) !important;
  --zs-surface-soft: rgba(24, 35, 79, 0.82) !important;
  --zs-sidebar: rgba(10, 15, 38, 0.90) !important;
  --zs-border: rgba(147, 197, 253, 0.28) !important;
  --zs-text-primary: #f0f7ff !important;
  --zs-text-secondary: #cbe0fa !important;
  --zs-text-muted: #93b4e0 !important;
  --zs-input-bg: rgba(11, 17, 43, 0.88) !important;
  --zs-accent: #7dd3fc !important;
  --zs-accent-2: #fde68a !important;
  --zs-accent-soft: rgba(125, 211, 252, 0.16) !important;
  --zs-accent-border: rgba(147, 197, 253, 0.34) !important;
  --zs-solid-btn: #2563eb !important;
  --zs-solid-btn-hover: #3b82f6 !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #2563eb 0%, #4f46e5 55%, #0284c7 100%) !important;
}

[data-studio-theme='moonlit_christmas'][data-theme='light'] {
  --zs-bg: #dce8fa !important;
  --zs-surface: rgba(245, 249, 255, 0.88) !important;
  --zs-surface-soft: rgba(226, 237, 252, 0.86) !important;
  --zs-sidebar: rgba(235, 243, 255, 0.92) !important;
  --zs-border: rgba(59, 130, 246, 0.26) !important;
  --zs-text-primary: #0f172a !important;
  --zs-text-secondary: #1e3a5f !important;
  --zs-text-muted: #47648a !important;
  --zs-input-bg: rgba(255, 255, 255, 0.94) !important;
  --zs-accent: #1d4ed8 !important;
  --zs-accent-2: #b45309 !important;
  --zs-accent-soft: rgba(59, 130, 246, 0.12) !important;
  --zs-accent-border: rgba(59, 130, 246, 0.28) !important;
  --zs-solid-btn: #1d4ed8 !important;
  --zs-solid-btn-hover: #1e40af !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #1d4ed8 0%, #4338ca 55%, #0369a1 100%) !important;
}

.zs-moonlit-scene-backdrop {
  position: fixed;
  inset: 0;
  width: 100vw;
  height: 100vh;
  pointer-events: none;
  user-select: none;
  z-index: 1;
  overflow: hidden;
}

[data-studio-theme='moonlit_christmas'][data-theme='light'] .zs-moonlit-scene-backdrop {
  opacity: 0.42;
}

[data-studio-theme='moonlit_christmas'][data-theme='dark'] .zs-moonlit-scene-backdrop {
  opacity: 0.96;
}

/* Translucent Frosted Midnight Glass Cards so Moon, Tree & Snow Bokeh Shine Through */
[data-studio-theme='moonlit_christmas'] .zs-main-workspace .bg-white,
[data-studio-theme='moonlit_christmas'] .zs-main-workspace .bg-white\/95,
[data-studio-theme='moonlit_christmas'] .zs-main-workspace .bg-white\/90 {
  background-color: var(--zs-surface) !important;
  backdrop-filter: blur(10px) !important;
  -webkit-backdrop-filter: blur(10px) !important;
}

[data-studio-theme='moonlit_christmas'] .zs-main-workspace aside {
  background-color: var(--zs-sidebar) !important;
  backdrop-filter: blur(12px) !important;
  -webkit-backdrop-filter: blur(12px) !important;
}

/* Soft Glowing Snow Bokeh Animation */
@keyframes zsBokehFloat {
  0% {
    transform: translate3d(0, -6vh, 0) scale(0.9);
    opacity: 0;
  }
  15% {
    opacity: 0.85;
  }
  50% {
    transform: translate3d(18px, 48vh, 0) scale(1.08);
    opacity: 0.75;
  }
  85% {
    opacity: 0.8;
  }
  100% {
    transform: translate3d(-14px, 104vh, 0) scale(0.95);
    opacity: 0;
  }
}

.zs-moonlit-bokeh {
  position: fixed;
  top: -5vh;
  border-radius: 9999px;
  pointer-events: none;
  user-select: none;
  z-index: 3;
  animation-name: zsBokehFloat;
  animation-timing-function: ease-in-out;
  animation-iteration-count: infinite;
}
"""
globals_file.write_text(css_code + moonlit_css, encoding="utf-8")

# ==============================================================================
# 3. UPDATE FRONTEND/APP/PAGE.TSX — ADD MOONLIT CHRISTMAS EVE THEME & COUNTDOWN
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


def find_balanced_brace_end(src: str, open_brace_idx: int) -> int:
    depth = 0
    q_char = None
    i = open_brace_idx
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


def assert_step(src: str, step_name: str):
    ok, d_eof, d_ret = check_ts_structure(src)
    if not ok:
        raise RuntimeError(f"Step '{step_name}' broke brace balance (eof={d_eof}, return={d_ret})")


code = page_file.read_text(encoding="utf-8")
assert_step(code, "initial")

# 3a. Add `moonlit_christmas` to SidebarTabVector palettes
if "moonlit_christmas:" not in code:
    code = code.replace(
        "winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },",
        "moonlit_christmas: { primary: '#1d4ed8', secondary: '#b45309', softBg: 'rgba(59, 130, 246, 0.14)' },\n"
        "    winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },",
        1,
    )
    code = code.replace(
        "winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },",
        "moonlit_christmas: { primary: '#7dd3fc', secondary: '#fde68a', softBg: 'rgba(125, 211, 252, 0.16)' },\n"
        "    winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },",
        1,
    )
assert_step(code, "sidebar_vector_palette")

# 3b. Extend StudioThemeId, set `moonlit_christmas` as active theme, add client-safe Christmas countdown
ts_start = code.find("type StudioThemeId =")
ts_items_hdr = code.find("const ZEHRA_THEME_STORE_ITEMS:", ts_start) if ts_start != -1 else -1
ts_eq_bracket = code.find("= [", ts_items_hdr) if ts_items_hdr != -1 else -1
ts_end = code.find("];", ts_eq_bracket) + 2 if ts_eq_bracket != -1 else -1

if ts_start == -1 or ts_end <= ts_start:
    raise RuntimeError("Could not locate StudioThemeId / ZEHRA_THEME_STORE_ITEMS block")

new_ts_block = r"""type StudioThemeId =
    | 'moonlit_christmas'
    | 'couture_ivory'
    | 'champagne_silk'
    | 'botanical_linen'
    | 'winter'
    | 'spiderman'
    | 'velvet'
    | 'lavender'
    | 'cashmere';
  const [studioThemeMode, setStudioThemeMode] = useState<'auto' | StudioThemeId>('moonlit_christmas');
  const [resolvedStudioTheme, setResolvedStudioTheme] = useState<StudioThemeId>('moonlit_christmas');
  const [surfaceFinish, setSurfaceFinish] = useState<'solid' | 'gradient'>('gradient');
  const [themeStoreOpen, setThemeStoreOpen] = useState<boolean>(false);
  const [xmasCountdown, setXmasCountdown] = useState<{
    days: number;
    hours: number;
    minutes: number;
    seconds: number;
  }>({ days: 10, hours: 14, minutes: 30, seconds: 0 });

  const getSeasonThemeForMonth = (monthIndex0: number): StudioThemeId => {
    if (monthIndex0 === 11 || monthIndex0 === 0 || monthIndex0 === 1) return 'moonlit_christmas';
    if (monthIndex0 >= 2 && monthIndex0 <= 4) return 'botanical_linen';
    if (monthIndex0 >= 5 && monthIndex0 <= 7) return 'couture_ivory';
    return 'champagne_silk';
  };

  useEffect(() => {
    const now = new Date();
    const seasonalDefault = getSeasonThemeForMonth(now.getMonth());
    try {
      const savedMode = window.localStorage.getItem('zehra_studio_theme_store_v4') as
        | 'auto'
        | StudioThemeId
        | null;
      const modeToApply = savedMode || 'moonlit_christmas';
      setStudioThemeMode(modeToApply);
      const effective: StudioThemeId = modeToApply === 'auto' ? seasonalDefault : modeToApply;
      setResolvedStudioTheme(effective);
      document.documentElement.setAttribute('data-studio-theme', effective);

      if (effective === 'moonlit_christmas') {
        document.documentElement.setAttribute('data-theme', 'dark');
        setZehraTheme('dark');
        document.documentElement.setAttribute('data-surface-finish', 'gradient');
        setSurfaceFinish('gradient');
      } else {
        const savedFinish =
          (window.localStorage.getItem('zehra_studio_surface_finish_v1') as 'solid' | 'gradient' | null) ||
          'solid';
        setSurfaceFinish(savedFinish);
        document.documentElement.setAttribute('data-surface-finish', savedFinish);
      }
    } catch {
      setResolvedStudioTheme('moonlit_christmas');
      document.documentElement.setAttribute('data-studio-theme', 'moonlit_christmas');
      document.documentElement.setAttribute('data-theme', 'dark');
      document.documentElement.setAttribute('data-surface-finish', 'gradient');
    }

    // Live Christmas Eve / Day Countdown (client-side only for Next.js 16 prerender safety)
    const updateCountdown = () => {
      const current = new Date();
      let targetYear = current.getFullYear();
      let xmasTarget = new Date(targetYear, 11, 25, 0, 0, 0);
      if (current.getTime() > xmasTarget.getTime()) {
        xmasTarget = new Date(targetYear + 1, 11, 25, 0, 0, 0);
      }
      const diffMs = Math.max(0, xmasTarget.getTime() - current.getTime());
      const days = Math.floor(diffMs / (1000 * 60 * 60 * 24));
      const hours = Math.floor((diffMs / (1000 * 60 * 60)) % 24);
      const minutes = Math.floor((diffMs / (1000 * 60)) % 60);
      const seconds = Math.floor((diffMs / 1000) % 60);
      setXmasCountdown({ days, hours, minutes, seconds });
    };
    updateCountdown();
    const timerId = window.setInterval(updateCountdown, 1000);
    return () => window.clearInterval(timerId);
  }, []);

  const toggleSurfaceFinish = (targetFinish?: 'solid' | 'gradient') => {
    const next = targetFinish || (surfaceFinish === 'solid' ? 'gradient' : 'solid');
    setSurfaceFinish(next);
    try {
      window.localStorage.setItem('zehra_studio_surface_finish_v1', next);
      document.documentElement.setAttribute('data-surface-finish', next);
    } catch {
      // Ignore storage error
    }
    showPopup(
      'info',
      next === 'solid'
        ? 'Solid Matte Couture finish active (zero gradients) ✨'
        : 'Atmospheric Silk & Glass finish active ✨',
      'Surface Style'
    );
  };

  const applyStudioTheme = (nextMode: 'auto' | StudioThemeId) => {
    setStudioThemeMode(nextMode);
    const now = new Date();
    const effective: StudioThemeId =
      nextMode === 'auto' ? getSeasonThemeForMonth(now.getMonth()) : nextMode;
    setResolvedStudioTheme(effective);
    try {
      window.localStorage.setItem('zehra_studio_theme_store_v4', nextMode);
      document.documentElement.setAttribute('data-studio-theme', effective);
      if (effective === 'moonlit_christmas') {
        document.documentElement.setAttribute('data-theme', 'dark');
        setZehraTheme('dark');
        document.documentElement.setAttribute('data-surface-finish', 'gradient');
        setSurfaceFinish('gradient');
      }
    } catch {
      // Ignore storage error
    }
    const labels: Record<string, string> = {
      moonlit_christmas: 'Moonlit Christmas Eve (Starry Sky, Full Moon & Santa) Applied ✨❄️',
      couture_ivory: 'Atelier Ivory & Onyx (Quiet Luxury) Applied ✨',
      champagne_silk: 'Champagne & Rosewood Editorial Applied ✨',
      botanical_linen: 'Alabaster & Sage-Slate Minimalism Applied ✨',
      auto: `Auto-Season Sync Enabled (${effective.replace('_', ' ').toUpperCase()}) ✨`,
      winter: 'December Frost & Santa Edition Applied ❄️',
      spiderman: 'Spider-Verse Noir & Crimson Edition Applied 🕷️',
      velvet: 'Velvet Rose & Cashmere Edition Applied',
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
      id: 'moonlit_christmas',
      name: 'Moonlit Christmas Eve',
      badge: 'Featured • Starry Night ❄️',
      subtitle: 'Midnight indigo starry sky, glowing full moon with Santa silhouette, sparkling ice-blue tree & snow bokeh.',
      vectorSrc: '/images/moonlit-tree-card.svg',
      swatches: ['#090e26', '#1e3a8a', '#bae6fd', '#fde68a'],
    },
    {
      id: 'couture_ivory',
      name: 'Atelier Ivory & Onyx',
      badge: 'Quiet Luxury • Solid Matte',
      subtitle: 'Gallery alabaster, pure matte porcelain cards, hairline champagne borders & solid espresso-onyx buttons.',
      vectorSrc: '/images/zehra-crest.svg',
      swatches: ['#f6f3ee', '#ffffff', '#8c6d46', '#231f1e'],
    },
    {
      id: 'spiderman',
      name: 'Spider-Verse Noir & Crimson',
      badge: "Zehra's Signature 🕷️",
      subtitle: 'Animated swinging Spider-Man & top-right web filigree with crisp crimson and midnight sapphire.',
      vectorSrc: '/images/theme-spiderman.svg',
      swatches: ['#eef1f7', '#bd4862', '#4466a6', '#13192b'],
    },
    {
      id: 'champagne_silk',
      name: 'Champagne & Rosewood',
      badge: 'Editorial Couture • Solid',
      subtitle: 'Warm pearl-cream canvas with solid muted rosewood actions and antique bronze typography accents.',
      vectorSrc: '/images/theme-spring.svg',
      swatches: ['#f7f2ee', '#fffdfb', '#7c4d58', '#9a7b4f'],
    },
    {
      id: 'botanical_linen',
      name: 'Alabaster & Sage-Slate',
      badge: 'Architectural • Solid',
      subtitle: 'Crisp architectural linen paired with solid deep slate-olive buttons and warm sand borders.',
      vectorSrc: '/images/theme-autumn.svg',
      swatches: ['#f3f4f0', '#ffffff', '#3d524b', '#8c7a62'],
    },
    {
      id: 'winter',
      name: 'December Frost & Silver',
      badge: 'Daylight Winter ❄️',
      subtitle: 'Glacial pearl surfaces, periwinkle-slate accents, and drifting snowflakes.',
      vectorSrc: '/images/theme-christmas-tree.svg',
      swatches: ['#eef2f8', '#647fb5', '#8b74b8', '#b86c88'],
    },
  ];"""

code = code[:ts_start] + new_ts_block + code[ts_end:]
assert_step(code, "theme_store_catalog")

# 3c. Update Top Welcome Banner `style={{ ... }}` for Moonlit Christmas Eve glass shimmer
banner_marker = "{/* ZEHRA STUDIO HEADER BANNER */}"
bm_idx = code.find(banner_marker)
if bm_idx != -1:
    st_idx = code.find("style={{", bm_idx)
    if st_idx != -1 and st_idx < bm_idx + 200:
        b_open = st_idx + len("style=")
        b_end = find_balanced_brace_end(code, b_open)
        if b_end != -1:
            moonlit_banner_style = """style={{
              background:
                resolvedStudioTheme === 'moonlit_christmas'
                  ? zehraTheme === 'dark'
                    ? 'linear-gradient(125deg, rgba(13, 21, 56, 0.88) 0%, rgba(26, 39, 92, 0.86) 55%, rgba(15, 24, 61, 0.90) 100%)'
                    : 'linear-gradient(125deg, rgba(235, 244, 255, 0.92) 0%, rgba(219, 234, 254, 0.90) 100%)'
                  : surfaceFinish === 'solid'
                  ? 'var(--zs-surface)'
                  : resolvedStudioTheme === 'spiderman'
                  ? zehraTheme === 'dark'
                    ? 'linear-gradient(125deg, #161d36 0%, #2b1829 52%, #131c33 100%)'
                    : 'linear-gradient(125deg, #f3f6fc 0%, #fdf2f4 52%, #eef4ff 100%)'
                  : zehraTheme === 'dark'
                  ? 'linear-gradient(125deg, #1a162b 0%, #221d36 52%, #162229 100%)'
                  : 'linear-gradient(125deg, #f5f1fa 0%, #eef6f8 52%, #f4f9f5 100%)',
            }}"""
            code = code[:st_idx] + moonlit_banner_style + code[b_end:]
assert_step(code, "banner_style")

# 3d. Add the sleek Frosted Christmas Countdown Pill in the Top Banner when `moonlit_christmas` is active
banner_theme_pill_anchor = "{resolvedStudioTheme === 'spiderman' && ("
bp_idx = code.find(banner_theme_pill_anchor)
if bp_idx != -1 and "xmasCountdown" not in code[bp_idx - 600 : bp_idx + 200]:
    moonlit_countdown_pill = r"""{resolvedStudioTheme === 'moonlit_christmas' && (
                  <div className="flex items-center gap-2.5 px-3 py-1 rounded-xl bg-sky-950/50 border border-sky-300/30">
                    <img
                      src="/images/moonlit-tree-card.svg"
                      alt="Moonlit Christmas"
                      width={30}
                      height={30}
                      style={{ width: 30, height: 30 }}
                      className="rounded-full object-cover"
                    />
                    <div className="flex items-center gap-2 font-zehra-mono text-[11px] font-bold text-sky-100">
                      <span>{String(xmasCountdown.days).padStart(2, '0')}d</span>
                      <span className="opacity-50">:</span>
                      <span>{String(xmasCountdown.hours).padStart(2, '0')}h</span>
                      <span className="opacity-50">:</span>
                      <span>{String(xmasCountdown.minutes).padStart(2, '0')}m</span>
                      <span className="opacity-50">:</span>
                      <span className="text-amber-200">{String(xmasCountdown.seconds).padStart(2, '0')}s</span>
                    </div>
                  </div>
                )}
                """
    code = code[:bp_idx] + moonlit_countdown_pill + code[bp_idx:]
assert_step(code, "countdown_pill")

# 3e. Render the Full Moonlit Christmas Starry Scene + Soft Snow Bokeh when `moonlit_christmas` is active
#     and hide the separate bottom snow/tree layers so they don't duplicate
old_holiday_marker = "{/* EDITORIAL FROSTED CHRISTMAS TREE + STAGNANT BOTTOM SNOW MOUNTAIN + REALISTIC SLEIGH */}"
hl_idx = code.find(old_holiday_marker)
if hl_idx != -1:
    code = code.replace(
        "{(christmasBgEnabled || resolvedStudioTheme === 'winter') && (",
        "{resolvedStudioTheme !== 'moonlit_christmas' && (christmasBgEnabled || resolvedStudioTheme === 'winter') && (",
        1,
    )

    moonlit_scene_jsx = r"""{/* MOONLIT CHRISTMAS EVE STARRY SKY, FULL MOON SANTA SILHOUETTE & ICE-BLUE TREE */}
      {resolvedStudioTheme === 'moonlit_christmas' && (
        <>
          <div aria-hidden="true" className="zs-moonlit-scene-backdrop">
            <img
              src="/images/moonlit-christmas-scene.svg"
              alt=""
              width={1600}
              height={900}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: 'center bottom',
                display: 'block',
              }}
            />
          </div>

          {/* Soft Glowing Snow Bokeh Motes */}
          <div aria-hidden="true" className="fixed inset-0 pointer-events-none overflow-hidden z-10">
            {ZEHRA_SNOWFLAKES.map((sf, idx) => (
              <span
                key={`ml-bokeh-${idx}`}
                style={{
                  left: sf.left,
                  width: `${Math.max(4, sf.size * 0.48)}px`,
                  height: `${Math.max(4, sf.size * 0.48)}px`,
                  animationDuration: sf.dur,
                  animationDelay: sf.delay,
                  backgroundColor: idx % 4 === 0 ? 'rgba(254, 243, 199, 0.85)' : 'rgba(224, 242, 254, 0.85)',
                  boxShadow:
                    idx % 4 === 0
                      ? '0 0 10px rgba(251, 191, 36, 0.75)'
                      : '0 0 10px rgba(186, 230, 253, 0.85)',
                }}
                className="zs-moonlit-bokeh"
              />
            ))}
          </div>
        </>
      )}

      """
    code = code[:hl_idx] + moonlit_scene_jsx + code[hl_idx:]
assert_step(code, "moonlit_scene_backdrop")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Moonlit Christmas Eve theme (starry sky, full moon Santa silhouette, sparkling ice-blue tree & countdown) installed!")
