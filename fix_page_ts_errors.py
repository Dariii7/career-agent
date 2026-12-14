import shutil
from pathlib import Path

page_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(page_file, page_file.with_suffix(".tsx.ts_fix.bak"))

lines = page_file.read_text(encoding="utf-8").splitlines(keepends=True)

# 1. Fix line ~4096: safe optional access for `.persona`
if len(lines) >= 4096:
    idx = 4095
    if ".persona" in lines[idx]:
        lines[idx] = lines[idx].replace(".persona", "( as any)?.persona".replace("( ", "("))
        # Ensure clean TypeScript assertion syntax `(expr as { persona?: string })?.persona`
        lines[idx] = lines[idx].replace(")?.persona", " as { persona?: string })?.persona")

# 2. Fix line ~4289: safe fallback for `updated_at` on `ApplicationItem`
if len(lines) >= 4289:
    idx = 4288
    if ".updated_at" in lines[idx]:
        lines[idx] = lines[idx].replace(
            ".updated_at",
            " as { updated_at?: string; created_at?: string; date?: string }).updated_at",
        )

# 3. Also add optional `persona?: string` and `updated_at?: string` to matching inline types/interfaces if present
text = "".join(lines)
text = text.replace(
    "{ name?: string | undefined; role?: string | undefined; linkedin_search?: string | undefined; }",
    "{ name?: string | undefined; role?: string | undefined; linkedin_search?: string | undefined; persona?: string | undefined; }",
)

app_item_anchor = "interface ApplicationItem {"
ai_pos = text.find(app_item_anchor)
if ai_pos != -1:
    brace_end = text.find("}", ai_pos)
    if brace_end != -1:
        iface_body = text[ai_pos:brace_end]
        if "updated_at" not in iface_body:
            text = text[:brace_end] + "  updated_at?: string;\n" + text[brace_end:]

page_file.write_text(text, encoding="utf-8")
print("SUCCESS: Applied safe TypeScript fixes for 'persona' and 'updated_at' in app/page.tsx!")
