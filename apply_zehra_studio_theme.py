import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_main = root / "backend" / "main.py"
frontend_dir = root / "frontend" / "app"
layout_file = frontend_dir / "layout.tsx"
globals_file = frontend_dir / "globals.css"
page_file = frontend_dir / "page.tsx"

# Back up existing frontend files
shutil.copy2(layout_file, layout_file.with_suffix(".tsx.zehra.bak"))
shutil.copy2(globals_file, globals_file.with_suffix(".css.zehra.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.zehra.bak"))

# Detect exact discovery endpoint in backend/main.py
b_code = backend_main.read_text(encoding="utf-8")
discover_routes = re.findall(r'@app\.post\(\s*["\']([^"\']*(?:discover|scan)[^"\']*)["\']', b_code)
discover_endpoint = discover_routes[0] if discover_routes else "/api/discover"

# ==============================================================================
# 1. UPDATE FRONTEND/APP/LAYOUT.TSX (GOOGLE FONTS + ZEHRA STUDIO METADATA)
# ==============================================================================
new_layout_tsx = """import type { Metadata } from 'next';
import { Plus_Jakarta_Sans, Playfair_Display, JetBrains_Mono } from 'next/font/google';
import './globals.css';

const jakarta = Plus_Jakarta_Sans({
  subsets: ['latin'],
  variable: '--font-sans',
  weight: ['400', '500', '600', '700', '800'],
});

const playfair = Playfair_Display({
  subsets: ['latin'],
  variable: '--font-display',
  weight: ['600', '700', '800'],
});

const jetbrains = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-mono',
  weight: ['500', '600', '700'],
});

export const metadata: Metadata = {
  title: 'Zehra Studio • Clinical SAS & Biometrics Career Hub',
  description: 'Autonomous Clinical SAS, CDISC SDTM/ADaM & Global Biometrics Career Studio for Zehra',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${jakarta.variable} ${playfair.variable} ${jetbrains.variable}`}>
      <body className="antialiased selection:bg-pink-200 selection:text-pink-950">
        {children}
      </body>
    </html>
  );
}
"""
layout_file.write_text(new_layout_tsx, encoding="utf-8")

# ==============================================================================
# 2. UPDATE FRONTEND/APP/GLOBALS.CSS (LIGHT & DARK THEME + AESTHETIC STYLING)
# ==============================================================================
existing_css = globals_file.read_text(encoding="utf-8")
marker = "/* === ZEHRA STUDIO THEME SYSTEM === */"
if marker in existing_css:
    existing_css = existing_css.split(marker)[0].rstrip()

