import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.realistic_snow.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.realistic_snow.bak"))

# ==============================================================================
# 1. REALISTIC SCULPTED SNOWDRIFTS WITH SUBSURFACE SHADOWS & CRYSTAL GLINTS
# ==============================================================================
realistic_snowbank_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="140" viewBox="0 0 1600 140" preserveAspectRatio="none" fill="none">
  <defs>
    <!-- Soft Atmospheric Mist Above Snowbank -->
    <linearGradient id="snowMistTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="100%" stop-color="#e6eef8" stop-opacity="0.45"/>
    </linearGradient>

    <!-- Distant Wind-Packed Snow Ridge -->
    <linearGradient id="snowDriftFar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f2f6fc" stop-opacity="0.92"/>
      <stop offset="55%" stop-color="#dce6f4" stop-opacity="0.96"/>
      <stop offset="100%" stop-color="#c6d5ea" stop-opacity="0.98"/>
    </linearGradient>

    <!-- Midground Sculpted Powder Drift -->
    <linearGradient id="snowDriftMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.97"/>
      <stop offset="48%" stop-color="#edf3fa" stop-opacity="0.98"/>
      <stop offset="100%" stop-color="#d2dfef" stop-opacity="1"/>
    </linearGradient>

    <!-- Subsurface Cool Glacial Shadow on Leeward Slopes -->
    <linearGradient id="snowLeewardShadow" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#bfd0e6" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#dbe6f4" stop-opacity="0.05"/>
    </linearGradient>

    <!-- Foreground Fresh Snow Cushion -->
    <linearGradient id="snowDriftFront" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="42%" stop-color="#f7fafe"/>
      <stop offset="100%" stop-color="#e3ecf7"/>
    </linearGradient>

    <!-- Crisp Sunlit / Moonlit Crest Highlight -->
    <linearGradient id="snowCrestRim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.3"/>
      <stop offset="25%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#ffffff" stop-opacity="0.7"/>
      <stop offset="85%" stop-color="#ffffff" stop-opacity="0.98"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.4"/>
    </linearGradient>
  </defs>

  <!-- Subtle Ground Frost Mist -->
  <rect x="0" y="18" width="1600" height="54" fill="url(#snowMistTop)"/>

  <!-- Layer 1: Soft Rolling Background Snowbank -->
  <path d="M-20 62C110 42 230 74 385 54C540 34 685 72 850 50C1015 28 1170 68 1335 46C1465 29 1545 52 1620 44V140H-20V62Z" fill="url(#snowDriftFar)"/>

  <!-- Layer 2: Midground Sculpted Snowdrifts with Leeward Slope Shading -->
  <path d="M-20 80C135 56 290 92 465 70C640 48 805 88 985 66C1165 44 1325 84 1485 62C1545 54 1585 64 1620 60V140H-20V80Z" fill="url(#snowDriftMid)"/>
  <!-- Leeward Slope Contours -->
  <path d="M135 66C210 74 285 90 365 86C295 72 215 62 135 66Z" fill="url(#snowLeewardShadow)"/>
  <path d="M640 58C720 68 795 86 880 82C805 66 725 54 640 58Z" fill="url(#snowLeewardShadow)"/>
  <path d="M1165 54C1245 64 1320 82 1405 78C1330 62 1250 50 1165 54Z" fill="url(#snowLeewardShadow)"/>
  <!-- Luminous Crest Highlight -->
  <path d="M-20 80C135 56 290 92 465 70C640 48 805 88 985 66C1165 44 1325 84 1485 62C1545 54 1585 64 1620 60" stroke="url(#snowCrestRim)" stroke-width="2" fill="none"/>

  <!-- Layer 3: Foreground Deep Powder Snowbank -->
  <path d="M-20 100C155 78 330 112 520 92C710 72 890 110 1085 88C1275 66 1445 104 1620 86V140H-20V100Z" fill="url(#snowDriftFront)"/>
  <path d="M-20 100C155 78 330 112 520 92C710 72 890 110 1085 88C1275 66 1445 104 1620 86" stroke="#ffffff" stroke-width="2.2" fill="none" opacity="0.9"/>

  <!-- Subtle Wind-Swept Powder Ripples -->
  <path d="M210 114C285 108 365 116 445 111" stroke="#cbd9ec" stroke-width="1.3" stroke-linecap="round" opacity="0.55"/>
  <path d="M760 112C845 105 930 115 1015 109" stroke="#cbd9ec" stroke-width="1.3" stroke-linecap="round" opacity="0.55"/>
  <path d="M1260 108C1345 101 1425 111 1510 105" stroke="#cbd9ec" stroke-width="1.3" stroke-linecap="round" opacity="0.55"/>

  <!-- Delicate Ice-Crystal Sparkle Glints on the Snow Surface -->
  <g fill="#ffffff">
    <circle cx="185" cy="96" r="1.8" opacity="0.95"/>
    <circle cx="342" cy="106" r="1.4" opacity="0.85"/>
    <circle cx="518" cy="94" r="2" opacity="0.95"/>
    <circle cx="695" cy="104" r="1.5" opacity="0.8"/>
    <circle cx="882" cy="98" r="1.9" opacity="0.95"/>
    <circle cx="1075" cy="90" r="2.1" opacity="0.95"/>
    <circle cx="1245" cy="102" r="1.6" opacity="0.85"/>
    <circle cx="1395" cy="92" r="2.2" opacity="0.98"/>
    <circle cx="1510" cy="96" r="1.7" opacity="0.9"/>
  </g>
