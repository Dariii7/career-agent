import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
frontend_dir = root / "frontend"
globals_file = frontend_dir / "app" / "globals.css"
page_file = frontend_dir / "app" / "page.tsx"

globals_bak = globals_file.with_suffix(".css.moonlit_xmas.bak")
page_bak = page_file.with_suffix(".tsx.moonlit_xmas.bak")

if not globals_bak.exists() or not page_bak.exists():
    raise RuntimeError("Backup files (.moonlit_xmas.bak) were not found; aborting.")

shutil.copy2(globals_bak, globals_file)
shutil.copy2(page_bak, page_file)

# Ensure any cached 'moonlit_christmas' value in browser localStorage falls back cleanly to 'couture_ivory'
code = page_file.read_text(encoding="utf-8")
old_read = "const modeToApply = savedMode || 'couture_ivory';"
new_read = (
    "const modeToApply = !savedMode || (savedMode as string) === 'moonlit_christmas' "
    "? 'couture_ivory' : savedMode;"
)
if old_read in code:
    code = code.replace(old_read, new_read, 1)

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: Restored previous theme setup (pure bottom snow, frosted tree, gliding Santa & high-contrast visibility)!")
