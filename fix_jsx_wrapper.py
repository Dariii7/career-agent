from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
code = frontend_page.read_text(encoding="utf-8")

ref_call_idx = code.find("handleCopyReferralNote(notif)")
if ref_call_idx == -1:
    raise RuntimeError("Could not find handleCopyReferralNote(notif) in frontend/app/page.tsx")

# Locate the Copy Referral Note <button>...</button>
btn_start = code.rfind("<button", 0, ref_call_idx)
btn_close = code.find("</button>", ref_call_idx)
if btn_start == -1 or btn_close == -1:
    raise RuntimeError("Could not locate <button> boundaries around handleCopyReferralNote")
btn_end = btn_close + len("</button>")

# Locate the immediately preceding <a>...</a> link
a_close = code.rfind("</a>", 0, btn_start)
if a_close == -1:
    raise RuntimeError("Could not locate preceding </a> tag")
a_start = code.rfind("<a", 0, a_close)
if a_start == -1:
    raise RuntimeError("Could not locate opening <a tag")

a_tag_open_end = code.find(">", a_start)
a_open_tag = code[a_start : a_tag_open_end + 1]

# Extract key={...} with balanced braces if present on <a>
key_attr = ""
key_pos = a_open_tag.find("key={")
if key_pos != -1:
    brace_start = a_open_tag.find("{", key_pos)
    depth = 0
    key_end = brace_start
    for i in range(brace_start, len(a_open_tag)):
        if a_open_tag[i] == "{":
            depth += 1
        elif a_open_tag[i] == "}":
            depth -= 1
            if depth == 0:
                key_end = i + 1
                break
    key_attr = " " + a_open_tag[key_pos:key_end].strip()
    cleaned_a_open = a_open_tag[:key_pos] + a_open_tag[key_end:]
else:
    cleaned_a_open = a_open_tag

fixed_a_block = cleaned_a_open + code[a_tag_open_end + 1 : a_close + len("</a>")]
btn_block = code[btn_start:btn_end]

wrapped_jsx = (
    f'<div{key_attr} className="inline-flex flex-wrap items-center gap-2">\n'
    f"  {fixed_a_block}\n"
    f"  {btn_block}\n"
    f"</div>"
)

code = code[:a_start] + wrapped_jsx + code[btn_end:]
frontend_page.write_text(code, encoding="utf-8")

line_num = code[:a_start].count("\n") + 1
print(f"SUCCESS: Wrapped referral link and Copy Referral Note button at line {line_num}!")
