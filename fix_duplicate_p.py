from pathlib import Path

frontend_file = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
lines = frontend_file.read_text(encoding="utf-8").splitlines()

cleaned = []
removed = 0
for i, line in enumerate(lines):
    if (
        line.strip() == "const p = profRes.data;"
        and i + 1 < len(lines)
        and "lastSavedProfileRef.current =" in lines[i + 1]
    ):
        removed += 1
        continue
    cleaned.append(line)

if removed == 0:
    raise RuntimeError("Duplicate 'const p = profRes.data;' line was not found.")

frontend_file.write_text("\n".join(cleaned) + "\n", encoding="utf-8")
print(f"SUCCESS: Removed {removed} duplicate 'const p' declaration(s)!")
