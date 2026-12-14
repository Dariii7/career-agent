import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
globals_file = root / "frontend" / "app" / "globals.css"
page_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(globals_file, globals_file.with_suffix(".css.exact_urls_v3.bak"))
shutil.copy2(page_file, page_file.with_suffix(".tsx.exact_urls_v3.bak"))

TREE_URL = "https://clipart-library.com/image_gallery2/Christmas-Tree-Free-PNG-Image.png"
GARLAND_URL = "https://as2.ftcdn.net/jpg/05/30/58/39/1000_F_530583941_wL35Iktnu1JhPHyVuqSIA2mejQj5eGWN.jpg"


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


# 1. Ensure globals.css has clean non-blocking styling for top garland & tree backdrop
css_code = globals_file.read_text(encoding="utf-8")
exact_marker = "/* === ZEHRA STUDIO EXACT USER URL BACKGROUND STYLING === */"
if exact_marker in css_code:
    css_code = css_code.split(exact_marker)[0].rstrip()

exact_url_css = r"""

/* === ZEHRA STUDIO EXACT USER URL BACKGROUND STYLING === */
.zs-top-garland-banner {
  position: fixed !important;
  top: 0 !important;
  left: 256px !important;
  right: 0 !important;
  height: 92px !important;
  pointer-events: none !important;
  user-select: none !important;
  z-index: 35 !important;
  overflow: hidden !important;
  display: flex !important;
  justify-content: space-between !important;
  align-items: flex-start !important;
}

@media (max-width: 1023px) {
  .zs-top-garland-banner {
    left: 0 !important;
  }
}

.zs-top-garland-banner img {
  height: 88px !important;
  width: 50% !important;
  max-width: 720px !important;
  object-fit: cover !important;
  object-position: top center !important;
}

[data-theme='light'] .zs-top-garland-banner img {
  mix-blend-mode: multiply !important;
  opacity: 0.96 !important;
}

[data-theme='dark'] .zs-top-garland-banner img {
  mix-blend-mode: normal !important;
  border-bottom-left-radius: 28px !important;
  border-bottom-right-radius: 28px !important;
  opacity: 0.88 !important;
  mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 1) 62%, rgba(0, 0, 0, 0) 100%) !important;
  -webkit-mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 1) 62%, rgba(0, 0, 0, 0) 100%) !important;
}

.zs-xmas-tree-backdrop {
  position: fixed !important;
  right: 1.25rem !important;
  bottom: 22px !important;
  width: min(340px, 28vw) !important;
  height: auto !important;
  pointer-events: none !important;
  user-select: none !important;
  z-index: 2 !important;
}

[data-theme='light'] .zs-xmas-tree-backdrop {
  opacity: 0.82 !important;
}

[data-theme='dark'] .zs-xmas-tree-backdrop {
  opacity: 0.72 !important;
}
"""
globals_file.write_text(css_code + exact_url_css, encoding="utf-8")

# 2. Update page.tsx with exact URLs (replace if already present, otherwise inject cleanly)
code = page_file.read_text(encoding="utf-8")

exact_urls_jsx = f"""
      {/* EXACT USER CHRISTMAS GARLAND & TREE BACKGROUND LAYERS (NON-BLOCKING) */}
      {{(resolvedStudioTheme === 'christmas_classic' || resolvedStudioTheme === 'winter') && (
        <>
          <div aria-hidden="true" className="zs-top-garland-banner">
            <img src="{GARLAND_URL}" referrerPolicy="no-referrer" alt="" />
            <img
              src="{GARLAND_URL}"
              referrerPolicy="no-referrer"
              alt=""
              style={{{{ transform: 'scaleX(-1)' }}}}
            />
          </div>
          <div aria-hidden="true" className="zs-xmas-tree-backdrop">
            <img
              src="{TREE_URL}"
              referrerPolicy="no-referrer"
              alt=""
              style={{{{ width: '100%', height: 'auto', display: 'block' }}}}
            />
          </div>
        </>
      )}
"""

existing_exact_re = re.compile(
    r"\s*\{\s*/\*\s*EXACT USER CHRISTMAS GARLAND & TREE BACKGROUND LAYERS.*?</>\s*\}\s*",
    re.DOTALL,
)

if existing_exact_re.search(code):
    code = existing_exact_re.sub(exact_urls_jsx, code, count=1)
else:
    modal_anchor = "{/* ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL */}"
    m_idx = code.find(modal_anchor)
    if m_idx != -1:
        code = code[:m_idx] + exact_urls_jsx + "\n      " + code[m_idx:]
    else:
        last_close = code.rfind("    </div>\n  );\n}")
        if last_close == -1:
            raise RuntimeError("Could not find a safe JSX insertion point in frontend/app/page.tsx")
        code = code[:last_close] + exact_urls_jsx + code[last_close:]

code = code.replace(
    "vectorSrc: '/images/realistic-christmas-tree.svg'",
    f"vectorSrc: '{TREE_URL}'",
)
code = code.replace(
    'src="/images/realistic-christmas-tree.svg"',
    f'src="{TREE_URL}" referrerPolicy="no-referrer"',
)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Exact Christmas Tree and Garland image URLs applied cleanly to page.tsx!")
