import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.realistic_snow_mt.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.realistic_snow_mt.bak"))

# ==============================================================================
# 1. REALISTIC PAINTERLY SANTA & REINDEER SLEIGH VECTOR (THEME-SANTA.SVG)
# ==============================================================================
realistic_santa_reindeer_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="340" height="114" viewBox="0 0 520 175" fill="none">
  <defs>
    <radialGradient id="lanternAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef3c7" stop-opacity="0.95"/>
      <stop offset="45%" stop-color="#f59e0b" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="velvetCoat" x1="80" y1="35" x2="175" y2="135" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#b91c1c"/>
      <stop offset="55%" stop-color="#881337"/>
      <stop offset="100%" stop-color="#4c0519"/>
    </linearGradient>
    <linearGradient id="sleighBody" x1="40" y1="65" x2="195" y2="142" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#991b1b"/>
      <stop offset="50%" stop-color="#6b1426"/>
      <stop offset="100%" stop-color="#3b0a14"/>
    </linearGradient>
    <linearGradient id="brassGold" x1="35" y1="70" x2="210" y2="155" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fef3c7"/>
      <stop offset="45%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#926c24"/>
    </linearGradient>
    <linearGradient id="shearlingFur" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </linearGradient>
    <linearGradient id="reindeerChestnut" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#8c5432"/>
      <stop offset="55%" stop-color="#5c341d"/>
      <stop offset="100%" stop-color="#361c0e"/>
    </linearGradient>
    <linearGradient id="reindeerFar" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#6b3e24"/>
      <stop offset="100%" stop-color="#2e170b"/>
    </linearGradient>
  </defs>

  <!-- Subtle Atmospheric Stardust Wake Behind Sleigh -->
  <path d="M6 126C36 120 62 128 92 122" stroke="#fde68a" stroke-width="1.4" stroke-linecap="round" stroke-dasharray="3 5" opacity="0.55"/>
  <path d="M18 136C44 132 68 138 94 133" stroke="#e2e8f0" stroke-width="1.1" stroke-linecap="round" stroke-dasharray="2 6" opacity="0.45"/>

  <!-- ================= REAR / FAR REINDEER (PERSPECTIVE PAIR) ================= -->
  <g transform="translate(262, 34) scale(0.92)" opacity="0.88">
    <!-- Hind legs in mid-stride -->
    <path d="M22 64L8 78L2 82M28 65L16 83L11 88" stroke="#2e170b" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Sculpted Torso & Arched Neck -->
    <path d="M18 54C26 46 46 45 62 47L75 26C78 21 84 21 86 26L80 48C78 58 64 66 44 66C30 66 20 62 18 54Z" fill="url(#reindeerFar)"/>
    <!-- White Throat & Underbelly -->
    <path d="M32 64C44 65 62 62 72 54L77 35L72 35L64 52C54 58 42 61 32 64Z" fill="#e2e8f0" opacity="0.65"/>
    <!-- Forelegs reaching forward -->
    <path d="M68 56L84 68L92 66M64 59L78 75L86 76" stroke="#2e170b" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Head & Muzzle -->
    <path d="M76 24L93 22C96 22 97 26 94 28L82 32Z" fill="url(#reindeerFar)"/>
    <path d="M75 23L71 17L76 20Z" fill="#4a2815"/>
    <!-- Multi-branched Antlers -->
    <path d="M78 21C75 11 71 5 66 2M74 12L68 10M76 8L73 3M81 21C82 11 86 5 91 2M84 12L90 10" stroke="#d6c5b3" stroke-width="1.5" stroke-linecap="round"/>
  </g>

  <!-- ================= MID REINDEER (FOREGROUND) ================= -->
  <g transform="translate(242, 48)">
    <!-- Hind legs in powerful gallop -->
    <path d="M20 64L4 78L-2 82M27 65L14 84L8 89" stroke="#361c0e" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M-2 82L-5 84M8 89L5 91" stroke="#0f172a" stroke-width="4.5" stroke-linecap="round"/>
    <!-- Sculpted Torso, Haunch & Arched Neck -->
    <path d="M16 53C24 44 46 43 64 46L78 23C81 18 88 19 90 25L83 48C80 60 65 68 44 68C28 68 18 62 16 53Z" fill="url(#reindeerChestnut)"/>
    <!-- Rim Highlight Along Back & Neck -->
    <path d="M20 50C32 44 50 44 65 46L78 24" stroke="#d6a87c" stroke-width="1.4" stroke-linecap="round" opacity="0.7"/>
    <!-- Cream Chest & Belly Shading -->
    <path d="M30 65C45 67 64 63 75 54L81 33L76 33L67 52C56 59 42 62 30 65Z" fill="#f1f5f9" opacity="0.78"/>
    <!-- Forelegs reaching forward -->
    <path d="M71 56L89 69L98 67M66 59L82 77L91 78" stroke="#361c0e" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M98 67L101 67M91 78L94 79" stroke="#0f172a" stroke-width="4.4" stroke-linecap="round"/>
    <!-- Detailed Head, Ear & Eye -->
    <path d="M79 22L97 20C101 20 102 25 98 28L85 32Z" fill="url(#reindeerChestnut)"/>
    <path d="M78 21L73 14L79 18Z" fill="#5c341d"/>
    <circle cx="88" cy="23" r="1.4" fill="#0f172a"/>
    <circle cx="99.5" cy="22.5" r="1.6" fill="#1e293b"/>
    <!-- Branching Antlers -->
    <path d="M81 19C78 9 73 3 67 0M77 11L70 9M79 6L75 1M84 19C86 9 90 3 96 0M87 11L94 9" stroke="#e7d7c5" stroke-width="1.7" stroke-linecap="round"/>
    <!-- Leather Harness & Brass Bell -->
    <path d="M62 45L74 61" stroke="#1c1917" stroke-width="3.2" stroke-linecap="round"/>
    <circle cx="71" cy="57" r="2.5" fill="#fbbf24"/>
  </g>

  <!-- ================= LEAD REINDEER (RUDOLPH) ================= -->
  <g transform="translate(362, 34)">
    <!-- Hind legs -->
    <path d="M20 64L3 79L-3 83M27 65L13 85L7 90" stroke="#361c0e" stroke-width="4.3" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M-3 83L-6 85M7 90L4 92" stroke="#0f172a" stroke-width="4.6" stroke-linecap="round"/>
    <!-- Sculpted Muscular Body & Neck -->
    <path d="M16 53C25 43 47 42 66 45L80 21C83 16 90 17 92 23L85 48C82 60 66 69 44 69C28 69 18 62 16 53Z" fill="url(#reindeerChestnut)"/>
    <path d="M20 50C33 43 51 43 67 45L80 22" stroke="#e5b88b" stroke-width="1.5" stroke-linecap="round" opacity="0.75"/>
    <path d="M30 66C46 68 65 64 77 54L83 32L78 32L68 52C57 60 42 63 30 66Z" fill="#f8fafc" opacity="0.82"/>
    <!-- Forelegs -->
    <path d="M73 56L92 69L102 66M68 59L85 78L94 79" stroke="#361c0e" stroke-width="4.1" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M102 66L105 66M94 79L97 80" stroke="#0f172a" stroke-width="4.5" stroke-linecap="round"/>
    <!-- Head & Subtle Warm Nose Glow -->
    <path d="M81 20L100 18C104 18 105 23 101 26L87 31Z" fill="url(#reindeerChestnut)"/>
    <path d="M80 19L75 12L81 16Z" fill="#5c341d"/>
    <circle cx="90" cy="21.5" r="1.5" fill="#0f172a"/>
    <circle cx="102.5" cy="20.5" r="5.5" fill="url(#lanternAura)"/>
    <circle cx="102.5" cy="20.5" r="2.2" fill="#e11d48"/>
    <!-- Tall Branching Antlers -->
    <path d="M83 17C80 6 75 0 68 -3M79 9L71 7M81 4L77 -2M86 17C88 6 93 0 99 -3M89 9L97 7" stroke="#f3e5d5" stroke-width="1.8" stroke-linecap="round"/>
    <!-- Leather Harness & Brass Bell -->
    <path d="M64 44L76 61" stroke="#1c1917" stroke-width="3.4" stroke-linecap="round"/>
    <circle cx="73" cy="57" r="2.7" fill="#fbbf24"/>
  </g>

  <!-- ================= LEATHER REINS & TRACES ================= -->
  <path d="M174 84C224 94 276 92 312 88C354 84 394 78 434 74" stroke="#451a03" stroke-width="1.6" fill="none"/>
  <path d="M174 87C228 102 282 106 318 104C360 101 398 95 436 90" stroke="#92400e" stroke-width="1.2" stroke-dasharray="4 2" fill="none" opacity="0.85"/>

  <!-- ================= REALISTIC SANTA CLAUS IN SLEIGH ================= -->
  <!-- Gift Sack & Wrapped Parcels in Rear of Sleigh -->
  <path d="M66 94C62 74 74 60 92 62C106 64 114 78 110 96H66Z" fill="#78350f"/>
  <rect x="74" y="68" width="16" height="14" rx="2" transform="rotate(-10 74 68)" fill="#1e3a8a" stroke="#fde68a" stroke-width="1.2"/>
  <rect x="92" y="65" width="14" height="15" rx="2" transform="rotate(8 92 65)" fill="#065f46" stroke="#fde68a" stroke-width="1.2"/>

  <!-- Santa's Plush Velvet Coat & Fur Trim -->
  <path d="M104 98C104 72 118 58 138 58C154 58 164 68 168 82L156 98H104Z" fill="url(#velvetCoat)"/>
  <!-- White Shearling Fur Shoulder Cape & Trim -->
  <path d="M116 62C126 68 144 68 154 62C156 68 150 74 136 74C122 74 114 68 116 62Z" fill="url(#shearlingFur)"/>
  <!-- Santa's Extended Arm Holding Reins -->
  <path d="M144 68C156 72 166 78 175 84" stroke="url(#velvetCoat)" stroke-width="11" stroke-linecap="round"/>
  <circle cx="174" cy="83" r="4.5" fill="url(#shearlingFur)"/>
  <circle cx="177" cy="85" r="4" fill="#451a03"/>

  <!-- Realistic Sculpted Santa Head, Beard & Velvet Cap -->
  <circle cx="137" cy="49" r="10.5" fill="#f3c6a5"/>
  <!-- Rosy Cheek & Eye -->
  <circle cx="141" cy="50" r="2.2" fill="#e11d48" opacity="0.35"/>
  <circle cx="142" cy="46.5" r="1.3" fill="#1e293b"/>
  <!-- Layered Flowing Beard & Mustache -->
  <path d="M128 50C126 64 134 74 144 73C152 72 154 62 149 52C145 55 136 55 128 50Z" fill="url(#shearlingFur)"/>
  <path d="M135 51C140 48 146 49 149 52C145 55 139 55 135 51Z" fill="#ffffff"/>
  <!-- Plush Crimson Hat with Shearling Band & Pom-Pom -->
  <path d="M125 43C126 30 138 24 150 29C156 32 158 38 156 44L145 43H125Z" fill="url(#velvetCoat)"/>
  <rect x="124" y="40" width="24" height="5.5" rx="2.7" fill="url(#shearlingFur)"/>
  <circle cx="157" cy="43" r="4" fill="url(#shearlingFur)"/>

  <!-- ================= ORNATE VICTORIAN SLEIGH & BRASS RUNNERS ================= -->
  <!-- Brass Runners -->
  <path d="M46 138H186C198 138 206 130 206 120C206 113 200 110 195 114" stroke="url(#brassGold)" stroke-width="3.5" stroke-linecap="round" fill="none"/>
  <path d="M74 138L80 124M124 138L124 124M168 138L164 124" stroke="url(#brassGold)" stroke-width="2.6" stroke-linecap="round"/>

  <!-- Sculpted Sleigh Carriage -->
  <path d="M52 84C56 108 68 124 94 124H172C184 124 192 114 190 100C182 104 170 104 158 98C144 91 132 94 116 94C96 94 78 76 52 84Z" fill="url(#sleighBody)" stroke="url(#brassGold)" stroke-width="2.2"/>
  <!-- Gilded Scroll Filigree on Sleigh Side -->
  <path d="M72 98C92 110 128 112 168 108" stroke="url(#brassGold)" stroke-width="1.6" stroke-linecap="round" opacity="0.85"/>

  <!-- Warm Bow Lantern Glow -->
  <circle cx="193" cy="96" r="16" fill="url(#lanternAura)"/>
  <rect x="189" y="91" width="8" height="10" rx="2" fill="#fef3c7" stroke="#b45309" stroke-width="1.3"/>