</svg>
"""
(public_images_dir / "snow-mountain-range.svg").write_text(realistic_snowbank_svg, encoding="utf-8")

# ==============================================================================
# 2. ADD REALISTIC 3-LAYER RADIAL SNOWFALL PHYSICS TO FRONTEND/APP/GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
real_snow_marker = "/* === ZEHRA STUDIO MULTI-DEPTH REALISTIC SNOWFALL === */"
if real_snow_marker in css_code:
    css_code = css_code.split(real_snow_marker)[0].rstrip()

realistic_snow_css = r"""

/* === ZEHRA STUDIO MULTI-DEPTH REALISTIC SNOWFALL === */
@keyframes zsRealSnowSwayLeft {
  0% {
    transform: translate3d(0px, -6vh, 0) scale(0.92);
    opacity: 0;
  }
  10% {
    opacity: var(--flake-opacity, 0.85);
  }
  35% {
    transform: translate3d(-22px, 32vh, 0) scale(1);
  }
  70% {
    transform: translate3d(18px, 68vh, 0) scale(0.98);
  }
  90% {
    opacity: var(--flake-opacity, 0.8);
  }
  100% {
    transform: translate3d(-12px, 104vh, 0) scale(0.94);
    opacity: 0;
  }
}

@keyframes zsRealSnowSwayRight {
  0% {
    transform: translate3d(0px, -6vh, 0) scale(0.95);
    opacity: 0;
  }
  10% {
    opacity: var(--flake-opacity, 0.85);
  }
  38% {
    transform: translate3d(26px, 35vh, 0) scale(1.03);
  }
  72% {
    transform: translate3d(-16px, 70vh, 0) scale(0.98);
  }
  90% {
    opacity: var(--flake-opacity, 0.8);
  }
  100% {
    transform: translate3d(14px, 104vh, 0) scale(0.94);
    opacity: 0;
  }
}

.zs-real-flake {
  position: fixed;
  top: -5vh;
  border-radius: 9999px;
  pointer-events: none;
  user-select: none;
  z-index: 42;
  will-change: transform, opacity;
  animation-timing-function: ease-in-out;
  animation-iteration-count: infinite;
}

/* Light Mode: Crisp white snow cores with subtle glacial-slate rim so flakes show clearly on ivory/light cards */
[data-theme='light'] .zs-real-flake--near {
  background: radial-gradient(circle at 35% 35%, rgba(255, 255, 255, 0.98) 0%, rgba(226, 236, 248, 0.72) 58%, rgba(186, 206, 232, 0) 100%);
  box-shadow: 0 1px 4px rgba(100, 125, 160, 0.24);
  filter: blur(1.2px);
}

