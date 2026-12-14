import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.second_xmas.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.second_xmas.bak"))

# ==============================================================================
# 1. ADD `christmas_classic` PALETTE & VISIBILITY TOKENS TO FRONTEND/APP/GLOBALS.CSS
# ==============================================================================
css_code = globals_file.read_text(encoding="utf-8")
sec_xmas_marker = "/* === ZEHRA STUDIO 2ND CHRISTMAS THEME: CLASSIC PINE & GOLD GARLAND === */"
if sec_xmas_marker in css_code:
    css_code = css_code.split(sec_xmas_marker)[0].rstrip()

second_christmas_css = r"""

/* === ZEHRA STUDIO 2ND CHRISTMAS THEME: CLASSIC PINE & GOLD GARLAND === */
[data-studio-theme='christmas_classic'][data-theme='light'] {
  --zs-bg: #f3f1ec !important;
  --zs-surface: rgba(255, 254, 251, 0.94) !important;
  --zs-surface-soft: #eae5da !important;
  --zs-sidebar: rgba(242, 239, 231, 0.96) !important;
  --zs-border: #cfc7b6 !important;
  --zs-text-primary: #1a211d !important;
  --zs-text-secondary: #3b4740 !important;
  --zs-text-muted: #5d6b63 !important;
  --zs-input-bg: #ffffff !important;
  --zs-accent: #2c5243 !important;
  --zs-accent-2: #9e7338 !important;
  --zs-accent-soft: #e6ede9 !important;
  --zs-accent-border: #b8c9c0 !important;
  --zs-solid-btn: #2c5243 !important;
  --zs-solid-btn-hover: #214034 !important;
  --zs-solid-btn-text: #ffffff !important;
  --zs-btn-grad: linear-gradient(125deg, #2c5243 0%, #8f6832 100%) !important;
}

[data-studio-theme='christmas_classic'][data-theme='dark'] {
  --zs-bg: #0c1210 !important;
  --zs-surface: rgba(20, 28, 25, 0.90) !important;
  --zs-surface-soft: #1d2924 !important;
  --zs-sidebar: rgba(15, 22, 19, 0.94) !important;
  --zs-border: #31423b !important;
  --zs-text-primary: #f4f6f2 !important;
  --zs-text-secondary: #cad4ce !important;
  --zs-text-muted: #95a39b !important;
  --zs-input-bg: #18211e !important;
  --zs-accent: #e0b979 !important;
  --zs-accent-2: #98c2b0 !important;
  --zs-accent-soft: #1f2e28 !important;
  --zs-accent-border: #3c5249 !important;
  --zs-solid-btn: #c99e57 !important;
  --zs-solid-btn-hover: #d9ae66 !important;
  --zs-solid-btn-text: #121715 !important;
  --zs-btn-grad: linear-gradient(125deg, #346350 0%, #b08543 100%) !important;
}

[data-studio-theme='christmas_classic'] .zs-main-workspace .bg-white,
[data-studio-theme='christmas_classic'] .zs-main-workspace .bg-white\/95,
[data-studio-theme='christmas_classic'] .zs-main-workspace .bg-white\/90 {
  background-color: var(--zs-surface) !important;
  backdrop-filter: blur(8px) !important;
  -webkit-backdrop-filter: blur(8px) !important;
}
"""
globals_file.write_text(css_code + second_christmas_css, encoding="utf-8")

# ==============================================================================
# 2. UPDATE FRONTEND/APP/PAGE.TSX — SEPARATE CHRISTMAS THEME 1 & CHRISTMAS THEME 2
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


def assert_step(src: str, name: str):
    ok, d_eof, d_ret = check_ts_structure(src)
    if not ok:
        raise RuntimeError(f"Step '{name}' failed brace check (eof={d_eof}, return={d_ret})")


code = page_file.read_text(encoding="utf-8")
assert_step(code, "initial")

# 2a. Add `christmas_classic` to SidebarTabVector palettes
if "christmas_classic:" not in code:
    code = code.replace(
        "winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },",
        "christmas_classic: { primary: '#2c5243', secondary: '#9e7338', softBg: 'rgba(44, 82, 67, 0.14)' },\n"
        "    winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },",
        1,
    )
    code = code.replace(
        "winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },",
        "christmas_classic: { primary: '#e0b979', secondary: '#98c2b0', softBg: 'rgba(224, 185, 121, 0.16)' },\n"
        "    winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },",
        1,
    )
assert_step(code, "sidebar_vector_palette")

# 2b. Add `christmas_classic` to StudioThemeId union & toast labels
if "'christmas_classic'" not in code:
    code = code.replace(
        "| 'winter'",
        "| 'winter'\n    | 'christmas_classic'",
        1,
    )
    code = code.replace(
        "winter: 'December Frost & Santa Edition Applied ❄️',",
        "winter: 'Christmas Theme 1: December Frost & Silver Applied ❄️',\n"
        "      christmas_classic: 'Christmas Theme 2: Classic Pine & Gold Garland Applied 🎄',",
        1,
    )
assert_step(code, "theme_id_and_label")

