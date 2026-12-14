import py_compile
import re
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_main = root / "backend" / "main.py"
frontend_page = root / "frontend" / "app" / "page.tsx"

# --- 1. UPDATE BACKEND/MAIN.PY FOR OVERSEAS REMOTE & RELOCATION ---
b_code = backend_main.read_text(encoding="utf-8")

old_loc_block = re.compile(
    r"PREFERRED_LOCATION_TERMS\s*=\s*\(.*?\)\s*def _is_preferred_location\(loc:\s*str\)\s*->\s*bool:.*?return any\(term in s for term in PREFERRED_LOCATION_TERMS\)",
    re.DOTALL,
)

new_loc_block = '''INDIA_HUB_TERMS = (
    "chennai",
    "trivandrum",
    "thiruvananthapuram",
    "bengaluru",
    "bangalore",
    "hyderabad",
    "pune",
    "mumbai",
    "delhi",
    "noida",
    "gurgaon",
    "gurugram",
    "kolkata",
    "india",
    "pan india",
)


def _is_preferred_location(loc: str) -> bool:
    """Allow India hubs, global/overseas remote, and international relocation roles."""
    return True


def _tag_work_arrangement(loc: str, desc: str = "") -> str:
    blob = f"{loc or ''} {desc[:600] if desc else ''}".lower()
    is_india = any(t in blob for t in INDIA_HUB_TERMS)
    is_remote = any(t in blob for t in ("remote", "work from home", "wfh", "anywhere", "virtual"))
    if is_india and is_remote:
        return "India / Remote"
    if is_india:
        return "India Hub"
    if is_remote:
        return "Global / Overseas Remote"
    return "Overseas / Relocation"'''

if old_loc_block.search(b_code):
    b_code = old_loc_block.sub(new_loc_block, b_code, count=1)

# Update Gemini rubric so overseas remote & relocation roles are scored without location penalty
old_rubric = (
    "Evaluate candidate fit for {job['title']} at {job['company']} using Clinical SAS & Biometrics ATS criteria "
    "(weight Base SAS, SAS Enterprise Guide, Altair Analytics Workbench, PROC SQL, SAS Macros, CDISC SDTM/ADaM, "
    "and TLF generation/validation heavily). Return ONLY valid JSON:"
)
new_rubric = (
    "Evaluate candidate fit for {job['title']} at {job['company']} using Clinical SAS & Biometrics ATS criteria "
    "(weight Base SAS, SAS Enterprise Guide, Altair Analytics Workbench, PROC SQL, SAS Macros, CDISC SDTM/ADaM, "
    "and TLF generation/validation heavily). The candidate is based in India and is open to Indian hubs, "
    "overseas/global remote roles, and international relocation (including visa-sponsored roles)—do not lower "
    "match_score due to country or location. Return ONLY valid JSON:"
)
if old_rubric in b_code:
    b_code = b_code.replace(old_rubric, new_rubric, 1)

old_summary_hint = '"overall_summary": "2-sentence plain-English overview of the role responsibilities, location/shift, and core SAS/data stack required."'
new_summary_hint = '"overall_summary": "2-sentence plain-English overview of the role responsibilities, remote/relocation or visa sponsorship notes, and core SAS/data stack required."'
if old_summary_hint in b_code:
    b_code = b_code.replace(old_summary_hint, new_summary_hint, 1)

# Tag saved job location with mobility mode (India Hub / Global Remote / Overseas Relocation)
old_job_loc = '"location": job.get("location") or "Remote",'
new_job_loc = '"location": f"{job.get(\'location\') or \'Global\'} • {_tag_work_arrangement(job.get(\'location\', \'\'), job.get(\'description\', \'\'))}",'
if old_job_loc in b_code:
    b_code = b_code.replace(old_job_loc, new_job_loc, 1)

# Scan up to 7 CROs per run
b_code = b_code.replace("for comp in targets[:5]:", "for comp in targets[:7]:", 1)

backend_main.write_text(b_code, encoding="utf-8")
py_compile.compile(str(backend_main), doraise=True)

# --- 2. UPDATE REFERRAL NOTE IN FRONTEND/APP/PAGE.TSX ---
f_code = frontend_page.read_text(encoding="utf-8")
old_ref_note = (
    "I have hands-on experience in Clinical SAS Programming (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, "
    "and CDISC SDTM/ADaM standards) and would truly appreciate a referral if my background aligns."
)
new_ref_note = (
    "I have hands-on experience in Clinical SAS Programming (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, "
    "and CDISC SDTM/ADaM standards) and am open to both remote work and relocation. I would truly appreciate "
    "a referral if my background aligns."
)
if old_ref_note in f_code:
    f_code = f_code.replace(old_ref_note, new_ref_note, 1)
    frontend_page.write_text(f_code, encoding="utf-8")

print("SUCCESS: Overseas Remote & Relocation support enabled across discovery, scoring, and referral notes!")
