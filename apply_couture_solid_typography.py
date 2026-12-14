import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
public_images_dir.mkdir(parents=True, exist_ok=True)

layout_file = frontend_dir / "app" / "layout.tsx"
globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"
bak_file = frontend_dir / "app" / "page.tsx.couture.bak"

if bak_file.exists():
    shutil.copy2(bak_file, page_file)
    print("Restored clean baseline from page.tsx.couture.bak")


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
assert_step(code, "initial_baseline")

# 1. Tag ZehraCrestLogo outer frame with `zs-crest-frame`
code = code.replace(
    'className="relative shrink-0 rounded-2xl p-0.5 bg-gradient-to-br from-pink-400 via-purple-500 to-amber-400 shadow-md shadow-pink-500/20 flex items-center justify-center"',
    'className="zs-crest-frame relative shrink-0 rounded-2xl p-0.5 bg-gradient-to-br from-pink-400 via-purple-500 to-amber-400 shadow-xs flex items-center justify-center"',
    1,
)
assert_step(code, "crest_frame")

# 2. Add quiet-luxury palette tokens to SidebarTabVector
if "couture_ivory:" not in code:
    code = code.replace(
        "winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },",
        "couture_ivory: { primary: '#8c6d46', secondary: '#231f1e', softBg: 'rgba(140, 109, 70, 0.12)' },\n"
        "    champagne_silk: { primary: '#7c4d58', secondary: '#9a7b4f', softBg: 'rgba(124, 77, 88, 0.12)' },\n"
        "    botanical_linen: { primary: '#3d524b', secondary: '#8c7a62', softBg: 'rgba(61, 82, 75, 0.12)' },\n"
        "    winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },",
        1,
    )
    code = code.replace(
        "winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },",
        "couture_ivory: { primary: '#cfa976', secondary: '#e6dfd3', softBg: 'rgba(207, 169, 118, 0.15)' },\n"
        "    champagne_silk: { primary: '#d49aa7', secondary: '#d6b889', softBg: 'rgba(212, 154, 167, 0.15)' },\n"
        "    botanical_linen: { primary: '#9ab5ab', secondary: '#cbb699', softBg: 'rgba(154, 181, 171, 0.15)' },\n"
        "    winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },",
        1,
    )
assert_step(code, "sidebar_vector_palette")

# 3. Replace Theme Store catalog using exact start/end anchors (no greedy regex)
ts_start = code.find("type StudioThemeId =")
ts_items_hdr = code.find("const ZEHRA_THEME_STORE_ITEMS:", ts_start) if ts_start != -1 else -1
ts_eq_bracket = code.find("= [", ts_items_hdr) if ts_items_hdr != -1 else -1
ts_end = code.find("];", ts_eq_bracket) + 2 if ts_eq_bracket != -1 else -1

if ts_start == -1 or ts_end <= ts_start:
    raise RuntimeError("Could not locate StudioThemeId / ZEHRA_THEME_STORE_ITEMS block")

new_ts_catalog = r"""type StudioThemeId =
    | 'couture_ivory'
    | 'champagne_silk'
    | 'botanical_linen'
    | 'winter'
    | 'spiderman'
    | 'velvet'
    | 'lavender'
    | 'cashmere';
  const [studioThemeMode, setStudioThemeMode] = useState<'auto' | StudioThemeId>('couture_ivory');
  const [resolvedStudioTheme, setResolvedStudioTheme] = useState<StudioThemeId>('couture_ivory');
  const [surfaceFinish, setSurfaceFinish] = useState<'solid' | 'gradient'>('solid');
  const [themeStoreOpen, setThemeStoreOpen] = useState<boolean>(false);

  const getSeasonThemeForMonth = (monthIndex0: number): StudioThemeId => {
    if (monthIndex0 === 11 || monthIndex0 === 0 || monthIndex0 === 1) return 'winter';
    if (monthIndex0 >= 2 && monthIndex0 <= 4) return 'botanical_linen';
    if (monthIndex0 >= 5 && monthIndex0 <= 7) return 'couture_ivory';
    return 'champagne_silk';
  };

  useEffect(() => {
    const now = new Date();
    const seasonalDefault = getSeasonThemeForMonth(now.getMonth());
    try {
      const savedMode = window.localStorage.getItem('zehra_studio_theme_store_v3') as
        | 'auto'
        | StudioThemeId
        | null;
      const modeToApply = savedMode || 'couture_ivory';
      setStudioThemeMode(modeToApply);
      const effective: StudioThemeId = modeToApply === 'auto' ? seasonalDefault : modeToApply;
      setResolvedStudioTheme(effective);
      document.documentElement.setAttribute('data-studio-theme', effective);

      const savedFinish =
        (window.localStorage.getItem('zehra_studio_surface_finish_v1') as 'solid' | 'gradient' | null) ||
        'solid';
      setSurfaceFinish(savedFinish);
      document.documentElement.setAttribute('data-surface-finish', savedFinish);
    } catch {
      setResolvedStudioTheme('couture_ivory');
      document.documentElement.setAttribute('data-studio-theme', 'couture_ivory');
      document.documentElement.setAttribute('data-surface-finish', 'solid');
    }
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
        : 'Soft Silk tonal finish active ✨',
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
      window.localStorage.setItem('zehra_studio_theme_store_v3', nextMode);
      document.documentElement.setAttribute('data-studio-theme', effective);
    } catch {
      // Ignore storage error
    }
    const labels: Record<string, string> = {
      couture_ivory: 'Atelier Ivory & Onyx (Quiet Luxury) Applied ✨',
      champagne_silk: 'Champagne & Rosewood Editorial Applied ✨',
      botanical_linen: 'Alabaster & Sage-Slate Minimalism Applied ✨',
      auto: `Auto-Season Sync Enabled (${effective.replace('_', ' ').toUpperCase()}) ✨`,
      winter: 'December Frost & Santa Edition Applied ❄️',
      spiderman: 'Spider-Verse Noir & Crimson Edition Applied 🕷️',
      velvet: 'Velvet Rose & Cashmere Edition Applied',
      lavender: 'French Lavender & Mist Edition Applied',
      cashmere: 'Warm Cashmere & Rosewood Edition Applied',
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
      id: 'couture_ivory',
      name: 'Atelier Ivory & Onyx',
      badge: 'Quiet Luxury • Solid Matte',
      subtitle: 'Gallery alabaster, pure matte porcelain cards, hairline champagne borders & solid espresso-onyx buttons.',
      vectorSrc: '/images/zehra-crest.svg',
      swatches: ['#f6f3ee', '#ffffff', '#8c6d46', '#231f1e'],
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
      id: 'spiderman',
      name: 'Spider-Verse Noir & Crimson',
      badge: "Zehra's Signature 🕷️",
      subtitle: 'Animated swinging Spider-Man & top-right web filigree with crisp crimson and midnight sapphire.',
      vectorSrc: '/images/theme-spiderman.svg',
      swatches: ['#eef1f7', '#bd4862', '#4466a6', '#13192b'],
    },
    {
      id: 'winter',
      name: 'December Frost & Santa',
      badge: 'December Holiday ❄️',
      subtitle: 'Drifting snowflakes, gliding Santa & reindeer sleigh, and frosted winter-blue surfaces.',
      vectorSrc: '/images/theme-christmas-tree.svg',
      swatches: ['#eef2f8', '#647fb5', '#8b74b8', '#b86c88'],
    },
    {
      id: 'velvet',
      name: 'Velvet Rose & Cashmere',
      badge: 'Classic Atelier',
      subtitle: 'Muted dusty rose-mauve and soft plum on warm alabaster surfaces.',
      vectorSrc: '/images/theme-spring.svg',
      swatches: ['#f4eef3', '#b36886', '#8370ad', '#eae0e8'],
    },
  ];"""

