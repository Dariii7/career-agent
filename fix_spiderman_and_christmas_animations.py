import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.animated_themes.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.animated_themes.bak"))

# ==============================================================================
# 1. CREATE SLEEK, ARTISTIC VECTOR ARTWORK IN FRONTEND/PUBLIC/IMAGES/
# ==============================================================================

# 1a. Sleek Swinging Spider-Man Vector (Spider-Verse Aesthetic)
spiderman_swing_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="140" height="170" viewBox="0 0 140 170" fill="none">
  <defs>
    <linearGradient id="spSuitRed" x1="40" y1="45" x2="105" y2="145" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#f43f5e"/>
      <stop offset="55%" stop-color="#e11d48"/>
      <stop offset="100%" stop-color="#9f1239"/>
    </linearGradient>
    <linearGradient id="spSuitBlue" x1="35" y1="70" x2="110" y2="155" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#3b82f6"/>
      <stop offset="100%" stop-color="#1e3a8a"/>
    </linearGradient>
    <radialGradient id="spVerseGlow" cx="50%" cy="55%" r="48%">
      <stop offset="0%" stop-color="#fb7185" stop-opacity="0.32"/>
      <stop offset="60%" stop-color="#60a5fa" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#60a5fa" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Subtle Spider-Verse Aura -->
  <circle cx="72" cy="96" r="56" fill="url(#spVerseGlow)"/>

  <!-- Silk Web Thread from Top -->
  <line x1="72" y1="0" x2="72" y2="62" stroke="#cbd5e1" stroke-width="1.8" stroke-dasharray="3 2"/>
  <circle cx="72" cy="62" r="2.5" fill="#f8fafc"/>

  <!-- Dynamic Mid-Air Legs (Cobalt Blue & Crimson Boots) -->
  <path d="M58 92C44 82 34 68 38 54C41 46 49 48 52 56C55 66 60 76 67 84" fill="url(#spSuitBlue)" stroke="#0f172a" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M38 54C39 48 45 47 49 52L46 62L37 59Z" fill="url(#spSuitRed)"/>

  <path d="M84 92C98 80 110 74 114 86C117 95 107 104 97 101C90 99 84 96 79 94" fill="url(#spSuitBlue)" stroke="#0f172a" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M114 86C116 92 111 99 105 100L103 91L111 84Z" fill="url(#spSuitRed)"/>

  <!-- Torso (Inverted Dynamic Mid-Swing Pose) -->
  <path d="M58 84C64 78 80 78 86 84L82 114C76 118 68 118 62 114L58 84Z" fill="url(#spSuitRed)" stroke="#0f172a" stroke-width="1.8"/>
  <path d="M59 92L65 112L58 110Z" fill="url(#spSuitBlue)"/>
  <path d="M85 92L79 112L86 110Z" fill="url(#spSuitBlue)"/>
  <!-- Chest Spider Emblem -->
  <ellipse cx="72" cy="98" rx="3" ry="4.5" fill="#0f172a"/>
  <path d="M67 94L70 97M77 94L74 97M66 99H70M74 99H78M67 103L70 100M77 103L74 100" stroke="#0f172a" stroke-width="1.2" stroke-linecap="round"/>

  <!-- Extended Web-Shooting Arm & Hand -->
  <path d="M84 108C96 114 106 122 112 132" stroke="url(#spSuitRed)" stroke-width="8.5" stroke-linecap="round"/>
  <path d="M84 108C96 114 106 122 112 132" stroke="#0f172a" stroke-width="1.6" stroke-linecap="round" fill="none"/>
  <circle cx="113" cy="133" r="4.5" fill="url(#spSuitRed)" stroke="#0f172a" stroke-width="1.4"/>
  <!-- Fine Web Shoot Stream -->
  <path d="M116 135L136 146" stroke="#e2e8f0" stroke-width="1.3" stroke-dasharray="2 2"/>

  <!-- Holding Silk Thread Arm -->
  <path d="M62 108C56 94 60 76 70 64" stroke="url(#spSuitRed)" stroke-width="8" stroke-linecap="round"/>
  <circle cx="71" cy="63" r="4.5" fill="url(#spSuitRed)" stroke="#0f172a" stroke-width="1.4"/>

  <!-- Iconic Spider-Man Head & Expressive Lenses -->
  <ellipse cx="72" cy="127" rx="14" ry="17" fill="url(#spSuitRed)" stroke="#0f172a" stroke-width="2"/>
  <path d="M72 110V144M59 124H85M61 117L83 136M83 117L61 136" stroke="#881337" stroke-width="0.9" opacity="0.5"/>
  <!-- Expressive White Lenses -->
  <path d="M61 128C63 122 69 123 71 130C68 135 62 134 61 128Z" fill="#ffffff" stroke="#0f172a" stroke-width="2"/>
  <path d="M83 128C81 122 75 123 73 130C76 135 82 134 83 128Z" fill="#ffffff" stroke="#0f172a" stroke-width="2"/>
</svg>
"""
(public_images_dir / "theme-spiderman.svg").write_text(spiderman_swing_svg, encoding="utf-8")

# 1b. Classy Santa & Leaping Reindeer Sleigh Vector (Winter / Christmas)
santa_reindeer_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="260" height="84" viewBox="0 0 260 84" fill="none">
  <defs>
    <linearGradient id="sleighGold" x1="10" y1="20" x2="245" y2="65" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fde68a"/>
      <stop offset="50%" stop-color="#f59e0b"/>
      <stop offset="100%" stop-color="#fb7185"/>
    </linearGradient>
    <linearGradient id="reindeerCoat" x1="120" y1="15" x2="240" y2="65" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#d97706"/>
      <stop offset="100%" stop-color="#92400e"/>
    </linearGradient>
  </defs>

  <!-- Shimmering Stardust Trail -->
  <path d="M4 58C26 54 44 60 62 56" stroke="#fde68a" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="3 4" opacity="0.85"/>
  <circle cx="14" cy="48" r="2" fill="#fef08a"/>
  <circle cx="28" cy="64" r="1.8" fill="#bae6fd"/>
  <circle cx="42" cy="44" r="2.2" fill="#fde68a"/>

  <!-- Ornate Sleigh -->
  <path d="M44 62H96C104 62 110 56 112 48" stroke="url(#sleighGold)" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M52 62L56 54M88 62L86 54" stroke="#f59e0b" stroke-width="2"/>
  <path d="M48 40C52 52 60 55 76 55H94C100 55 104 49 102 42C96 44 88 45 80 43C72 41 62 34 48 40Z" fill="#e11d48" stroke="#fde68a" stroke-width="1.4"/>
  <!-- Gift Bag in Sleigh -->
  <circle cx="62" cy="37" r="8" fill="#38bdf8"/>
  <circle cx="70" cy="35" r="6" fill="#a78bfa"/>

  <!-- Santa in Sleigh -->
  <circle cx="84" cy="34" r="7.5" fill="#fb7185"/>
  <circle cx="85" cy="24" r="5" fill="#fed7aa"/>
  <path d="M81 26C81 31 89 31 89 26" fill="#ffffff"/>
  <path d="M80 21C82 15 89 15 92 19L88 22H80Z" fill="#e11d48"/>
  <circle cx="93" cy="19" r="2" fill="#ffffff"/>

  <!-- Golden Reins -->
  <path d="M98 42C125 46 155 42 214 34" stroke="#fde68a" stroke-width="1.2" opacity="0.85"/>

  <!-- Reindeer 1 (Back) -->
  <g transform="translate(132, 16)">
    <ellipse cx="22" cy="24" rx="13" ry="6.5" transform="rotate(-12 22 24)" fill="url(#reindeerCoat)"/>
    <path d="M31 20L37 11L42 13L36 23Z" fill="url(#reindeerCoat)"/>
    <circle cx="40" cy="11" r="3.8" fill="#d97706"/>
    <!-- Rudolph Red Nose -->
    <circle cx="44" cy="11" r="1.7" fill="#f43f5e"/>
    <!-- Antlers -->
    <path d="M38 8L36 1M36 4L33 3M39 7L41 1M41 4L43 3" stroke="#fde68a" stroke-width="1.3" stroke-linecap="round"/>
    <!-- Leaping Legs -->
    <path d="M13 27L5 34M16 28L11 37M30 23L38 30M32 21L41 25" stroke="#92400e" stroke-width="2" stroke-linecap="round"/>
  </g>

  <!-- Reindeer 2 (Lead) -->
  <g transform="translate(186, 10)">
    <ellipse cx="22" cy="24" rx="13.5" ry="6.5" transform="rotate(-14 22 24)" fill="url(#reindeerCoat)"/>
    <path d="M31 20L37 11L42 13L36 23Z" fill="url(#reindeerCoat)"/>
    <circle cx="40" cy="11" r="3.8" fill="#d97706"/>
    <!-- Glowing Rudolph Nose -->
    <circle cx="44.5" cy="11" r="2" fill="#fb7185"/>
    <!-- Antlers -->
    <path d="M38 8L36 1M36 4L33 3M39 7L41 1M41 4L43 3" stroke="#fde68a" stroke-width="1.3" stroke-linecap="round"/>
    <!-- Leaping Legs -->
    <path d="M13 27L5 34M16 28L11 37M30 23L38 30M32 21L41 25" stroke="#92400e" stroke-width="2" stroke-linecap="round"/>
  </g>
</svg>
"""
(public_images_dir / "theme-santa.svg").write_text(santa_reindeer_svg, encoding="utf-8")

# 1c. Refined Frosted Christmas Tree Vector
christmas_tree_elegant_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="120" height="140" viewBox="0 0 120 140" fill="none">
  <defs>
    <linearGradient id="frostedPine" x1="30" y1="20" x2="90" y2="120" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#93c5fd"/>
      <stop offset="50%" stop-color="#60a5fa"/>
      <stop offset="100%" stop-color="#3b82f6"/>
    </linearGradient>
    <linearGradient id="goldStarTop" x1="52" y1="6" x2="68" y2="24" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fef08a"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
  </defs>
  <ellipse cx="60" cy="128" rx="40" ry="7" fill="#bae6fd" opacity="0.55"/>
  <rect x="53" y="110" width="14" height="16" rx="4" fill="#92400e"/>
  <path d="M60 58L22 112H98L60 58Z" fill="url(#frostedPine)"/>
  <path d="M60 38L30 84H90L60 38Z" fill="#93c5fd"/>
  <path d="M60 20L38 56H82L60 20Z" fill="#dbeafe"/>
  <!-- Champagne & Rose Baubles -->
  <circle cx="52" cy="46" r="3.2" fill="#fb7185"/>
  <circle cx="68" cy="49" r="3" fill="#fde047"/>
  <circle cx="44" cy="74" r="3.5" fill="#fde047"/>
  <circle cx="62" cy="70" r="3.5" fill="#fb7185"/>
  <circle cx="76" cy="76" r="3.2" fill="#e0e7ff"/>
  <circle cx="38" cy="102" r="4" fill="#fb7185"/>
  <circle cx="60" cy="98" r="4" fill="#fde047"/>
  <circle cx="82" cy="102" r="4" fill="#fb7185"/>
  <!-- Top Star -->
  <path d="M60 6L63 13L70 14L65 19L66 26L60 22.5L54 26L55 19L50 14L57 13L60 6Z" fill="url(#goldStarTop)"/>
</svg>
"""
(public_images_dir / "theme-christmas-tree.svg").write_text(christmas_tree_elegant_svg, encoding="utf-8")

# ==============================================================================
# 2. ADD VISIBLE SNOWFALL, SLEIGH GLIDE & SPIDER-MAN SWING ANIMATIONS IN GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
anim_marker = "/* === ZEHRA STUDIO SPIDER-MAN & WINTER ANIMATIONS === */"
if anim_marker in css_code:
    css_code = css_code.split(anim_marker)[0].rstrip()

animations_css = r"""

/* === ZEHRA STUDIO SPIDER-MAN & WINTER ANIMATIONS === */
@keyframes zsSnowFallSway {
  0% {
    transform: translate3d(0px, -6vh, 0) rotate(0deg);
    opacity: 0;
  }
  12% {
    opacity: 0.9;
  }
  50% {
    transform: translate3d(24px, 50vh, 0) rotate(180deg);
    opacity: 0.85;
  }
  88% {
    opacity: 0.85;
  }
  100% {
    transform: translate3d(-16px, 105vh, 0) rotate(360deg);
    opacity: 0;
  }
}

@keyframes zsSleighFlyAcross {
  0% {
    transform: translate3d(-280px, 6px, 0) rotate(-2deg);
    opacity: 0;
  }
  8% {
    opacity: 0.96;
  }
  50% {
    transform: translate3d(42vw, -6px, 0) rotate(1.5deg);
    opacity: 0.98;
  }
  92% {
    opacity: 0.96;
  }
  100% {
    transform: translate3d(calc(100vw + 40px), 4px, 0) rotate(-1deg);
    opacity: 0;
  }
}

@keyframes zsSpiderPendulum {
  0%, 100% {
    transform: rotate(-7deg) translateY(0px);
  }
  50% {
    transform: rotate(7deg) translateY(5px);
  }
}

.zs-visible-snowflake {
  position: fixed;
  top: -5vh;
  pointer-events: none;
  user-select: none;
  z-index: 45;
  animation-name: zsSnowFallSway;
  animation-timing-function: ease-in-out;
  animation-iteration-count: infinite;
}

.zs-sleigh-runner {
  position: fixed;
  top: 12px;
  left: 0;
  width: 240px;
  height: 78px;
  pointer-events: none;
  user-select: none;
  z-index: 45;
  animation: zsSleighFlyAcross 22s linear infinite;
}

.zs-spider-swing {
  transform-origin: 50% 0%;
  animation: zsSpiderPendulum 4.2s ease-in-out infinite;
}

/* Crisp readability & Spider-Verse / Winter button harmony */
[data-studio-theme='spiderman'][data-theme='dark'] .bg-white,
[data-studio-theme='spiderman'][data-theme='dark'] .bg-white\/95 {
  background-color: #13192b !important;
  border-color: rgba(125, 163, 235, 0.24) !important;
}
[data-studio-theme='spiderman'][data-theme='dark'] .bg-emerald-600,
[data-studio-theme='spiderman'][data-theme='dark'] .bg-green-600 {
  background-color: #35589c !important;
}
[data-studio-theme='winter'][data-theme='dark'] .bg-emerald-600,
[data-studio-theme='winter'][data-theme='dark'] .bg-green-600 {
  background-color: #3f6ea6 !important;
}
"""
globals_file.write_text(css_code + animations_css, encoding="utf-8")

# ==============================================================================
# 3. UPDATE FRONTEND/APP/PAGE.TSX — VISIBLE SNOWFALL, SANTA/REINDEER & SWINGING SPIDER-MAN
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

# 3a. Replace ZEHRA_SNOWFLAKES with 24 crisp, visible winter snowflakes
old_sf_re = re.compile(r"const ZEHRA_SNOWFLAKES = \[.*?\];", re.DOTALL)
visible_snowflakes_code = r"""const ZEHRA_SNOWFLAKES = [
    { left: '3%', size: 15, dur: '10s', delay: '0s', char: '❄' },
    { left: '8%', size: 12, dur: '13s', delay: '1.8s', char: '❅' },
    { left: '13%', size: 18, dur: '11s', delay: '3.4s', char: '❆' },
    { left: '18%', size: 13, dur: '14s', delay: '0.7s', char: '❄' },
    { left: '23%', size: 16, dur: '12s', delay: '4.2s', char: '❅' },
    { left: '28%', size: 14, dur: '15s', delay: '2.1s', char: '❆' },
    { left: '33%', size: 19, dur: '10.5s', delay: '5.1s', char: '❄' },
    { left: '38%', size: 12, dur: '13.5s', delay: '1.2s', char: '❅' },
    { left: '43%', size: 17, dur: '11.5s', delay: '3.9s', char: '❆' },
    { left: '48%', size: 14, dur: '14.5s', delay: '0.4s', char: '❄' },
    { left: '53%', size: 18, dur: '12.5s', delay: '4.8s', char: '❅' },
    { left: '58%', size: 13, dur: '15.5s', delay: '2.6s', char: '❆' },
    { left: '63%', size: 16, dur: '11s', delay: '5.5s', char: '❄' },
    { left: '68%', size: 14, dur: '13s', delay: '1.5s', char: '❅' },
    { left: '73%', size: 19, dur: '10.8s', delay: '3.1s', char: '❆' },
    { left: '78%', size: 13, dur: '14.2s', delay: '0.9s', char: '❄' },
    { left: '83%', size: 17, dur: '12.2s', delay: '4.4s', char: '❅' },
    { left: '88%', size: 14, dur: '15s', delay: '2.3s', char: '❆' },
    { left: '92%', size: 18, dur: '11.4s', delay: '5.2s', char: '❄' },
    { left: '96%', size: 13, dur: '13.8s', delay: '1.7s', char: '❅' },
  ];"""
if old_sf_re.search(code):
    code = old_sf_re.sub(visible_snowflakes_code, code, count=1)

# 3b. Add sleek animated Spider-Man / Christmas Tree preview right inside the Top Welcome Banner
banner_pill_re = re.compile(
    r'<span className="hidden xl:inline-flex items-center gap-1\.5 px-3 py-2 rounded-2xl bg-white/75 border border-slate-200/80 text-\[11px\] font-semibold text-slate-600">.*?</span>\s*(?=<button\s+type="button"\s+onClick=\{\(\) => setThemeStoreOpen\(true\)\})',
    re.DOTALL,
)
animated_banner_emblem = r"""<div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-2xl bg-white/80 border border-slate-200/80">
                {resolvedStudioTheme === 'spiderman' && (
                  <>
                    <img
                      src="/images/theme-spiderman.svg"
                      alt="Spider-Man"
                      width={34}
                      height={40}
                      style={{ width: 34, height: 40 }}
                      className="zs-spider-swing object-contain"
                    />
                    <span className="text-xs font-extrabold text-rose-600">
                      Spider-Verse Edition
                    </span>
                  </>
                )}
                {resolvedStudioTheme === 'winter' && (
                  <>
                    <img
                      src="/images/theme-christmas-tree.svg"
                      alt="Christmas Tree"
                      width={32}
                      height={38}
                      style={{ width: 32, height: 38 }}
                      className="object-contain"
                    />
                    <span className="text-xs font-extrabold text-sky-700">
                      December Snow &amp; Santa
                    </span>
                  </>
                )}
                {resolvedStudioTheme !== 'spiderman' && resolvedStudioTheme !== 'winter' && (
                  <>
                    <span className="w-2.5 h-2.5 rounded-full zs-pastel-btn" />
                    <span className="text-xs font-bold capitalize text-slate-700">
                      {resolvedStudioTheme} Edition
                    </span>
                  </>
                )}
              </div>

              """
if banner_pill_re.search(code):
    code = banner_pill_re.sub(animated_banner_emblem, code, count=1)

# 3c. Replace the broken un-sized corner SVG and faint dots with:
#     - Properly bounded 140x140 Spider-Web corner + Animated Swinging Spider-Man (spiderman theme)
#     - Visible Snowfall + Gliding Santa & Reindeer Sleigh across the winter sky (winter theme)
old_overlay_block_re = re.compile(
    r"\{\s*/\*\s*AMBIENT WINTER FROST & ARCHITECTURAL WEB FILIGREE.*?\{\s*/\*\s*ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL\s*\*/\s*\}",
    re.DOTALL,
)

new_animated_overlay_jsx = r"""{/* VISIBLE CHRISTMAS SNOWFALL + SANTA & REINDEER / SWINGING SPIDER-MAN (EXPLICIT SIZED, NON-BLOCKING) */}
      {resolvedStudioTheme === 'winter' && (
        <div
          aria-hidden="true"
          style={{ position: 'fixed', inset: 0, pointerEvents: 'none', overflow: 'hidden', zIndex: 45 }}
        >
          {/* Gliding Santa & Leaping Reindeer Sleigh across the upper sky */}
          <div className="zs-sleigh-runner">
            <img
              src="/images/theme-santa.svg"
              alt=""
              width={240}
              height={78}
              style={{ width: 240, height: 78, display: 'block' }}
            />
          </div>

          {/* Visible Drifting Snowflakes */}
          {ZEHRA_SNOWFLAKES.map((sf, idx) => (
            <span
              key={idx}
              style={{
                left: sf.left,
                fontSize: `${sf.size}px`,
                animationDuration: sf.dur,
                animationDelay: sf.delay,
                color: zehraTheme === 'dark' ? '#e0f2fe' : '#38bdf8',
                textShadow:
                  zehraTheme === 'dark'
                    ? '0 0 8px rgba(186, 230, 253, 0.7)'
                    : '0 1px 4px rgba(14, 116, 144, 0.35)',
              }}
              className="zs-visible-snowflake"
            >
              {sf.char}
            </span>
          ))}
        </div>
      )}

      {resolvedStudioTheme === 'spiderman' && (
        <div
          aria-hidden="true"
          style={{
            position: 'fixed',
            top: 0,
            right: 0,
            width: 165,
            height: 195,
            pointerEvents: 'none',
            overflow: 'hidden',
            zIndex: 45,
          }}
        >
          {/* Strictly Bounded 140x140 Top-Right Corner Web Filigree (Never Crosses Screen) */}
          <svg
            width="140"
            height="140"
            viewBox="0 0 140 140"
            style={{ position: 'absolute', top: 0, right: 0, width: 140, height: 140, opacity: 0.3 }}
            fill="none"
          >
            <path d="M140 0L25 25M140 0L55 75M140 0L105 115M140 0L0 10M140 0L130 140" stroke="#94a3b8" strokeWidth="1" />
            <path d="M105 8C110 26 122 38 136 42" stroke="#94a3b8" strokeWidth="1" />
            <path d="M74 14C84 46 102 64 132 74" stroke="#94a3b8" strokeWidth="1" />
            <path d="M44 22C60 68 84 90 124 104" stroke="#94a3b8" strokeWidth="1" />
          </svg>

          {/* Animated Swinging Spider-Man Suspended from Top Edge */}
          <div
            className="zs-spider-swing"
            style={{ position: 'absolute', top: -4, right: 16, width: 112, height: 136 }}
          >
            <img
              src="/images/theme-spiderman.svg"
              alt=""
              width={112}
              height={136}
              style={{ width: 112, height: 136, display: 'block' }}
            />
          </div>
        </div>
      )}

      {/* ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL */}"""

if old_overlay_block_re.search(code):
    code = old_overlay_block_re.sub(new_animated_overlay_jsx, code, count=1)
    print("Replaced broken overlay with bounded swinging Spider-Man & visible Santa/Reindeer/Snowfall!")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Animated Spider-Man theme and visible December Snowfall, Santa & Reindeer installed!")