[data-theme='light'] .zs-real-flake--mid {
  background: radial-gradient(circle at 35% 35%, #ffffff 0%, rgba(235, 243, 252, 0.92) 62%, rgba(186, 206, 232, 0) 100%);
  box-shadow: 0 0 3px rgba(95, 120, 155, 0.34);
}

[data-theme='light'] .zs-real-flake--far {
  background: radial-gradient(circle, rgba(255, 255, 255, 0.95) 0%, rgba(175, 198, 226, 0.45) 75%, transparent 100%);
  box-shadow: 0 0 2px rgba(95, 120, 155, 0.28);
}

/* Dark Mode: Luminous moonlight-silver & pure white powder flakes */
[data-theme='dark'] .zs-real-flake--near {
  background: radial-gradient(circle at 35% 35%, rgba(255, 255, 255, 0.95) 0%, rgba(219, 234, 254, 0.55) 55%, rgba(186, 230, 253, 0) 100%);
  box-shadow: 0 0 10px rgba(224, 242, 254, 0.35);
  filter: blur(1.4px);
}

[data-theme='dark'] .zs-real-flake--mid {
  background: radial-gradient(circle at 35% 35%, #ffffff 0%, rgba(224, 242, 254, 0.85) 60%, rgba(186, 230, 253, 0) 100%);
  box-shadow: 0 0 6px rgba(224, 242, 254, 0.45);
}

[data-theme='dark'] .zs-real-flake--far {
  background: radial-gradient(circle, rgba(248, 250, 252, 0.9) 0%, rgba(203, 213, 225, 0.35) 75%, transparent 100%);
}

/* Refined bottom snowbank height & smooth Dark Mode moonlight blend */
.zs-snow-mountain-footer {
  height: 92px !important;
}

[data-theme='light'] .zs-snow-mountain-footer {
  opacity: 0.92 !important;
}

[data-theme='dark'] .zs-snow-mountain-footer {
  opacity: 0.44 !important;
  filter: brightness(0.76) contrast(1.06) !important;
}

.zs-xmas-tree-backdrop {
  bottom: 22px !important;
  right: 1.5rem !important;
}
"""
globals_file.write_text(css_code + realistic_snow_css, encoding="utf-8")

# ==============================================================================
# 3. UPDATE FRONTEND/APP/PAGE.TSX — 48 MULTI-DEPTH REALISTIC SNOWFLAKES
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

# 3a. Replace ZEHRA_SNOWFLAKES with 48 deterministic multi-depth organic snow particles
old_sf_re = re.compile(r"const ZEHRA_SNOWFLAKES = \[.*?\];", re.DOTALL)
realistic_snowflakes_array = r"""const ZEHRA_SNOWFLAKES: Array<{
    left: string;
    size: number;
    dur: string;
    delay: string;
    layer: 'near' | 'mid' | 'far';
    opacity: number;
    sway: 'left' | 'right';
  }> = [
    // Near Soft-Focus Bokeh Flakes (8)
    { left: '6%', size: 12, dur: '11s', delay: '0s', layer: 'near', opacity: 0.78, sway: 'right' },
    { left: '19%', size: 14, dur: '13s', delay: '3.2s', layer: 'near', opacity: 0.72, sway: 'left' },
    { left: '34%', size: 11, dur: '10.5s', delay: '6.1s', layer: 'near', opacity: 0.8, sway: 'right' },
    { left: '49%', size: 15, dur: '14s', delay: '1.8s', layer: 'near', opacity: 0.68, sway: 'left' },
    { left: '63%', size: 12, dur: '12s', delay: '4.7s', layer: 'near', opacity: 0.76, sway: 'right' },
    { left: '77%', size: 13, dur: '13.5s', delay: '2.4s', layer: 'near', opacity: 0.74, sway: 'left' },
    { left: '88%', size: 11, dur: '11.5s', delay: '5.5s', layer: 'near', opacity: 0.78, sway: 'right' },
    { left: '95%', size: 14, dur: '12.8s', delay: '0.9s', layer: 'near', opacity: 0.7, sway: 'left' },

    // Midground Crisp Snowflakes (20)
    { left: '3%', size: 6, dur: '13s', delay: '0.5s', layer: 'mid', opacity: 0.9, sway: 'right' },
    { left: '9%', size: 5, dur: '15s', delay: '2.1s', layer: 'mid', opacity: 0.85, sway: 'left' },
    { left: '14%', size: 7, dur: '12.5s', delay: '4.4s', layer: 'mid', opacity: 0.92, sway: 'right' },
    { left: '21%', size: 5.5, dur: '16s', delay: '1.1s', layer: 'mid', opacity: 0.86, sway: 'left' },
    { left: '26%', size: 6.5, dur: '13.8s', delay: '5.8s', layer: 'mid', opacity: 0.9, sway: 'right' },
    { left: '31%', size: 5, dur: '15.2s', delay: '3.0s', layer: 'mid', opacity: 0.84, sway: 'left' },
    { left: '37%', size: 7, dur: '12.2s', delay: '6.6s', layer: 'mid', opacity: 0.92, sway: 'right' },
    { left: '42%', size: 5.5, dur: '14.6s', delay: '0.8s', layer: 'mid', opacity: 0.88, sway: 'left' },
    { left: '47%', size: 6, dur: '13.4s', delay: '4.1s', layer: 'mid', opacity: 0.9, sway: 'right' },
    { left: '53%', size: 7, dur: '15.8s', delay: '2.3s', layer: 'mid', opacity: 0.92, sway: 'left' },
    { left: '58%', size: 5, dur: '12.9s', delay: '5.1s', layer: 'mid', opacity: 0.85, sway: 'right' },
    { left: '64%', size: 6.5, dur: '14.4s', delay: '1.6s', layer: 'mid', opacity: 0.9, sway: 'left' },
    { left: '69%', size: 5.5, dur: '16.2s', delay: '3.7s', layer: 'mid', opacity: 0.86, sway: 'right' },
    { left: '74%', size: 7, dur: '13.1s', delay: '6.2s', layer: 'mid', opacity: 0.92, sway: 'left' },
    { left: '79%', size: 5, dur: '15.4s', delay: '0.4s', layer: 'mid', opacity: 0.85, sway: 'right' },
    { left: '84%', size: 6.5, dur: '12.6s', delay: '4.9s', layer: 'mid', opacity: 0.9, sway: 'left' },
    { left: '89%', size: 5.5, dur: '14.8s', delay: '2.7s', layer: 'mid', opacity: 0.88, sway: 'right' },
    { left: '93%', size: 6.5, dur: '13.6s', delay: '5.4s', layer: 'mid', opacity: 0.9, sway: 'left' },
    { left: '97%', size: 5, dur: '15.1s', delay: '1.9s', layer: 'mid', opacity: 0.84, sway: 'right' },
    { left: '16%', size: 6, dur: '14.1s', delay: '6.9s', layer: 'mid', opacity: 0.88, sway: 'left' },

    // Background Fine Snow Dust (20)
    { left: '2%', size: 3, dur: '18s', delay: '0.2s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '7%', size: 3.5, dur: '20s', delay: '3.5s', layer: 'far', opacity: 0.78, sway: 'right' },
    { left: '12%', size: 2.5, dur: '19s', delay: '6.8s', layer: 'far', opacity: 0.68, sway: 'left' },
    { left: '17%', size: 3.5, dur: '21s', delay: '1.4s', layer: 'far', opacity: 0.76, sway: 'right' },
    { left: '24%', size: 3, dur: '18.5s', delay: '4.6s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '29%', size: 2.5, dur: '22s', delay: '2.8s', layer: 'far', opacity: 0.66, sway: 'right' },
    { left: '35%', size: 3.5, dur: '19.5s', delay: '5.9s', layer: 'far', opacity: 0.78, sway: 'left' },
    { left: '40%', size: 3, dur: '20.5s', delay: '0.9s', layer: 'far', opacity: 0.72, sway: 'right' },
    { left: '45%', size: 2.5, dur: '18.2s', delay: '4.0s', layer: 'far', opacity: 0.68, sway: 'left' },
    { left: '51%', size: 3.5, dur: '21.5s', delay: '7.1s', layer: 'far', opacity: 0.76, sway: 'right' },
    { left: '56%', size: 3, dur: '19.2s', delay: '2.2s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '61%', size: 2.5, dur: '20.8s', delay: '5.3s', layer: 'far', opacity: 0.68, sway: 'right' },
    { left: '66%', size: 3.5, dur: '18.8s', delay: '1.3s', layer: 'far', opacity: 0.78, sway: 'left' },
    { left: '71%', size: 3, dur: '21.2s', delay: '4.5s', layer: 'far', opacity: 0.72, sway: 'right' },
    { left: '76%', size: 2.5, dur: '19.8s', delay: '6.4s', layer: 'far', opacity: 0.66, sway: 'left' },
    { left: '81%', size: 3.5, dur: '20.2s', delay: '3.1s', layer: 'far', opacity: 0.76, sway: 'right' },
    { left: '86%', size: 3, dur: '18.6s', delay: '5.7s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '91%', size: 2.5, dur: '21.8s', delay: '1.7s', layer: 'far', opacity: 0.68, sway: 'right' },
    { left: '94%', size: 3.5, dur: '19.4s', delay: '4.2s', layer: 'far', opacity: 0.78, sway: 'left' },
    { left: '99%', size: 3, dur: '20.6s', delay: '2.6s', layer: 'far', opacity: 0.72, sway: 'right' },
  ];"""

if old_sf_re.search(code):
    code = old_sf_re.sub(realistic_snowflakes_array, code, count=1)

# 3b. Render the realistic radial snow flakes whenever `christmasBgEnabled || resolvedStudioTheme === 'winter'`
#     and replace the old `❄` emoji snowflake spans inside the `winter` block
old_winter_flakes_re = re.compile(
    r"\{\s*/\*\s*Visible Drifting Snowflakes\s*\*/\s*\}\s*\{ZEHRA_SNOWFLAKES\.map\(\(sf, idx\) => \(.*?\)\)\}",
    re.DOTALL,
)
if old_winter_flakes_re.search(code):
    code = old_winter_flakes_re.sub("{/* Realistic multi-depth snowfall rendered globally below */}", code, count=1)

# Inject the 3-layer realistic snowfall right inside the holiday landscape block
holiday_anchor = "{/* Stagnant Alpine Snow Mountain Range Anchored at the Bottom of the Website */}"
if holiday_anchor in code and "zs-real-flake" not in code:
    realistic_snow_render_jsx = r"""{/* Realistic Multi-Depth Falling Snow (Near Bokeh, Mid Crisp Flakes & Far Powder Dust) */}
          <div
            aria-hidden="true"
            style={{ position: 'fixed', inset: 0, pointerEvents: 'none', overflow: 'hidden', zIndex: 42 }}
          >
            {ZEHRA_SNOWFLAKES.map((sf, idx) => (
              <span
                key={`real-snow-${idx}`}
                style={
                  {
                    left: sf.left,
                    width: `${sf.size}px`,
                    height: `${sf.size}px`,
                    animationName:
                      sf.sway === 'left' ? 'zsRealSnowSwayLeft' : 'zsRealSnowSwayRight',
                    animationDuration: sf.dur,
                    animationDelay: sf.delay,
                    '--flake-opacity': sf.opacity,
                  } as React.CSSProperties
                }
                className={`zs-real-flake zs-real-flake--${sf.layer}`}
              />
            ))}
          </div>

          """
    code = code.replace(holiday_anchor, realistic_snow_render_jsx + holiday_anchor, 1)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Realistic 3-depth falling snow and sculpted bottom snowdrifts installed!")