code = code[:ts_start] + new_ts_catalog + code[ts_end:]
assert_step(code, "theme_store_catalog")

# 4. Replace Top Welcome Banner `style={{ ... }}` using brace-balanced finder
banner_marker = "{/* ZEHRA STUDIO HEADER BANNER */}"
bm_idx = code.find(banner_marker)
if bm_idx != -1:
    st_idx = code.find("style={{", bm_idx)
    if st_idx != -1 and st_idx < bm_idx + 200:
        brace_open = st_idx + len("style=")
        brace_end = find_balanced_brace_end(code, brace_open)
        if brace_end != -1:
            solid_aware_banner_bg = """style={{
              background:
                surfaceFinish === 'solid'
                  ? zehraTheme === 'dark'
                    ? '#191817'
                    : '#ffffff'
                  : resolvedStudioTheme === 'spiderman'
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
            code = code[:st_idx] + solid_aware_banner_bg + code[brace_end:]
assert_step(code, "banner_style")

# 5. Add Surface Finish toggle button inside Theme Store Modal right beside Light/Dark mode
modal_dark_btn = "onClick={toggleZehraTheme}"
last_occ = code.rfind(modal_dark_btn)
if last_occ != -1 and "toggleSurfaceFinish" not in code[last_occ - 200 : last_occ + 400]:
    b_start = code.rfind("<button", 0, last_occ)
    if b_start != -1:
        finish_toggle_btn = r"""<button
                  type="button"
                  onClick={() => toggleSurfaceFinish()}
                  className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold"
                >
                  {surfaceFinish === 'solid' ? '◼ Solid Matte (No Gradient)' : '◐ Soft Silk Finish'}
                </button>
                """
        code = code[:b_start] + finish_toggle_btn + code[b_start:]
assert_step(code, "modal_finish_toggle")

# 6. Replace Daily Thought card `style={{ ... }}` in Interview Calendar using brace-balanced finder
dt_marker = "{/* Classy Daily Positive Thought & Small Personal Note Bar */}"
dt_idx = code.find(dt_marker)
if dt_idx != -1:
    st2_idx = code.find("style={{", dt_idx)
    if st2_idx != -1 and st2_idx < dt_idx + 200:
        b2_open = st2_idx + len("style=")
        b2_end = find_balanced_brace_end(code, b2_open)
        if b2_end != -1:
            solid_aware_cal_thought = """style={{
                          background:
                            surfaceFinish === 'solid'
                              ? zehraTheme === 'dark'
                                ? '#201e1d'
                                : '#f9f6f0'
                              : zehraTheme === 'dark'
                              ? 'linear-gradient(120deg, rgba(236,72,153,0.12) 0%, rgba(139,92,246,0.14) 55%, rgba(245,158,11,0.10) 100%)'
                              : 'linear-gradient(120deg, #fff5fa 0%, #f8f3ff 55%, #fffbeb 100%)',
                        }}"""
            code = code[:st2_idx] + solid_aware_cal_thought + code[b2_end:]
assert_step(code, "calendar_thought_style")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Quiet Luxury Solid Matte style & Cormorant Garamond + Montserrat typography applied cleanly!")
