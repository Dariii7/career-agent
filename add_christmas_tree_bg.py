import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.xmas_bg.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.xmas_bg.bak"))

# ==============================================================================
# 1. CREATE EDITORIAL FROSTED CHRISTMAS TREE BACKGROUND SVG
# ==============================================================================
editorial_tree_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="420" height="500" viewBox="0 0 420 500" fill="none">
  <defs>
    <radialGradient id="xmasAmbientHalo" cx="50%" cy="48%" r="48%">
      <stop offset="0%" stop-color="#fde68a" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#cbd5e1" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#cbd5e1" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="pineLayerDeep" x1="110" y1="80" x2="310" y2="430" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#4b6b62"/>
      <stop offset="55%" stop-color="#35524a"/>
      <stop offset="100%" stop-color="#243b35"/>
    </linearGradient>
    <linearGradient id="pineLayerMid" x1="120" y1="70" x2="300" y2="350" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#5d8075"/>
      <stop offset="100%" stop-color="#3b5950"/>
    </linearGradient>
    <linearGradient id="pineLayerTop" x1="145" y1="55" x2="275" y2="230" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#76998e"/>
      <stop offset="100%" stop-color="#48695f"/>
    </linearGradient>
    <linearGradient id="champagneGold" x1="140" y1="30" x2="280" y2="420" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fef3c7"/>
      <stop offset="50%" stop-color="#d4af7a"/>
      <stop offset="100%" stop-color="#b08850"/>
    </linearGradient>
    <radialGradient id="fairyGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fffbeb" stop-opacity="1"/>
      <stop offset="45%" stop-color="#fcd34d" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Soft Warm Champagne Halo -->
  <circle cx="210" cy="245" r="200" fill="url(#xmasAmbientHalo)"/>

  <!-- Snowdrift Base -->
  <ellipse cx="210" cy="462" rx="145" ry="20" fill="#e2e8f0" opacity="0.55"/>
  <ellipse cx="210" cy="460" rx="102" ry="12" fill="#f8fafc" opacity="0.75"/>

  <!-- Tree Trunk -->
  <rect x="192" y="408" width="36" height="50" rx="8" fill="#5c4033"/>
  <rect x="198" y="408" width="10" height="50" rx="4" fill="#755343" opacity="0.5"/>

  <!-- Tier 4 (Bottom Wide Evergreen Boughs) -->
  <path d="M210 232C168 296 112 356 64 414C112 404 162 418 210 416C258 418 308 404 356 414C308 356 252 296 210 232Z" fill="url(#pineLayerDeep)"/>

  <!-- Tier 3 -->
  <path d="M210 174C174 228 128 282 88 334C130 325 170 336 210 335C250 336 290 325 332 334C292 282 246 228 210 174Z" fill="url(#pineLayerMid)"/>

  <!-- Tier 2 -->
  <path d="M210 118C180 164 144 210 114 254C146 246 178 255 210 254C242 255 274 246 306 254C276 210 240 164 210 118Z" fill="url(#pineLayerTop)"/>

  <!-- Tier 1 (Crown Boughs) -->
  <path d="M210 66C188 102 164 138 142 174C166 168 188 175 210 174C232 175 254 168 278 174C256 138 232 102 210 66Z" fill="#84a89d"/>

  <!-- Delicate Champagne-Gold Ribbon Garlands -->
  <path d="M162 152C192 168 228 168 258 152" stroke="url(#champagneGold)" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="5 5"/>
  <path d="M134 226C182 248 238 248 286 226" stroke="url(#champagneGold)" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="6 6"/>
  <path d="M108 304C172 332 248 332 312 304" stroke="url(#champagneGold)" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="6 6"/>
  <path d="M84 384C164 416 256 416 336 384" stroke="url(#champagneGold)" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="7 7"/>

  <!-- Warm Fairy Light Bokeh & Champagne/Rose Ornaments -->
  <circle cx="186" cy="134" r="10" fill="url(#fairyGlow)"/>
  <circle cx="186" cy="134" r="3.5" fill="#fef3c7"/>
  <circle cx="234" cy="144" r="9" fill="url(#fairyGlow)"/>
  <circle cx="234" cy="144" r="3.2" fill="#fde68a"/>

  <circle cx="164" cy="204" r="11" fill="url(#fairyGlow)"/>
  <circle cx="164" cy="204" r="4" fill="#fef3c7"/>
  <circle cx="212" cy="196" r="5" fill="#d4a373"/>
  <circle cx="254" cy="210" r="11" fill="url(#fairyGlow)"/>
  <circle cx="254" cy="210" r="4" fill="#fde68a"/>

  <circle cx="138" cy="282" r="12" fill="url(#fairyGlow)"/>
  <circle cx="138" cy="282" r="4.2" fill="#fef3c7"/>
  <circle cx="192" cy="274" r="5.5" fill="#c98a98"/>
  <circle cx="236" cy="286" r="5" fill="#d4af7a"/>
  <circle cx="282" cy="278" r="12" fill="url(#fairyGlow)"/>
  <circle cx="282" cy="278" r="4.2" fill="#fde68a"/>

  <circle cx="114" cy="364" r="13" fill="url(#fairyGlow)"/>
  <circle cx="114" cy="364" r="4.5" fill="#fef3c7"/>
  <circle cx="168" cy="356" r="6" fill="#d4af7a"/>
  <circle cx="214" cy="370" r="5.5" fill="#c98a98"/>
  <circle cx="262" cy="354" r="6" fill="#d4af7a"/>
  <circle cx="308" cy="368" r="13" fill="url(#fairyGlow)"/>
  <circle cx="308" cy="368" r="4.5" fill="#fde68a"/>

  <!-- Editorial Four-Point Star Topper -->
  <circle cx="210" cy="44" r="24" fill="url(#fairyGlow)"/>
  <path d="M210 20L215.5 37.5L233 43L215.5 48.5L210 66L204.5 48.5L187 43L204.5 37.5L210 20Z" fill="url(#champagneGold)"/>
  <circle cx="210" cy="43" r="4" fill="#ffffff"/>