zehra_theme_css = r"""

/* === ZEHRA STUDIO THEME SYSTEM === */
:root,
[data-theme='light'] {
  --zs-bg: #fdf7fb;
  --zs-bg-accent: radial-gradient(circle at 12% 8%, rgba(244, 114, 182, 0.14), transparent 36%),
                  radial-gradient(circle at 88% 12%, rgba(167, 139, 250, 0.16), transparent 38%),
                  radial-gradient(circle at 50% 95%, rgba(251, 191, 36, 0.10), transparent 40%);
  --zs-surface: rgba(255, 255, 255, 0.92);
  --zs-surface-soft: #faf2f7;
  --zs-sidebar: rgba(255, 255, 255, 0.88);
  --zs-border: rgba(236, 72, 153, 0.16);
  --zs-text-primary: #1f1633;
  --zs-text-secondary: #5c4d73;
  --zs-text-muted: #8b7ba3;
  --zs-input-bg: #ffffff;
  --zs-shadow: 0 10px 30px -12px rgba(131, 24, 67, 0.12);
}

[data-theme='dark'] {
  --zs-bg: #0e0b16;
  --zs-bg-accent: radial-gradient(circle at 15% 10%, rgba(236, 72, 153, 0.18), transparent 38%),
                  radial-gradient(circle at 85% 15%, rgba(124, 58, 237, 0.22), transparent 40%),
                  radial-gradient(circle at 50% 92%, rgba(245, 158, 11, 0.08), transparent 42%);
  --zs-surface: #171224;
  --zs-surface-soft: #211a33;
  --zs-sidebar: #130f1f;
  --zs-border: rgba(244, 114, 182, 0.22);
  --zs-text-primary: #f8f4ff;
  --zs-text-secondary: #cbbde2;
  --zs-text-muted: #9685b3;
  --zs-input-bg: #1e182e;
  --zs-shadow: 0 14px 36px -12px rgba(0, 0, 0, 0.65);
}

body {
  font-family: var(--font-sans), ui-sans-serif, system-ui, -apple-system, sans-serif;
  background-color: var(--zs-bg);
  background-image: var(--zs-bg-accent);
  background-attachment: fixed;
  color: var(--zs-text-primary);
  transition: background-color 0.28s ease, color 0.28s ease;
}

.font-zehra-display {
  font-family: var(--font-display), Georgia, serif;
  letter-spacing: -0.02em;
}

.font-zehra-mono {
  font-family: var(--font-mono), ui-monospace, monospace;
}

/* Smooth aesthetic elevation on cards & buttons */
.rounded-2xl {
  box-shadow: var(--zs-shadow);
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease, background-color 0.25s ease;
}

/* Light Mode Surface Polish */
[data-theme='light'] .bg-slate-50 {
  background-color: #fdf7fb !important;
}
[data-theme='light'] aside,
[data-theme='light'] .bg-white {
  background-color: var(--zs-surface) !important;
  backdrop-filter: blur(12px);
}
[data-theme='light'] .border-slate-200,
[data-theme='light'] .border-slate-200\/90 {
  border-color: var(--zs-border) !important;
}

/* Complete Dark Mode Theme Mapping across all screens & dropdowns */
[data-theme='dark'] .bg-slate-50,
[data-theme='dark'] .bg-slate-50\/70,
[data-theme='dark'] .bg-slate-50\/90,
[data-theme='dark'] .bg-slate-100 {
  background-color: var(--zs-surface-soft) !important;
}
[data-theme='dark'] aside {
  background-color: var(--zs-sidebar) !important;
  border-color: var(--zs-border) !important;
}
[data-theme='dark'] .bg-white,
[data-theme='dark'] .bg-white\/95 {
  background-color: var(--zs-surface) !important;
}
[data-theme='dark'] .border-slate-100,
[data-theme='dark'] .border-slate-200,
[data-theme='dark'] .border-slate-200\/90,
[data-theme='dark'] .border-slate-300,
[data-theme='dark'] .divide-slate-100 > :not([hidden]) ~ :not([hidden]) {
  border-color: var(--zs-border) !important;
}
[data-theme='dark'] .text-slate-900,
[data-theme='dark'] .text-slate-800 {
  color: var(--zs-text-primary) !important;
}
[data-theme='dark'] .text-slate-700,
[data-theme='dark'] .text-slate-600 {
  color: var(--zs-text-secondary) !important;
}
[data-theme='dark'] .text-slate-500,
[data-theme='dark'] .text-slate-400 {
  color: var(--zs-text-muted) !important;
}
[data-theme='dark'] input,
[data-theme='dark'] textarea,
[data-theme='dark'] select {
  background-color: var(--zs-input-bg) !important;
  color: var(--zs-text-primary) !important;
  border-color: var(--zs-border) !important;
}
[data-theme='dark'] input::placeholder,
[data-theme='dark'] textarea::placeholder {
  color: var(--zs-text-muted) !important;
}
[data-theme='dark'] .hover\:bg-slate-100:hover,
[data-theme='dark'] .hover\:bg-slate-50:hover {
  background-color: #292040 !important;
}
[data-theme='dark'] .hover\:bg-indigo-50:hover,
[data-theme='dark'] .hover\:bg-indigo-50\/70:hover {
  background-color: rgba(236, 72, 153, 0.16) !important;
}
[data-theme='dark'] .bg-indigo-50,
[data-theme='dark'] .bg-indigo-50\/50,
[data-theme='dark'] .bg-indigo-50\/70,
[data-theme='dark'] .bg-indigo-50\/80 {
  background-color: rgba(139, 92, 246, 0.18) !important;
}
[data-theme='dark'] .text-indigo-700,
[data-theme='dark'] .text-indigo-800,
[data-theme='dark'] .text-indigo-900 {
  color: #f5d0fe !important;
}

/* Custom Sleek Scrollbars */
::-webkit-scrollbar {
  width: 7px;
  height: 7px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: rgba(219, 39, 119, 0.32);
  border-radius: 9999px;
}
::-webkit-scrollbar-thumb:hover {
  background: rgba(219, 39, 119, 0.58);
}
"""
globals_file.write_text(existing_css + zehra_theme_css, encoding="utf-8")