</svg>
"""
(public_images_dir / "theme-santa.svg").write_text(realistic_santa_reindeer_svg, encoding="utf-8")

# ==============================================================================
# 2. STAGNANT ALPINE SNOW MOUNTAIN RANGE FOR BOTTOM OF WEBSITE
# ==============================================================================
snow_mountain_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="220" viewBox="0 0 1600 220" preserveAspectRatio="none" fill="none">
  <defs>
    <!-- Sunlit / Moonlit Snow Mountain Facet -->
    <linearGradient id="snowRidgeLight" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#eef3f9"/>
      <stop offset="100%" stop-color="#dbe4f0"/>
    </linearGradient>
    <!-- Alpine Shadow Facet -->
    <linearGradient id="snowRidgeShadow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#cbd7e8"/>
      <stop offset="60%" stop-color="#aebfd6"/>
      <stop offset="100%" stop-color="#94a8c4"/>
    </linearGradient>
    <!-- Foreground Stagnant Snowbank Gradient -->
    <linearGradient id="foregroundSnowDrift" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="48%" stop-color="#f4f7fb"/>
      <stop offset="100%" stop-color="#e3ebf5"/>
    </linearGradient>
  </defs>

  <!-- Distant Mountain Range (Left & Center-Left Peaks) -->
  <polygon points="-40,220 150,64 340,220" fill="url(#snowRidgeShadow)"/>
  <polygon points="150,64 235,220 340,220" fill="url(#snowRidgeLight)"/>

  <polygon points="220,220 430,44 650,220" fill="url(#snowRidgeShadow)"/>
  <polygon points="430,44 545,220 650,220" fill="url(#snowRidgeLight)"/>

  <!-- Center Alpine Saddle & Peak -->
  <polygon points="540,220 770,72 990,220" fill="url(#snowRidgeShadow)"/>
  <polygon points="770,72 885,220 990,220" fill="url(#snowRidgeLight)"/>

  <!-- Right Alpine Peaks (Framing the Frosted Christmas Tree) -->
  <polygon points="880,220 1120,40 1350,220" fill="url(#snowRidgeShadow)"/>
  <polygon points="1120,40 1245,220 1350,220" fill="url(#snowRidgeLight)"/>

  <polygon points="1220,220 1445,56 1660,220" fill="url(#snowRidgeShadow)"/>
  <polygon points="1445,56 1555,220 1660,220" fill="url(#snowRidgeLight)"/>

  <!-- Distant Frosted Pine Silhouettes in Mountain Valleys -->
  <g fill="#6b8299" opacity="0.45">
    <polygon points="335,176 323,204 347,204"/>
    <polygon points="354,182 344,206 364,206"/>
    <polygon points="755,178 743,206 767,206"/>
    <polygon points="776,184 766,208 786,208"/>
    <polygon points="1115,174 1102,204 1128,204"/>
    <polygon points="1138,180 1127,206 1149,206"/>
  </g>

  <!-- Stagnant Accumulated Snow Mountain Drift Along the Entire Bottom Edge -->
  <path d="M-20 176C110 152 240 186 395 168C550 150 695 184 855 166C1015 148 1175 184 1340 164C1460 150 1545 168 1620 160V220H-20V176Z" fill="#dce6f2" opacity="0.92"/>
  <path d="M-20 190C135 170 285 198 455 182C625 166 785 198 960 180C1135 162 1300 196 1465 178C1535 170 1585 178 1620 174V220H-20V190Z" fill="url(#foregroundSnowDrift)"/>
</svg>
"""
(public_images_dir / "snow-mountain-range.svg").write_text(snow_mountain_svg, encoding="utf-8")