</svg>
"""
(public_images_dir / "editorial-christmas-tree-bg.svg").write_text(editorial_tree_svg, encoding="utf-8")

# ==============================================================================
# 2. ADD BACKGROUND TREE LAYER & FROSTED CARD DEPTH TO FRONTEND/APP/GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
xmas_bg_marker = "/* === ZEHRA STUDIO EDITORIAL CHRISTMAS TREE BACKGROUND === */"
if xmas_bg_marker in css_code:
    css_code = css_code.split(xmas_bg_marker)[0].rstrip()

xmas_bg_css = r"""

/* === ZEHRA STUDIO EDITORIAL CHRISTMAS TREE BACKGROUND === */
.zs-main-workspace {
  position: relative;
}

.zs-main-workspace aside,
.zs-main-workspace main,
.zs-main-workspace header,
.zs-main-workspace section {
  position: relative;
  z-index: 2;
}

.zs-xmas-tree-backdrop {
  position: fixed;
  right: 1.5rem;
  bottom: 0.25rem;
  width: min(390px, 34vw);
  height: auto;
  pointer-events: none;
  user-select: none;
  z-index: 1;
  transition: opacity 0.35s ease;
}

[data-theme='light'] .zs-xmas-tree-backdrop {
  opacity: 0.48;
}

[data-theme='dark'] .zs-xmas-tree-backdrop {
  opacity: 0.36;
}

/* Subtle frosted-glass translucency on cards so the background tree peeks through without hurting text contrast */
[data-christmas-bg='on'][data-theme='light'] .zs-main-workspace .bg-white,
[data-christmas-bg='on'][data-theme='light'] .zs-main-workspace .bg-white\/95,
[data-christmas-bg='on'][data-theme='light'] .zs-main-workspace .bg-white\/90 {
  background-color: rgba(255, 255, 255, 0.90) !important;
  backdrop-filter: blur(6px);
}