# ==============================================================================
# 3. UPDATE FRONTEND/APP/PAGE.TSX (ZEHRA BRANDING, THEME TOGGLE, STUDIO BANNER)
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

# 3a. Add Light/Dark theme state, interactive SAS inspiration tips, and declutter toggle
if "zehraTheme" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if not active_tab_line:
        raise RuntimeError("Could not find activeTab state declaration in frontend/app/page.tsx")

    zehra_studio_states = r"""  const [zehraTheme, setZehraTheme] = useState<'light' | 'dark'>('light');
  const [zehraTipIndex, setZehraTipIndex] = useState<number>(0);
  const [showRawCompanyText, setShowRawCompanyText] = useState<boolean>(false);

  const ZEHRA_CAREER_SPARKLES = [
    'CDISC SDTM & ADaM programming puts you in high demand across global CROs ✨',
    'Base SAS + PROC SQL + SAS Macros + TLF validation = complete clinical trial impact 🌸',
    'Global remote & relocation biometrics teams value clean, reproducible SAS code 💜',
    'A warm referral note to a Statistical Programming Manager boosts response rates 3x ✨',
    'Every tailored application brings your next Clinical SAS role closer 🚀',
  ];

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem('zehra_studio_theme');
      if (saved === 'dark' || saved === 'light') {
        setZehraTheme(saved);
        document.documentElement.setAttribute('data-theme', saved);
      } else {
        document.documentElement.setAttribute('data-theme', 'light');
      }
    } catch {
      document.documentElement.setAttribute('data-theme', 'light');
    }
  }, []);

  const toggleZehraTheme = () => {
    const next = zehraTheme === 'light' ? 'dark' : 'light';
    setZehraTheme(next);
    try {
      window.localStorage.setItem('zehra_studio_theme', next);
      document.documentElement.setAttribute('data-theme', next);
    } catch {
      // Ignore storage error
    }
    showPopup(
      'info',
      next === 'dark'
        ? 'Switched to Midnight Velvet Dark Mode 🌙'
        : 'Switched to Rose Quartz Light Mode ☀️',
      'Zehra Studio Theme'
    );
  };
"""
    pos = active_tab_line.end()
    code = code[:pos] + zehra_studio_states + code[pos:]

# 3b. Rebrand Sidebar Logo from "CA / Career Agent" to "Z / Zehra Studio" + Theme Toggle Pill
if "Career Agent" in code and "Zehra Studio" not in code:
    code = code.replace(">CA<", ">Z<", 1)
    code = code.replace("Career Agent", "Zehra Studio", 1)

    # Upgrade the CA badge circle to a vibrant rose-violet-amber monogram
    code = code.replace(
        "bg-indigo-600 text-white font-bold",
        "bg-gradient-to-br from-pink-500 via-purple-600 to-indigo-600 text-white font-zehra-display font-bold shadow-md shadow-pink-500/25",
        1,
    )
    code = code.replace(
        "bg-blue-600 text-white font-bold",
        "bg-gradient-to-br from-pink-500 via-purple-600 to-indigo-600 text-white font-zehra-display font-bold shadow-md shadow-pink-500/25",
        1,
    )