# ==============================================================================
# 2. UPDATE FRONTEND/APP/GLOBALS.CSS — SLEIGH SCALE & STAGNANT SNOW MOUNTAIN
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
mt_marker = "/* === ZEHRA STUDIO STAGNANT BOTTOM SNOW MOUNTAIN & REALISTIC SLEIGH === */"
if mt_marker in css_code:
    css_code = css_code.split(mt_marker)[0].rstrip()

snow_mountain_css = r"""

/* === ZEHRA STUDIO STAGNANT BOTTOM SNOW MOUNTAIN & REALISTIC SLEIGH === */
.zs-sleigh-runner {
  width: 340px !important;
  height: 114px !important;
  top: 12px !important;
  animation: zsSleighFlyAcross 26s linear infinite !important;
}

.zs-snow-mountain-footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  width: 100vw;
  height: 155px;
  pointer-events: none;
  user-select: none;
  z-index: 1;
  transition: opacity 0.35s ease;
}

[data-theme='light'] .zs-snow-mountain-footer {
  opacity: 0.78;
}

[data-theme='dark'] .zs-snow-mountain-footer {
  opacity: 0.56;
  filter: brightness(0.72) contrast(1.08);
}

/* Position the frosted Christmas tree gracefully atop the right-side snow mountain ridge */
.zs-xmas-tree-backdrop {
  bottom: 32px !important;
  right: 1.5rem !important;
}
"""
globals_file.write_text(css_code + snow_mountain_css, encoding="utf-8")