[data-christmas-bg='on'][data-theme='dark'] .zs-main-workspace .bg-white,
[data-christmas-bg='on'][data-theme='dark'] .zs-main-workspace .bg-white\/95,
[data-christmas-bg='on'][data-theme='dark'] .zs-main-workspace .bg-white\/90 {
  background-color: rgba(24, 23, 22, 0.88) !important;
  backdrop-filter: blur(6px);
}
"""
globals_file.write_text(css_code + xmas_bg_css, encoding="utf-8")

# ==============================================================================
# 3. WIRE CHRISTMAS TREE BACKGROUND & TOGGLE IN FRONTEND/APP/PAGE.TSX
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

# 3a. Add `christmasBgEnabled` state & localStorage persistence
if "christmasBgEnabled" not in code:
    anchor_state = "const [themeStoreOpen, setThemeStoreOpen] = useState<boolean>(false);"
    if anchor_state not in code:
        anchor_m = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
        if not anchor_m:
            raise RuntimeError("Could not locate state anchor in frontend/app/page.tsx")
        ins_pos = anchor_m.end()
    else:
        ins_pos = code.find(anchor_state) + len(anchor_state)

    xmas_state_code = r"""
  const [christmasBgEnabled, setChristmasBgEnabled] = useState<boolean>(true);

  useEffect(() => {
    try {
      const savedTreeBg = window.localStorage.getItem('zehra_christmas_bg_v1');
      const enabled = savedTreeBg !== 'false';
      setChristmasBgEnabled(enabled);
      document.documentElement.setAttribute('data-christmas-bg', enabled ? 'on' : 'off');
    } catch {
      document.documentElement.setAttribute('data-christmas-bg', 'on');
    }
  }, []);

  const toggleChristmasBg = () => {
    setChristmasBgEnabled((prev) => {
      const next = !prev;
      try {
        window.localStorage.setItem('zehra_christmas_bg_v1', String(next));
        document.documentElement.setAttribute('data-christmas-bg', next ? 'on' : 'off');
      } catch {
        // Ignore storage error
      }
      showPopup(
        'info',
        next ? 'Christmas tree background enabled 🎄' : 'Christmas tree background hidden',
        'Zehra Studio Backdrop'
      );
      return next;
    });
  };
"""
    code = code[:ins_pos] + xmas_state_code + code[ins_pos:]

# 3b. Render the non-blocking background Christmas tree image in the workspace
if "editorial-christmas-tree-bg.svg" not in code:
    modal_marker = "{/* ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL */}"
    m_pos = code.find(modal_marker)
    if m_pos == -1:
        m_pos = code.rfind("    </div>\n  );\n}")
    if m_pos == -1:
        raise RuntimeError("Could not locate JSX insertion point for Christmas tree background")

    xmas_backdrop_jsx = r"""
      {/* EDITORIAL FROSTED CHRISTMAS TREE BACKGROUND LAYER (NON-BLOCKING) */}
      {christmasBgEnabled && (
        <div aria-hidden="true" className="zs-xmas-tree-backdrop">
          <img
            src="/images/editorial-christmas-tree-bg.svg"
            alt=""
            width={420}
            height={500}
            style={{ width: '100%', height: 'auto', display: 'block' }}
          />
        </div>
      )}

      """
    code = code[:m_pos] + xmas_backdrop_jsx + code[m_pos:]

# 3c. Add quick `🎄 Tree Bg` toggle inside Theme Store Modal right beside `toggleSurfaceFinish`
finish_anchor = "onClick={() => toggleSurfaceFinish()}"
f_idx = code.find(finish_anchor)
if f_idx != -1 and "toggleChristmasBg" not in code[f_idx - 150 : f_idx + 400]:
    b_open = code.rfind("<button", 0, f_idx)
    if b_open != -1:
        tree_toggle_btn = r"""<button
                  type="button"
                  onClick={toggleChristmasBg}
                  className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold"
                >
                  {christmasBgEnabled ? '🎄 Tree Bg: On' : '🎄 Tree Bg: Off'}
                </button>
                """
        code = code[:b_open] + tree_toggle_btn + code[b_open:]

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Editorial Christmas tree background image added across Zehra Studio!")