# Add Light/Dark Theme Switcher right above Sign Out in the sidebar
if "toggleZehraTheme" in code and "Midnight Dark" not in code:
    sign_out_btn = code.find("Sign Out")
    if sign_out_btn != -1:
        btn_open = code.rfind("<button", 0, sign_out_btn)
        if btn_open != -1:
            theme_switch_jsx = r"""<button
            type="button"
            onClick={toggleZehraTheme}
            className="w-full mb-2.5 flex items-center justify-between px-3.5 py-2.5 rounded-2xl border border-pink-200/70 bg-gradient-to-r from-pink-500/10 via-purple-500/10 to-amber-500/10 text-xs font-bold hover:scale-[1.01] transition-all"
          >
            <span className="flex items-center gap-2">
              <span>{zehraTheme === 'light' ? '🌙' : '☀️'}</span>
              <span>{zehraTheme === 'light' ? 'Midnight Dark' : 'Rose Light'}</span>
            </span>
            <span className="px-2 py-0.5 rounded-full bg-pink-500/15 text-pink-600 text-[10px] font-extrabold">
              {zehraTheme === 'light' ? 'OFF' : 'ON'}
            </span>
          </button>
          """
            code = code[:btn_open] + theme_switch_jsx + code[btn_open:]

# 3c. Add Colorful Interactive "Zehra's Career Studio" Header Banner above the active tab panel
first_tab_panel = re.search(r"\{\s*activeTab\s*===\s*['\"][a-zA-Z0-9_-]+['\"]\s*&&\s*\(", code)
if first_tab_panel and "ZEHRA STUDIO HEADER BANNER" not in code:
    zehra_banner_jsx = f"""          {{/* ZEHRA STUDIO HEADER BANNER */}}
          <div
            style={{{{
              background:
                zehraTheme === 'dark'
                  ? 'linear-gradient(120deg, #251538 0%, #3b1749 48%, #1e1b4b 100%)'
                  : 'linear-gradient(120deg, #fff1f7 0%, #f5f0ff 52%, #fffbeb 100%)',
            }}}}
            className="mb-5 rounded-3xl p-5 border border-pink-200/70 shadow-sm flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4"
          >
            <div className="space-y-1.5 min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-gradient-to-r from-pink-500 to-purple-600 text-white text-[11px] font-bold shadow-xs">
                  ✨ Zehra&apos;s Biometrics &amp; Clinical SAS Studio
                </span>
                <button
                  type="button"
                  onClick={{() => setZehraTipIndex((prev) => (prev + 1) % ZEHRA_CAREER_SPARKLES.length)}}
                  title="Click for next Clinical SAS career tip"
                  className="text-left text-xs font-medium px-3 py-1 rounded-full bg-white/80 border border-pink-200/80 text-purple-900 hover:bg-white transition-colors truncate max-w-full"
                >
                  💡 {{ZEHRA_CAREER_SPARKLES[zehraTipIndex]}}
                </button>
              </div>

              <h1 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight">
                {{(() => {{
                  const hr = new Date().getHours();
                  const greet = hr < 12 ? 'Good morning' : hr < 17 ? 'Good afternoon' : 'Good evening';
                  return `${{greet}}, Zehra ✨`;
                }})()}}
              </h1>
              <p className="text-xs md:text-sm opacity-80">
                Tracking <strong>{{(targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean).length}}</strong> target CROs across India hubs, global remote &amp; international relocation.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={{toggleZehraTheme}}
                className="px-3.5 py-2.5 rounded-2xl bg-white/85 border border-pink-200 text-xs font-bold hover:scale-[1.02] transition-all shadow-2xs"
              >
                {{zehraTheme === 'light' ? '🌙 Dark Theme' : '☀️ Light Theme'}}
              </button>

              <button
                type="button"
                onClick={{() => setActiveTab('cro_directory' as any)}}
                className="px-3.5 py-2.5 rounded-2xl bg-white/85 border border-purple-200 text-xs font-bold hover:scale-[1.02] transition-all shadow-2xs"
              >
                🌍 60 Global CROs
              </button>

              <button
                type="button"
                disabled={{quickScanning}}
                onClick={{async () => {{
                  if (quickScanning) return;
                  setQuickScanning(true);
                  showPopup('info', 'Scanning global & Indian CRO boards for Zehra...', 'Scan Started ✨');
                  try {{
                    const res = await fetch(`${{API_URL}}{discover_endpoint}`, {{
                      method: 'POST',
                      headers: {{ 'Content-Type': 'application/json' }},
                      body: JSON.stringify({{ user_id: user?.id }}),
                    }});
                    if (!res.ok) throw new Error('Scan error');
                    const data = await res.json();
                    const added = data?.new_alerts ?? data?.inserted ?? 0;
                    showPopup(
                      'success',
                      added > 0 ? `Found ${{added}} new Clinical SAS match(es) for Zehra!` : 'Feed is completely up to date ✨',
                      'Scan Complete'
                    );
                    if (typeof loadAllData === 'function' && user?.id) {{
                      await loadAllData(user.id);
                    }}
                  }} catch {{
                    showPopup('error', 'Backend scanner offline — start port 8000 to scan.');
                  }} finally {{
                    setQuickScanning(false);
                  }}
                }}}}
                className="px-4 py-2.5 rounded-2xl bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 text-white text-xs font-bold shadow-md shadow-pink-500/25 hover:opacity-95 hover:scale-[1.02] disabled:opacity-60 transition-all"
              >
                {{quickScanning ? 'Scanning...' : '✨ Scan SAS Roles'}}
              </button>
            </div>
          </div>

"""
    insert_banner_pos = first_tab_panel.start()
    code = code[:insert_banner_pos] + zehra_banner_jsx + code[insert_banner_pos:]