# ==============================================================================
# 3. UPDATE FRONTEND/APP/PAGE.TSX — RENDER REALISTIC SLEIGH & SNOW MOUNTAINS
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

# 3a. Update the sleigh image dimensions inside the `winter` theme block
old_sleigh_img_re = re.compile(
    r'<div className="zs-sleigh-runner">\s*<img\s+src="/images/theme-santa\.svg"[^/]*/>\s*</div>',
    re.DOTALL,
)
new_sleigh_img_jsx = r"""<div className="zs-sleigh-runner">
            <img
              src="/images/theme-santa.svg"
              alt=""
              width={340}
              height={114}
              style={{ width: 340, height: 114, display: 'block' }}
            />
          </div>"""
if old_sleigh_img_re.search(code):
    code = old_sleigh_img_re.sub(new_sleigh_img_jsx, code, count=1)

# 3b. Replace the Christmas tree backdrop block with the combined:
#     - Realistic Santa & Reindeer sleigh (when not already rendered by winter theme)
#     - Stagnant bottom snow mountain range across the bottom of the website
#     - Frosted Christmas tree resting on the right snow mountain slope
old_tree_block_re = re.compile(
    r"\{\s*/\*\s*EDITORIAL FROSTED CHRISTMAS TREE BACKGROUND LAYER \(NON-BLOCKING\)\s*\*/\s*\}\s*\{christmasBgEnabled && \(\s*<div aria-hidden=\"true\" className=\"zs-xmas-tree-backdrop\">.*?</div>\s*\)\}",
    re.DOTALL,
)