# 2c. Add `Classic Pine & Gold Garland` card right after `December Frost & Santa` in ZEHRA_THEME_STORE_ITEMS
if "id: 'christmas_classic'" not in code:
    winter_item_re = re.compile(
        r"\{\s*id:\s*'winter',.*?\},",
        re.DOTALL,
    )
    m_w = winter_item_re.search(code)
    if m_w:
        updated_winter_and_classic = r"""{
      id: 'winter',
      name: 'December Frost & Silver',
      badge: 'Christmas Theme 1 ❄️',
      subtitle: 'Glacial pearl surfaces, periwinkle-slate accents, multi-depth falling snow & gliding Santa sleigh.',
      vectorSrc: '/images/theme-christmas-tree.svg',
      swatches: ['#eef2f8', '#647fb5', '#8b74b8', '#b86c88'],
    },
    {
      id: 'christmas_classic',
      name: 'Classic Pine & Gold Garland',
      badge: 'Christmas Theme 2 🎄',
      subtitle: 'Realistic evergreen & gold-bauble top garland, realistic Christmas tree, falling snow & Santa sleigh.',
      vectorSrc: '/images/realistic-christmas-tree.png',
      swatches: ['#f3f1ec', '#2c5243', '#c99e57', '#8b1e24'],
    },"""
        code = code[: m_w.start()] + updated_winter_and_classic + code[m_w.end() :]
assert_step(code, "theme_store_items")

# 2d. Activate `christmas_classic` by default right now so Zehra sees her 2nd Christmas theme on refresh,
#     while keeping `christmas_classic` selectable anytime in Theme Store
code = code.replace(
    "const [studioThemeMode, setStudioThemeMode] = useState<'auto' | StudioThemeId>('couture_ivory');",
    "const [studioThemeMode, setStudioThemeMode] = useState<'auto' | StudioThemeId>('christmas_classic');",
    1,
)
code = code.replace(
    "const [resolvedStudioTheme, setResolvedStudioTheme] = useState<StudioThemeId>('couture_ivory');",
    "const [resolvedStudioTheme, setResolvedStudioTheme] = useState<StudioThemeId>('christmas_classic');",
    1,
)
code = code.replace(
    "const modeToApply = !savedMode || (savedMode as string) === 'moonlit_christmas' ? 'couture_ivory' : savedMode;",
    "const modeToApply = !savedMode || (savedMode as string) === 'moonlit_christmas' ? 'christmas_classic' : savedMode;",
    1,
)
assert_step(code, "default_active_theme")

# 2e. Scope the realistic top garland + realistic Christmas tree strictly to `christmas_classic` (2nd Christmas theme),
#     and scope the realistic falling snow + bottom snowbank + gliding Santa to BOTH `winter` and `christmas_classic`
old_holiday_wrapper = "{(christmasBgEnabled || resolvedStudioTheme === 'winter') && ("
new_holiday_wrapper = "{(resolvedStudioTheme === 'winter' || resolvedStudioTheme === 'christmas_classic') && ("
if old_holiday_wrapper in code:
    code = code.replace(old_holiday_wrapper, new_holiday_wrapper, 1)

garland_marker = "{/* Realistic Evergreen & Gold-Bauble Garland Along Top Edge (Non-Blocking) */}"
tree_marker = "{/* Realistic Christmas Tree Resting on the Right Snowbank */}"
g_pos = code.find(garland_marker)
if g_pos != -1:
    # Find closing </div> of the realistic Christmas tree block
    t_pos = code.find(tree_marker, g_pos)
    if t_pos != -1:
        first_close = code.find("</div>", t_pos)
        if first_close != -1:
            end_of_tree_div = first_close + len("</div>")
            inner_realistic_jsx = code[g_pos:end_of_tree_div]
            scoped_realistic_jsx = (
                "{resolvedStudioTheme === 'christmas_classic' && (\n"
                "            <>\n"
                "              " + inner_realistic_jsx + "\n"
                "            </>\n"
                "          )}"
            )
            code = code[:g_pos] + scoped_realistic_jsx + code[end_of_tree_div:]
assert_step(code, "scope_second_christmas_assets")

# 2f. Add subtle badge in Top Welcome Banner when `christmas_classic` is active
banner_winter_anchor = "{resolvedStudioTheme === 'winter' && ("
if banner_winter_anchor in code and "resolvedStudioTheme === 'christmas_classic'" not in code[code.find(banner_winter_anchor) - 400 : code.find(banner_winter_anchor) + 400]:
    classic_banner_badge = r"""{resolvedStudioTheme === 'christmas_classic' && (
                  <>
                    <img
                      src="/images/realistic-christmas-tree.png"
                      alt="Classic Christmas"
                      width={32}
                      height={38}
                      style={{ width: 32, height: 38 }}
                      className="object-contain"
                    />
                    <span className="text-xs font-extrabold">
                      Classic Pine &amp; Gold
                    </span>
                  </>
                )}
                """
    code = code.replace(banner_winter_anchor, classic_banner_badge + banner_winter_anchor, 1)
assert_step(code, "banner_badge")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Added 'Classic Pine & Gold Garland' as your 2nd Christmas Theme in Theme Store!")