# 3d. Declutter Resume & Profile: tuck raw comma-separated <textarea> behind a clean toggle link
tc_ta_idx = code.find("value={targetCompaniesInput}")
if tc_ta_idx != -1 and "showRawCompanyText" not in code[max(0, tc_ta_idx - 300) : tc_ta_idx]:
    ta_open = code.rfind("<textarea", 0, tc_ta_idx)
    ta_close = code.find("/>", tc_ta_idx)
    if ta_open != -1 and ta_close != -1:
        ta_end = ta_close + 2
        orig_ta = code[ta_open:ta_end]
        clean_toggle_ta = f"""<div className="pt-1">
                    <button
                      type="button"
                      onClick={{() => setShowRawCompanyText((prev) => !prev)}}
                      className="text-[11px] font-semibold text-pink-600 hover:text-pink-800 underline underline-offset-2"
                    >
                      {{showRawCompanyText ? 'Hide raw comma-separated list' : 'Edit raw comma-separated list'}}
                    </button>
                    {{showRawCompanyText && (
                      <div className="mt-2">
                        {orig_ta}
                      </div>
                    )}}
                  </div>"""
        code = code[:ta_open] + clean_toggle_ta + code[ta_end:]

# 3e. Upgrade primary indigo/blue buttons to vibrant rose-purple-indigo aesthetic gradients
code = code.replace(
    "bg-indigo-600 text-white",
    "bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 text-white shadow-sm",
)
code = code.replace(
    "bg-blue-600 text-white",
    "bg-gradient-to-r from-pink-600 via-purple-600 to-indigo-600 text-white shadow-sm",
)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Zehra Studio aesthetic, fonts, Light/Dark theme, and interactive UI installed!")