new_holiday_landscape_jsx = r"""{/* EDITORIAL FROSTED CHRISTMAS TREE + STAGNANT BOTTOM SNOW MOUNTAIN + REALISTIC SLEIGH */}
      {(christmasBgEnabled || resolvedStudioTheme === 'winter') && (
        <>
          {resolvedStudioTheme !== 'winter' && (
            <div
              aria-hidden="true"
              style={{ position: 'fixed', inset: 0, pointerEvents: 'none', overflow: 'hidden', zIndex: 45 }}
            >
              <div className="zs-sleigh-runner">
                <img
                  src="/images/theme-santa.svg"
                  alt=""
                  width={340}
                  height={114}
                  style={{ width: 340, height: 114, display: 'block' }}
                />
              </div>
            </div>
          )}

          {/* Stagnant Alpine Snow Mountain Range Anchored at the Bottom of the Website */}
          <div aria-hidden="true" className="zs-snow-mountain-footer">
            <img
              src="/images/snow-mountain-range.svg"
              alt=""
              width={1600}
              height={220}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: 'bottom center',
                display: 'block',
              }}
            />
          </div>

          {/* Frosted Christmas Tree Resting on the Right Snow Mountain Ridge */}
          <div aria-hidden="true" className="zs-xmas-tree-backdrop">
            <img
              src="/images/editorial-christmas-tree-bg.svg"
              alt=""
              width={420}
              height={500}
              style={{ width: '100%', height: 'auto', display: 'block' }}
            />
          </div>
        </>
      )}"""

if old_tree_block_re.search(code):
    code = old_tree_block_re.sub(new_holiday_landscape_jsx, code, count=1)
    print("Upgraded holiday backdrop with realistic Santa/Reindeer and stagnant bottom snow mountains!")
else:
    raise RuntimeError("Could not locate EDITORIAL FROSTED CHRISTMAS TREE BACKGROUND LAYER block in frontend/app/page.tsx")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Realistic Santa & Reindeer sleigh and stagnant bottom snow mountains installed!")
