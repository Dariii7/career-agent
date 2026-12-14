import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
public_images_dir = frontend_dir / "public" / "images"
globals_file = frontend_dir / "app" / "globals.css"

snow_svg_file = public_images_dir / "snow-mountain-range.svg"
if snow_svg_file.exists():
    shutil.copy2(snow_svg_file, snow_svg_file.with_suffix(".svg.with_mountains.bak"))
shutil.copy2(globals_file, globals_file.with_suffix(".css.snow_only.bak"))

# 1. Replace snow-mountain-range.svg with a pure, soft stationary snowdrift (zero mountains)
pure_snow_bottom_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="120" viewBox="0 0 1600 120" preserveAspectRatio="none" fill="none">
  <defs>
    <linearGradient id="snowBankBack" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#e8eff8" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#d5e1f0" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="snowBankMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f5f8fc" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#e3ecf7" stop-opacity="0.98"/>
    </linearGradient>
    <linearGradient id="snowBankFront" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#f7fafe"/>
      <stop offset="100%" stop-color="#ebf1f8"/>
    </linearGradient>
  </defs>

  <!-- Back Soft Snowbank Contour -->
  <path d="M-20 56C135 34 290 68 465 48C640 28 805 66 985 46C1165 26 1335 64 1500 44C1555 38 1590 44 1620 42V120H-20V56Z" fill="url(#snowBankBack)"/>

  <!-- Middle Layered Snowdrift -->
  <path d="M-20 72C150 52 315 84 495 66C675 48 845 82 1030 64C1215 46 1380 80 1535 62C1575 58 1600 62 1620 60V120H-20V72Z" fill="url(#snowBankMid)"/>

  <!-- Foreground Smooth Snow Cushion -->
  <path d="M-20 88C165 70 345 98 535 82C725 66 905 98 1095 80C1285 62 1445 92 1620 78V120H-20V88Z" fill="url(#snowBankFront)"/>
</svg>
"""
snow_svg_file.write_text(pure_snow_bottom_svg, encoding="utf-8")

# 2. Adjust bottom snow height & seat the frosted Christmas tree smoothly on the snowbank
css_code = globals_file.read_text(encoding="utf-8")
snow_only_marker = "/* === ZEHRA STUDIO PURE BOTTOM SNOWDRIFT OVERRIDE === */"
if snow_only_marker in css_code:
    css_code = css_code.split(snow_only_marker)[0].rstrip()

snow_only_css = r"""

/* === ZEHRA STUDIO PURE BOTTOM SNOWDRIFT OVERRIDE === */
.zs-snow-mountain-footer {
  height: 76px !important;
}

.zs-xmas-tree-backdrop {
  bottom: 16px !important;
  right: 1.5rem !important;
}
"""
globals_file.write_text(css_code + snow_only_css, encoding="utf-8")
print("SUCCESS: Removed mountains from the bottom and kept only stationary snow!")
