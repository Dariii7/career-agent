import hashlib
import hmac
import html as html_lib
import json
import os
import re
import uuid
from datetime import datetime, timezone
from io import BytesIO
from urllib.parse import quote

import httpx
from docx import Document
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response, StreamingResponse
from google import genai
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SERVICE_ROLE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
APP_SECRET = os.getenv("APP_SECRET_KEY") or SUPABASE_SERVICE_ROLE_KEY[:32]

supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)
ai_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

app = FastAPI(title="Career Agent API", version="2.0.0")

_DEFAULT_ORIGINS = "https://career-agent-ruby.vercel.app,http://localhost:3000"
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("FRONTEND_ORIGINS", _DEFAULT_ORIGINS).split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


# --- AUTH & HELPERS ---

def get_current_user(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    jwt_token = authorization.split(" ", 1)[1].strip()
    user_resp = supabase.auth.get_user(jwt_token)
    if not user_resp or not user_resp.user:
        raise HTTPException(status_code=401, detail="Invalid or expired session token")
    return user_resp.user


def gemini_json(prompt: str) -> dict:
    if not ai_client:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured in backend/.env")
    resp = ai_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    raw = (resp.text or "").strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1]
    if raw.endswith("```"):
        raw = raw.rsplit("```", 1)[0]
    return json.loads(raw.strip())


def extract_resume_text(filename: str, content: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".docx"):
        doc = Document(BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    # PDF extraction with library fallbacks
    for mod_name in ("pypdf", "PyPDF2"):
        try:
            mod = __import__(mod_name)
            reader = mod.PdfReader(BytesIO(content))
            pages = [page.extract_text() or "" for page in reader.pages]
            text = "\n".join(pages).strip()
            if text:
                return text
        except Exception:
            pass

    try:
        import fitz  # PyMuPDF

        pdf = fitz.open(stream=content, filetype="pdf")
        return "\n".join(page.get_text() for page in pdf).strip()
    except Exception:
        return content.decode("utf-8", errors="ignore")[:8000]


def build_tailored_pdf(
    full_name: str,
    email: str,
    job_title: str,
    company: str,
    tailored_summary: str,
    matched_skills: list[str],
    base_resume_text: str,
) -> bytes:
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

        buf = BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=LETTER, topMargin=36, bottomMargin=36, leftMargin=44, rightMargin=44)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("NameHeader", parent=styles["Heading1"], fontSize=16, spaceAfter=4)
        sub_style = ParagraphStyle("SubHeader", parent=styles["Normal"], fontSize=9.5, textColor="#475569", spaceAfter=12)
        h2_style = ParagraphStyle("SecHeader", parent=styles["Heading2"], fontSize=11, spaceBefore=10, spaceAfter=4)
        body_style = ParagraphStyle("BodyTextCustom", parent=styles["Normal"], fontSize=9.5, leading=13)

        safe = lambda s: (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        story = [
            Paragraph(safe(full_name or email), title_style),
            Paragraph(f"{safe(email)} | Tailored for {safe(job_title)} at {safe(company)}", sub_style),
            Paragraph("TAILORED PROFESSIONAL SUMMARY", h2_style),
            Paragraph(safe(tailored_summary), body_style),
            Paragraph("CORE ALIGNED SKILLS", h2_style),
            Paragraph(safe(", ".join(matched_skills)), body_style),
            Paragraph("EXPERIENCE & BACKGROUND", h2_style),
        ]
        for line in (base_resume_text or "").splitlines():
            clean = line.strip()
            if clean:
                story.append(Paragraph(safe(clean), body_style))
                story.append(Spacer(1, 3))

        doc.build(story)
        return buf.getvalue()
    except Exception:
        # Fallback if reportlab is not installed
        lines = [
            full_name or email,
            f"Tailored for {job_title} at {company}",
            "",
            "SUMMARY:",
            tailored_summary,
            "",
            "SKILLS: " + ", ".join(matched_skills),
            "",
            base_resume_text[:3500],
        ]
        text_payload = "\n".join(lines).replace("(", "[").replace(")", "]")
        stream = f"BT /F1 10 Tf 40 750 Td ({text_payload[:1800]}) Tj ET"
        pdf_bytes = (
            "%PDF-1.4\n1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\n"
            "2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj\n"
            "3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>endobj\n"
            f"4 0 obj<< /Length {len(stream)} >>stream\n{stream}\nendstream\nendobj\n"
            "5 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj\n"
            "xref\n0 6\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000241 00000 n \n"
            f"0000000{290 + len(stream)} 00000 n \ntrailer<< /Size 6 /Root 1 0 R >>\nstartxref\n{360 + len(stream)}\n%%EOF"
        ).encode("latin-1", errors="ignore")
        return pdf_bytes


def make_decision_token(app_id: str) -> str:
    return hmac.new(APP_SECRET.encode(), app_id.encode(), hashlib.sha256).hexdigest()[:32]


def verify_decision_token(app_id: str, token: str) -> bool:
    return bool(token) and hmac.compare_digest(make_decision_token(app_id), token)


def verify_webhook_secret(provided: str | None) -> None:
    """Fail closed: a webhook with no configured secret is rejected, not open to everyone."""
    expected = os.getenv("WEBHOOK_SECRET", "")
    if not expected or not provided or not hmac.compare_digest(expected, provided):
        raise HTTPException(status_code=401, detail="Invalid or missing webhook secret")


def send_approval_email(
    to_email: str,
    app_id: str,
    job_title: str,
    company: str,
    score: int,
    summary: str,
    posted_date: str = "Recently posted",
    hire_chance: str = "Medium",
    resume_edits: list[str] | None = None,
    source_portal: str = "Career Portal",
    job_url: str = "",
):
    user2_email = os.getenv("USER2_EMAIL", "").strip().lower()
    if user2_email and to_email.strip().lower() == user2_email:
        api_key = os.getenv("RESEND_API_KEY_USER2") or os.getenv("RESEND_API_KEY_USER1")
    else:
        api_key = os.getenv("RESEND_API_KEY_USER1")

    if not api_key:
        return

    token = make_decision_token(app_id)
    approve_url = f"{API_BASE_URL}/api/applications/{app_id}/decision?action=approve&token={token}"
    reject_url = f"{API_BASE_URL}/api/applications/{app_id}/decision?action=reject&token={token}"
    esc = lambda v: html_lib.escape(str(v or ""))
    job_title, company, summary = esc(job_title), esc(company), esc(summary)
    posted_date, hire_chance, source_portal = esc(posted_date), esc(hire_chance), esc(source_portal)
    edits_html = "".join(f"<li>{esc(e)}</li>" for e in (resume_edits or [])[:3]) or "<li>Resume aligns well with core requirements.</li>"
    safe_url = job_url if job_url.startswith(("https://", "http://")) else ""
    view_link = f'<a href="{html_lib.escape(safe_url, quote=True)}" style="color:#4f46e5;font-weight:bold;">Open Original Posting &rarr;</a>' if safe_url else ""

    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:620px;margin:auto;padding:22px;border:1px solid #e2e8f0;border-radius:14px;background:#ffffff;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <span style="background:#eef2ff;color:#3730a3;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:bold;">
          {score}% Match &bull; {hire_chance} Chance
        </span>
        <span style="color:#64748b;font-size:12px;">Posted: <strong>{posted_date}</strong> &bull; via {source_portal}</span>
      </div>
      <h2 style="color:#0f172a;margin:8px 0 4px;">{job_title}</h2>
      <p style="color:#475569;font-weight:bold;margin:0 0 14px;">{company}</p>
      <div style="background:#f8fafc;padding:14px;border-radius:10px;border:1px solid #e2e8f0;margin-bottom:14px;">
        <p style="margin:0 0 6px;font-size:12px;font-weight:bold;color:#334155;text-transform:uppercase;">Overall Job Summary</p>
        <p style="margin:0;color:#1e293b;font-size:14px;line-height:1.5;">{summary}</p>
      </div>
      <div style="margin-bottom:16px;">
        <p style="margin:0 0 6px;font-size:12px;font-weight:bold;color:#334155;text-transform:uppercase;">Recommended Resume Tweaks</p>
        <ul style="margin:0;padding-left:18px;color:#475569;font-size:13px;">{edits_html}</ul>
      </div>
      {view_link}
      <div style="margin-top:20px;padding-top:16px;border-top:1px solid #e2e8f0;">
        <a href="{approve_url}" style="background:#4f46e5;color:#fff;padding:12px 18px;border-radius:8px;text-decoration:none;font-weight:bold;margin-right:10px;display:inline-block;">
          Apply Automatically
        </a>
        <a href="{reject_url}" style="background:#f1f5f9;color:#334155;padding:12px 18px;border-radius:8px;text-decoration:none;font-weight:bold;display:inline-block;">
          Skip this role
        </a>
      </div>
    </div>
    """
    try:
        httpx.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "from": "Career Agent <onboarding@resend.dev>",
                "to": [to_email],
                "subject": f"[{score}% Match | Posted {posted_date}] {job_title} — {company}",
                "html": html,
            },
            timeout=10,
        )
    except Exception:
        pass


# --- CORE ENDPOINTS ---

@app.get("/health")
async def health_check():
    return {"status": "healthy", "gemini_configured": bool(GEMINI_API_KEY)}


@app.post("/api/resumes/upload")
async def upload_resume(file: UploadFile = File(...), user=Depends(get_current_user)):
    content = await file.read()
    filename = file.filename or "resume.pdf"
    raw_text = extract_resume_text(filename, content)
    storage_path = f"{user.id}/{uuid.uuid4().hex[:8]}_{filename}"

    supabase.storage.from_("resumes").upload(
        storage_path,
        content,
        {"content-type": file.content_type or "application/pdf", "upsert": "true"},
    )

    supabase.table("profiles").upsert(
        {"id": user.id, "email": user.email},
        on_conflict="id",
    ).execute()

    supabase.table("resumes").update({"is_primary": False}).eq("user_id", user.id).execute()
    inserted = (
        supabase.table("resumes")
        .insert(
            {
                "user_id": user.id,
                "file_name": filename,
                "storage_path": storage_path,
                "raw_text": raw_text,
                "is_primary": True,
            }
        )
        .execute()
        .data[0]
    )
    return {"status": "uploaded", "resume": inserted}


@app.post("/api/jobs/analyze")
async def analyze_job(payload: dict, user=Depends(get_current_user)):
    title = payload.get("title", "").strip()
    company = payload.get("company", "").strip()
    location = payload.get("location", "Remote / Hybrid").strip()
    job_url = payload.get("job_url", "").strip()
    description = payload.get("description", "").strip()

    if not title or not company or not description:
        raise HTTPException(status_code=400, detail="Title, company, and description are required.")

    resume_res = (
        supabase.table("resumes")
        .select("*")
        .eq("user_id", user.id)
        .eq("is_primary", True)
        .limit(1)
        .execute()
    )
    if not resume_res.data:
        raise HTTPException(status_code=400, detail="Please upload a primary resume under Resume & Profile first.")
    resume = resume_res.data[0]

    profile_res = supabase.table("profiles").select("*").eq("id", user.id).maybe_single().execute()
    full_name = (profile_res.data or {}).get("full_name") or user.email

    prompt = f"""
    Analyze this candidate's resume against the job posting and return ONLY valid JSON:
    {{
      "match_score": <integer 0-100>,
      "matched_skills": ["skill1", "skill2"],
      "missing_skills": ["gap1", "gap2"],
      "tailored_summary": "3-4 sentence ATS-optimized summary tailored to {title} at {company} using only truthful candidate experience."
    }}

    CANDIDATE RESUME:
    {resume.get("raw_text", "")[:4500]}

    JOB POSTING ({title} at {company}):
    {description[:4500]}
    """
    analysis = gemini_json(prompt)
    score = int(analysis.get("match_score", 75))
    matched = analysis.get("matched_skills") or []
    missing = analysis.get("missing_skills") or []
    tailored_summary = analysis.get("tailored_summary") or ""

    pdf_bytes = build_tailored_pdf(
        full_name=full_name,
        email=user.email,
        job_title=title,
        company=company,
        tailored_summary=tailored_summary,
        matched_skills=matched,
        base_resume_text=resume.get("raw_text", ""),
    )
    tailored_path = f"{user.id}/tailored/{uuid.uuid4().hex[:12]}.pdf"
    supabase.storage.from_("resumes").upload(
        tailored_path,
        pdf_bytes,
        {"content-type": "application/pdf", "upsert": "true"},
    )

    job_row = (
        supabase.table("jobs")
        .insert(
            {
                "user_id": user.id,
                "title": title,
                "company": company,
                "location": location,
                "job_url": job_url or None,
                "description": description,
                "source": "manual_entry",
            }
        )
        .execute()
        .data[0]
    )

    app_row = (
        supabase.table("applications")
        .insert(
            {
                "user_id": user.id,
                "job_id": job_row["id"],
                "resume_id": resume["id"],
                "status": "pending_approval",
                "match_score": score,
                "gap_analysis": analysis,
                "tailored_resume_path": tailored_path,
            }
        )
        .execute()
        .data[0]
    )

    send_approval_email(user.email, app_row["id"], title, company, score, tailored_summary)

    return {
        "application_id": app_row["id"],
        "match_score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "tailored_summary": tailored_summary,
        "analysis": analysis,
    }


def _decision_page(title: str, message: str, form_html: str = "") -> HTMLResponse:
    return HTMLResponse(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html_lib.escape(title)}</title></head>
<body style="font-family:Arial,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;background:#f8fafc;">
<main style="background:#fff;padding:32px;border-radius:16px;border:1px solid #e2e8f0;text-align:center;max-width:420px;">
<h1 style="color:#0f172a;font-size:22px;margin:0 0 8px;">{html_lib.escape(title)}</h1>
<p style="color:#334155;line-height:1.5;">{html_lib.escape(message)}</p>{form_html}</main></body></html>""")


@app.get("/api/applications/{app_id}/decision", response_class=HTMLResponse)
async def decide_application_via_email(
    app_id: str,
    action: str = Query(...),
    token: str = Query(default=""),
):
    """Opening the email link only shows a confirmation page. Nothing changes until the button is pressed,
    so mail scanners and link previews cannot approve or skip an application by accident."""
    if action not in ("approve", "reject") or not verify_decision_token(app_id, token):
        return _decision_page("Link not valid", "This link is invalid or has expired. Please use your dashboard instead.")
    verb = "Approve this application" if action == "approve" else "Skip this role"
    form = (
        f'<form method="post" action="{API_BASE_URL}/api/applications/{html_lib.escape(app_id)}/decision">'
        f'<input type="hidden" name="action" value="{action}"><input type="hidden" name="token" value="{html_lib.escape(token)}">'
        f'<button type="submit" style="background:#4f46e5;color:#fff;border:0;padding:12px 20px;border-radius:8px;font-size:16px;font-weight:bold;cursor:pointer;">{verb}</button></form>'
    )
    return _decision_page("Please confirm", "Press the button below to confirm your choice.", form)


@app.post("/api/applications/{app_id}/decision", response_class=HTMLResponse)
async def confirm_application_decision(app_id: str, action: str = Form(...), token: str = Form(...)):
    if action not in ("approve", "reject") or not verify_decision_token(app_id, token):
        return _decision_page("Link not valid", "This link is invalid or has expired. Please use your dashboard instead.")
    new_status = "approved" if action == "approve" else "rejected"
    apply_mode = "auto" if action == "approve" else "dismissed"
    supabase.table("applications").update(
        {"status": new_status, "apply_mode": apply_mode, "updated_at": datetime.now(timezone.utc).isoformat()}
    ).eq("id", app_id).execute()
    label = "approved" if action == "approve" else "skipped"
    return _decision_page(f"Application {label}", "Your board has been updated. You can close this tab now.")


@app.post("/api/referrals/generate")
async def generate_referral_outreach(payload: dict, user=Depends(get_current_user)):
    company = payload.get("company", "").strip()
    role = payload.get("role", "").strip()
    if not company or not role:
        raise HTTPException(status_code=400, detail="Company and role are required.")

    resume_res = (
        supabase.table("resumes")
        .select("raw_text")
        .eq("user_id", user.id)
        .eq("is_primary", True)
        .limit(1)
        .execute()
    )
    resume_text = resume_res.data[0]["raw_text"][:2500] if resume_res.data else ""

    prompt = f"""
    Write LinkedIn referral outreach copy for a candidate applying to {role} at {company}.
    Candidate Resume Snippet: {resume_text}
    Return ONLY valid JSON:
    {{
      "connection_note": "Under 280 characters polite LinkedIn connection request",
      "direct_message": "Short 4-5 sentence follow-up DM asking for referral guidance"
    }}
    """
    copy_data = gemini_json(prompt)
    copy_data["recruiter_search_url"] = (
        f"[https://www.linkedin.com/search/results/people/?keywords=](https://www.linkedin.com/search/results/people/?keywords=){quote(f'{company} recruiter')}"
    )
    copy_data["peer_search_url"] = (
        f"[https://www.linkedin.com/search/results/people/?keywords=](https://www.linkedin.com/search/results/people/?keywords=){quote(f'{company} {role}')}"
    )
    return copy_data


# --- UPGRADED ROUTES: NOTIFICATIONS, COMPANY INSIGHTS, INTERVIEW PREP, DOCX ROUND-TRIP ---

@app.post("/api/notifications/{notif_id}/decide")
async def decide_notification(notif_id: str, payload: dict, user=Depends(get_current_user)):
    action = payload.get("action")
    notif = (
        supabase.table("notifications")
        .select("*")
        .eq("id", notif_id)
        .eq("user_id", user.id)
        .single()
        .execute()
        .data
    )
    app_id = notif.get("application_id")
    if action == "auto":
        new_status, apply_mode = "approved", "auto"
    elif action == "manual":
        new_status, apply_mode = "manual_applying", "manual"
    else:
        new_status, apply_mode = "rejected", "dismissed"

    supabase.table("notifications").update({"is_read": True, "decision": action}).eq("id", notif_id).execute()
    if app_id:
        supabase.table("applications").update({"status": new_status, "apply_mode": apply_mode}).eq("id", app_id).execute()
    return {"status": "ok", "application_status": new_status, "apply_mode": apply_mode}


@app.post("/api/companies/insights")
async def get_company_insights(payload: dict, user=Depends(get_current_user)):
    company = payload["company"].strip()
    role = payload.get("role", "Specialist / Engineer").strip()
    location = payload.get("location", "India").strip()

    prompt = f"""
    Provide realistic market intelligence for {company} for the role "{role}" in {location}.
    Return ONLY valid JSON:
    {{
      "overview": "2-sentence summary of company domain and reputation",
      "work_culture_rating": "e.g. 4.1 / 5 (estimated)",
      "interview_difficulty": "Easy | Moderate | Hard",
      "pros": ["...", "..."],
      "cons": ["...", "..."],
      "salary_estimate": {{
        "entry_level": "e.g. 5 - 8 LPA",
        "mid_level": "e.g. 10 - 16 LPA",
        "senior_level": "e.g. 18 - 28 LPA",
        "notes": "Compensation varies by city, experience, and bonus structure."
      }}
    }}
    """
    data = gemini_json(prompt)
    q_comp = quote(company)
    q_role = quote(f"{company} {role}")
    data["external_links"] = {
        "ambitionbox": f"[https://www.ambitionbox.com/search?q=](https://www.ambitionbox.com/search?q=){q_comp}",
        "glassdoor": f"[https://www.glassdoor.co.in/Search/results.htm?keyword=](https://www.glassdoor.co.in/Search/results.htm?keyword=){q_comp}",
        "linkedin_salary": f"[https://www.linkedin.com/jobs/search/?keywords=](https://www.linkedin.com/jobs/search/?keywords=){q_role}",
        "levels_fyi": f"[https://www.levels.fyi/t/software-engineer?search=](https://www.levels.fyi/t/software-engineer?search=){q_comp}",
    }
    supabase.table("companies").upsert(
        {"user_id": user.id, "name": company, "rating_summary": data.get("overview"), "salary_benchmark": data},
        on_conflict="user_id,name",
    ).execute()
    return data


@app.post("/api/interviews/prep")
async def generate_interview_prep(payload: dict, user=Depends(get_current_user)):
    company = payload["company"]
    role = payload["role"]
    jd = payload.get("description", "")[:3500]

    resume_res = (
        supabase.table("resumes")
        .select("raw_text")
        .eq("user_id", user.id)
        .eq("is_primary", True)
        .limit(1)
        .execute()
    )
    resume_text = resume_res.data[0]["raw_text"][:3000] if resume_res.data else ""

    prompt = f"""
    Prepare a targeted interview guide for {role} at {company}.
    Candidate Resume: {resume_text}
    Job Description: {jd}
    Return ONLY valid JSON:
    {{
      "technical_questions": [{{"question": "...", "ideal_answer_points": "..."}}],
      "behavioral_questions": [{{"question": "...", "star_tip": "..."}}],
      "questions_to_ask_interviewer": ["...", "..."]
    }}
    """
    prep_data = gemini_json(prompt)
    coach_prompt = (
        f"Act as a senior hiring manager at {company} interviewing me for {role}. "
        f"Ask me one realistic technical or scenario question at a time, critique my answer, "
        f"and help me bridge any skill gaps.\n\nJob Summary:\n{jd[:1200]}\n\nMy Background:\n{resume_text[:1200]}"
    )
    encoded_prompt = quote(coach_prompt)
    prep_data["ai_launchers"] = {
        "chatgpt_url": f"[https://chatgpt.com/?q=](https://chatgpt.com/?q=){encoded_prompt}",
        "claude_url": f"[https://claude.ai/new?q=](https://claude.ai/new?q=){encoded_prompt}",
    }
    return prep_data


@app.get("/api/applications/{app_id}/export-docx")
async def export_tailored_docx(app_id: str, user=Depends(get_current_user)):
    app_row = (
        supabase.table("applications")
        .select("*, jobs(*), profiles(full_name, email)")
        .eq("id", app_id)
        .eq("user_id", user.id)
        .single()
        .execute()
        .data
    )
    resume_row = (
        supabase.table("resumes")
        .select("raw_text")
        .eq("user_id", user.id)
        .eq("is_primary", True)
        .limit(1)
        .execute()
        .data[0]
    )
    gap = app_row.get("gap_analysis") or {}
    doc = Document()
    doc.add_heading((app_row.get("profiles") or {}).get("full_name") or user.email, level=1)
    doc.add_heading("Tailored Professional Summary", level=2)
    doc.add_paragraph(gap.get("tailored_summary", ""))
    doc.add_heading("Highlighted Skills", level=2)
    doc.add_paragraph(", ".join(gap.get("matched_skills", [])))
    doc.add_heading("Experience & Background", level=2)
    doc.add_paragraph(resume_row.get("raw_text", ""))

    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    filename = f"tailored_{app_id[:8]}.docx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/applications/{app_id}/upload-custom-pdf")
async def upload_custom_tailored_pdf(app_id: str, file: UploadFile = File(...), user=Depends(get_current_user)):
    content = await file.read()
    storage_path = f"{user.id}/tailored/{app_id}_custom.pdf"
    supabase.storage.from_("resumes").upload(
        storage_path, content, {"content-type": "application/pdf", "upsert": "true"}
    )
    supabase.table("applications").update({"tailored_resume_path": storage_path}).eq(
        "id", app_id
    ).eq("user_id", user.id).execute()
    return {"status": "updated", "tailored_resume_path": storage_path}


# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---
from concurrent.futures import ThreadPoolExecutor, as_completed

DEFAULT_SAS_KEYWORDS = [
    "Clinical SAS Programmer",
    "Statistical Programmer",
    "SAS Enterprise Guide",
    "CDISC SDTM ADaM",
    "Healthcare Data Analyst SAS",
]

DEFAULT_CRO_COMPANIES = [
    "IQVIA",
    "Parexel",
    "Fortrea",
    "ICON",
    "Syneos Health",
    "Novotech",
    "Veeva",
]

KNOWN_WORKDAY_ENDPOINTS = {
    "iqvia": [("iqvia", "wd1", "IQVIA")],
    "parexel": [("parexel", "wd1", "Parexel_External_Careers"), ("parexel", "wd1", "External")],
    "fortrea": [("fortrea", "wd1", "Fortrea"), ("fortrea", "wd1", "External")],
    "icon": [("iconplc", "wd3", "ICON"), ("iconplc", "wd3", "External")],
    "iconplc": [("iconplc", "wd3", "ICON")],
    "syneoshealth": [("syneoshealth", "wd1", "SyneosHealth"), ("syneoshealth", "wd1", "External")],
    "veeva": [("veeva", "wd1", "Veeva")],
    "covance": [("labcorp", "wd1", "LabcorpCareers")],
    "labcorp": [("labcorp", "wd1", "LabcorpCareers")],
}



INDIA_HUB_TERMS = (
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
    return "Overseas / Relocation"

def _clean_html(raw: str) -> str:
    return re.sub(r"<[^>]+>", " ", raw or "").strip()


def _fmt_posted_date(raw_val) -> str:
    if not raw_val:
        return "Open / Past Posting"
    s = str(raw_val).strip()
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        return s[:10]
    if s.isdigit() and len(s) >= 10:
        ts = int(s[:10])
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
    return s[:32]


def _fetch_greenhouse_board(slug: str, company_name: str) -> list[dict]:
    try:
        r = httpx.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true", timeout=4.5)
        if r.status_code != 200:
            return []
        return [
            {
                "title": j.get("title", ""),
                "company": company_name,
                "location": (j.get("location") or {}).get("name", "Remote"),
                "job_url": j.get("absolute_url", ""),
                "description": _clean_html(j.get("content", ""))[:5000],
                "posted_date": _fmt_posted_date(j.get("updated_at") or j.get("first_published")),
                "source": "greenhouse",
            }
            for j in r.json().get("jobs", [])[:12]
        ]
    except Exception:
        return []


def _fetch_lever_board(slug: str, company_name: str) -> list[dict]:
    try:
        r = httpx.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=4.5)
        if r.status_code != 200:
            return []
        return [
            {
                "title": j.get("text", ""),
                "company": company_name,
                "location": (j.get("categories") or {}).get("location", "Remote"),
                "job_url": j.get("hostedUrl", ""),
                "description": (j.get("descriptionPlain") or "")[:5000],
                "posted_date": _fmt_posted_date(j.get("createdAt")),
                "source": "lever",
            }
            for j in r.json()[:12]
        ]
    except Exception:
        return []


def _fetch_ashby_board(slug: str, company_name: str) -> list[dict]:
    try:
        r = httpx.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=4.5)
        if r.status_code != 200:
            return []
        return [
            {
                "title": j.get("title", ""),
                "company": company_name,
                "location": j.get("location") or "Remote",
                "job_url": j.get("jobUrl") or "",
                "description": (j.get("descriptionPlain") or _clean_html(j.get("descriptionHtml", "")))[:5000],
                "posted_date": _fmt_posted_date(j.get("publishedAt")),
                "source": "ashby",
            }
            for j in r.json().get("jobs", [])[:12]
        ]
    except Exception:
        return []


def _fetch_smartrecruiters_board(slug: str, company_name: str) -> list[dict]:
    try:
        url = f"https://api.smartrecruiters.com/v1/companies/{slug}/postings"
        r = httpx.get(url, timeout=4.5)
        if r.status_code != 200:
            return []
        out = []
        for j in r.json().get("content", [])[:5]:
            pid = j.get("id")
            if not pid:
                continue
            out.append(
                {
                    "title": j.get("name", ""),
                    "company": company_name,
                    "location": ((j.get("location") or {}).get("city") or "Remote"),
                    "job_url": f"https://jobs.smartrecruiters.com/{slug}/{pid}",
                    "description": f"{j.get('name', '')} at {company_name} ({((j.get('location') or {}).get('city') or 'Remote')})",
                    "posted_date": _fmt_posted_date(j.get("releasedDate")),
                    "source": "smartrecruiters",
                }
            )
        return out
    except Exception:
        return []


def _fetch_workday_board(slug: str, company_name: str, role_kw: str) -> list[dict]:
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    payload = {"appliedFacets": {}, "limit": 6, "offset": 0, "searchText": role_kw}
    targets = KNOWN_WORKDAY_ENDPOINTS.get(slug) or [
        (slug, "wd1", "External"),
        (slug, "wd5", "External"),
        (slug, "wd1", "Careers"),
    ]
    for tenant, wd, site in targets:
        base = f"https://{tenant}.{wd}.myworkdayjobs.com"
        api_url = f"{base}/wday/cxs/{tenant}/{site}/jobs"
        try:
            r = httpx.post(api_url, json=payload, headers=headers, timeout=4.0)
            if r.status_code != 200:
                continue
            postings = r.json().get("jobPostings") or []
            if not postings:
                continue
            results = []
            for p in postings[:5]:
                ext = p.get("externalPath") or ""
                detail_desc = ""
                if ext:
                    try:
                        d_res = httpx.get(f"{base}/wday/cxs/{tenant}/{site}{ext}", timeout=3.5)
                        if d_res.status_code == 200:
                            info = d_res.json().get("jobPostingInfo") or {}
                            detail_desc = _clean_html(info.get("jobDescription", ""))
                    except Exception:
                        pass
                results.append(
                    {
                        "title": p.get("title", ""),
                        "company": company_name,
                        "location": p.get("locationsText") or "Multiple Locations",
                        "job_url": f"{base}/en-US/{site}{ext}",
                        "description": (detail_desc or f"{p.get('title', '')} at {company_name}")[:5000],
                        "posted_date": _fmt_posted_date(p.get("postedOn")),
                        "source": "workday",
                    }
                )
            if results:
                return results
        except Exception:
            continue
    return []


def _fetch_public_role_feeds(keywords: list[str]) -> list[dict]:
    out = []
    seen_urls = set()
    for kw in keywords[:2]:
        try:
            r = httpx.get(f"https://remotive.com/api/remote-jobs?search={quote(kw)}", timeout=4.5)
            if r.status_code == 200:
                for j in r.json().get("jobs", [])[:5]:
                    u = j.get("url", "")
                    if u and u not in seen_urls:
                        seen_urls.add(u)
                        out.append(
                            {
                                "title": j.get("title", ""),
                                "company": j.get("company_name", "Remote Company"),
                                "location": j.get("candidate_required_location") or "Remote",
                                "job_url": u,
                                "description": _clean_html(j.get("description", ""))[:5000],
                                "posted_date": _fmt_posted_date(j.get("publication_date")),
                                "source": "remotive",
                            }
                        )
        except Exception:
            pass

    try:
        r2 = httpx.get("https://www.arbeitnow.com/api/job-board-api", timeout=4.5)
        if r2.status_code == 200:
            tokens = {t.lower() for kw in keywords for t in kw.split() if len(t) > 2}
            for j in r2.json().get("data", []):
                u = j.get("url", "")
                blob = f"{j.get('title', '')} {j.get('description', '')}".lower()
                if u and u not in seen_urls and any(t in blob for t in tokens):
                    seen_urls.add(u)
                    out.append(
                        {
                            "title": j.get("title", ""),
                            "company": j.get("company_name", "Company"),
                            "location": j.get("location") or "Remote",
                            "job_url": u,
                            "description": _clean_html(j.get("description", ""))[:5000],
                            "posted_date": _fmt_posted_date(j.get("created_at")),
                            "source": "arbeitnow",
                        }
                    )
                    if len(out) >= 10:
                        break
    except Exception:
        pass
    return out


def _score_and_queue_job(user, resume: dict, full_name: str, job: dict, min_score: int) -> dict | None:
    if not job.get("job_url") or not job.get("description"):
        return None

    dup_url = (
        supabase.table("jobs")
        .select("id")
        .eq("user_id", user.id)
        .eq("job_url", job["job_url"])
        .execute()
    )
    if dup_url.data:
        return None

    dup_role = (
        supabase.table("jobs")
        .select("id")
        .eq("user_id", user.id)
        .ilike("company", job["company"].strip())
        .ilike("title", job["title"].strip())
        .execute()
    )
    if dup_role.data:
        return None

    prompt = f"""
    Evaluate candidate fit for {job['title']} at {job['company']} using Clinical SAS & Biometrics ATS criteria (weight Base SAS, SAS Enterprise Guide, Altair Analytics Workbench, PROC SQL, SAS Macros, CDISC SDTM/ADaM, and TLF generation/validation heavily). The candidate is based in India and is open to Indian hubs, overseas/global remote roles, and international relocation (including visa-sponsored roles)—do not lower match_score due to country or location. Return ONLY valid JSON:
    {{
      "match_score": <integer 0-100>,
      "hire_chance": "High | Medium | Low",
      "overall_summary": "2-sentence plain-English overview of the role responsibilities, remote/relocation or visa sponsorship notes, and core SAS/data stack required.",
  "custom_referral_message": "3-sentence personalized referral outreach message from the candidate (Clinical SAS Programmer skilled in Base SAS, SAS Enterprise Guide, PROC SQL, Macros, CDISC SDTM/ADaM, open to remote & relocation) tailored specifically to this job title, company, and required skills.",
  "linkedin_connect_note": "Under-270-character LinkedIn connection request note referencing this exact role and Clinical SAS background.",
      "chance_reason": "1-2 sentences on shortlisting odds for this candidate",
      "matched_skills": ["..."],
      "missing_skills": ["..."],
      "resume_edits": ["Actionable resume tip 1", "Actionable resume tip 2"],
      "tailored_summary": "3-sentence ATS summary aligned to this role"
    }}
    RESUME: {resume.get("raw_text", "")[:3500]}
    JOB: {job["description"][:3500]}
    """
    fit = gemini_json(prompt)
    score = int(fit.get("match_score", 0))
    posted_date = job.get("posted_date") or "Open Posting"
    overall_summary = fit.get("overall_summary") or fit.get("tailored_summary") or ""

    if score < min_score:
        return {
            "skipped_low_score": True,
            "title": job["title"],
            "company": job["company"],
            "location": job.get("location", "Remote"),
            "job_url": job.get("job_url", ""),
            "description": job.get("description", ""),
            "source": job.get("source", "ats"),
            "posted_date": posted_date,
            "overall_summary": overall_summary,
            "score": score,
            "hire_chance": fit.get("hire_chance", "Low"),
            "chance_reason": fit.get("chance_reason", ""),
        }

    pdf_bytes = build_tailored_pdf(
        full_name=full_name,
        email=user.email,
        job_title=job["title"],
        company=job["company"],
        tailored_summary=fit.get("tailored_summary", ""),
        matched_skills=fit.get("matched_skills") or [],
        base_resume_text=resume.get("raw_text", ""),
    )
    tailored_path = f"{user.id}/tailored/{uuid.uuid4().hex[:12]}.pdf"
    supabase.storage.from_("resumes").upload(
        tailored_path, pdf_bytes, {"content-type": "application/pdf", "upsert": "true"}
    )

    job_insert = {
        "user_id": user.id,
        "title": job["title"],
        "company": job["company"],
        "location": f"{job.get('location') or 'Global'} • {_tag_work_arrangement(job.get('location', ''), job.get('description', ''))}",
        "job_url": job["job_url"],
        "description": job["description"],
        "source": job.get("source") or "ats",
        "posted_date": posted_date,
    }
    job_row = supabase.table("jobs").insert(job_insert).execute().data[0]
    app_row = (
        supabase.table("applications")
        .insert(
            {
                "user_id": user.id,
                "job_id": job_row["id"],
                "resume_id": resume["id"],
                "status": "pending_approval",
                "match_score": score,
                "hire_chance": fit.get("hire_chance"),
                "chance_reason": fit.get("chance_reason"),
                "resume_edits": fit.get("resume_edits") or [],
                "gap_analysis": fit,
                "tailored_resume_path": tailored_path,
            }
        )
        .execute()
        .data[0]
    )

    supabase.table("notifications").insert(
        {
            "user_id": user.id,
            "application_id": app_row["id"],
            "company_name": job["company"],
            "job_title": job["title"],
            "match_score": score,
            "hire_chance": fit.get("hire_chance"),
            "chance_reason": fit.get("chance_reason"),
            "posted_date": posted_date,
            "overall_summary": overall_summary,
            "source_portal": job.get("source") or "ats",
            "resume_edits": fit.get("resume_edits") or [],
            "referral_leads": [
                {
                    "role": f"Recruiter at {job['company']}",
                    "linkedin_search": f"https://www.linkedin.com/search/results/people/?keywords={quote(job['company'] + ' recruiter')}",
                }
            ],
        }
    ).execute()

    send_approval_email(
        to_email=user.email,
        app_id=app_row["id"],
        job_title=job["title"],
        company=job["company"],
        score=score,
        summary=overall_summary,
        posted_date=posted_date,
        hire_chance=fit.get("hire_chance") or "Medium",
        resume_edits=fit.get("resume_edits") or [],
        source_portal=job.get("source") or "ATS",
        job_url=job["job_url"],
    )

    return {
        "title": job["title"],
        "company": job["company"],
        "score": score,
        "source": job["source"],
        "posted_date": posted_date,
        "overall_summary": overall_summary,
    }


@app.post("/api/jobs/discover")
async def discover_jobs_now(payload: dict = {}, user=Depends(get_current_user)):
    resume_res = (
        supabase.table("resumes")
        .select("*")
        .eq("user_id", user.id)
        .eq("is_primary", True)
        .limit(1)
        .execute()
    )
    if not resume_res.data:
        raise HTTPException(status_code=400, detail="Upload a primary resume under Resume & Profile first.")
    resume = resume_res.data[0]

    prof_res = supabase.table("profiles").select("*").eq("id", user.id).maybe_single().execute()
    prof = prof_res.data or {}
    full_name = prof.get("full_name") or user.email
    min_score = int(prof.get("min_notify_score") or 60)

    custom_companies = [c.strip() for c in (payload.get("companies") or "").split(",") if c.strip()]
    targets = custom_companies or prof.get("target_companies") or DEFAULT_CRO_COMPANIES

    custom_kw = (payload.get("role_keyword") or "").strip()
    keywords = [custom_kw] if custom_kw else (prof.get("saved_keywords") or DEFAULT_SAS_KEYWORDS)

    # 1. Run all board probes concurrently (completes in ~4-5 seconds)
    tasks = []
    with ThreadPoolExecutor(max_workers=14) as pool:
        for comp in targets:
            slug = re.sub(r"[^a-z0-9]", "", comp.lower())
            tasks.append(pool.submit(_fetch_greenhouse_board, slug, comp))
            tasks.append(pool.submit(_fetch_lever_board, slug, comp))
            tasks.append(pool.submit(_fetch_ashby_board, slug, comp))
            tasks.append(pool.submit(_fetch_smartrecruiters_board, slug, comp))
            tasks.append(pool.submit(_fetch_workday_board, slug, comp, keywords[0]))
        tasks.append(pool.submit(_fetch_public_role_feeds, keywords))

        raw_jobs = []
        sources_used = set()
        for fut in as_completed(tasks):
            try:
                items = fut.result() or []
                for it in items:
                    sources_used.add(it.get("source", "ats"))
                raw_jobs.extend(items)
            except Exception:
                continue

    # 2. Deduplicate before calling Gemini so we never waste time on existing jobs
    existing_rows = (
        supabase.table("jobs")
        .select("job_url, company, title")
        .eq("user_id", user.id)
        .execute()
        .data
        or []
    )
    seen_urls = {r.get("job_url") for r in existing_rows if r.get("job_url")}
    seen_pairs = {
        ( (r.get("company") or "").strip().lower(), (r.get("title") or "").strip().lower() )
        for r in existing_rows
    }

    unseen_jobs = []
    for j in raw_jobs:
        u = j.get("job_url")
        pair = (j.get("company", "").strip().lower(), j.get("title", "").strip().lower())
        if not u or u in seen_urls or pair in seen_pairs:
            continue
        seen_urls.add(u)
        seen_pairs.add(pair)
        unseen_jobs.append(j)

    unseen_jobs = [j for j in unseen_jobs if _is_preferred_location(j.get('location', ''))]

    kw_tokens = {t.lower() for kw in keywords for t in kw.split() if len(t) > 2}
    unseen_jobs.sort(
        key=lambda j: sum(1 for t in kw_tokens if t in f"{j.get('title', '')} {j.get('description', '')}".lower()),
        reverse=True,
    )

    # 3. Score top 6 unseen postings concurrently with Gemini
    created = []
    below_threshold = []
    with ThreadPoolExecutor(max_workers=4) as score_pool:
        score_futs = [
            score_pool.submit(_score_and_queue_job, user, resume, full_name, job, min_score)
            for job in unseen_jobs[:6]
        ]
        for fut in as_completed(score_futs):
            try:
                res_item = fut.result()
                if res_item and res_item.get("skipped_low_score"):
                    below_threshold.append(res_item)
                elif res_item:
                    created.append(res_item)
            except Exception:
                continue

    return {
        "scanned": len(raw_jobs),
        "matched": len(created),
        "below_threshold": len(below_threshold),
        "below_threshold_jobs": below_threshold,
        "min_score": min_score,
        "keywords_used": keywords,
        "sources": sorted(sources_used),
        "jobs": created,
    }


@app.post("/api/webhooks/job-email")
async def ingest_job_alert_email(payload: dict, x_webhook_secret: str | None = Header(default=None)):
    """Receives forwarded LinkedIn, Naukri, Indeed, or Shine alert emails via Cloudflare Email Routing."""
    verify_webhook_secret(x_webhook_secret)

    recipient = (payload.get("to") or "").strip().lower()
    subject = (payload.get("subject") or "Job Alert Email").strip()
    body_text = (payload.get("text") or payload.get("html") or "")[:7000]

    prof_q = supabase.table("profiles").select("*").ilike("email", recipient).limit(1).execute()
    if not prof_q.data:
        return {"status": "ignored", "reason": "No matching user profile"}

    prof = prof_q.data[0]
    uid = prof["id"]
    resume_q = supabase.table("resumes").select("*").eq("user_id", uid).eq("is_primary", True).limit(1).execute()
    if not resume_q.data:
        return {"status": "ignored", "reason": "No primary resume uploaded"}

    extracted = gemini_json(
        f"""Extract up to 3 job postings from this job alert email (LinkedIn, Naukri, Indeed, or Shine).
        Return ONLY valid JSON:
        {{"jobs": [{{"title": "...", "company": "...", "location": "...", "posted_date": "YYYY-MM-DD or Today", "job_url": "...", "description": "..."}}]}}
        Subject: {subject}
        Email Content: {body_text}"""
    )

    class _UserObj:
        def __init__(self, i, e):
            self.id = i
            self.email = e

    u_obj = _UserObj(uid, prof["email"])
    added = 0
    for j in (extracted.get("jobs") or [])[:3]:
        j["source"] = "email_alert"
        j["job_url"] = j.get("job_url") or f"https://email-alert.local/{uuid.uuid4().hex[:10]}"
        j["description"] = j.get("description") or subject
        res = _score_and_queue_job(u_obj, resume_q.data[0], prof.get("full_name") or prof["email"], j, min_score=0)
        if res and not res.get("skipped_low_score"):
            added += 1

    return {"status": "processed", "jobs_added": added}


# ==============================================================================
# REFERRAL MESSAGE GENERATOR, OUTREACH TRACKER & REPLY NOTIFICATION WEBHOOK
# ==============================================================================
import json
import os
import re
from datetime import datetime, timezone
import httpx
from pydantic import BaseModel

class CustomReferralRequest(BaseModel):
    company_name: str
    job_title: str
    job_summary: str = ""
    person_name: str = ""
    person_role: str = "Biometrics / Statistical Programming Team"


class ReferralOutreachLogRequest(BaseModel):
    user_id: str
    notification_id: str | None = None
    company_name: str
    job_title: str
    person_name: str
    person_role: str = ""
    linkedin_url: str = ""
    custom_message: str = ""
    status: str = "sent"  # "sent" or "replied"
    reply_snippet: str = ""


class InboundReplyWebhookPayload(BaseModel):
    sender: str = ""
    subject: str = ""
    body: str = ""
    text: str = ""
    html: str = ""


async def _send_referral_reply_email(user_id: str, company: str, job_title: str, person: str, snippet: str, suggested_followup: str):
    """Send an immediate high-priority email alert when a referrer or recruiter replies."""
    try:
        prof = supabase.table("profiles").select("email, full_name").eq("id", user_id).maybe_single().execute()
        to_email = (prof.data or {}).get("email")
        if not to_email:
            return
        api_key = os.getenv("RESEND_API_KEY_USER1") or os.getenv("RESEND_API_KEY")
        if not api_key:
            return
        html_body = f"""
        <div style="font-family:Arial,sans-serif;max-width:620px;margin:auto;border:1px solid #e2e8f0;border-radius:14px;padding:24px;">
          <span style="background:#dcfce7;color:#166534;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:bold;">
            REFERRAL REPLY RECEIVED
          </span>
          <h2 style="color:#0f172a;margin:12px 0 6px;">{person or 'A contact'} at {company} replied!</h2>
          <p style="color:#475569;font-size:14px;margin:0 0 16px;">Role: <strong>{job_title}</strong></p>
          <div style="background:#f8fafc;border-left:4px solid #10b981;padding:12px 14px;border-radius:8px;margin-bottom:16px;">
            <p style="margin:0;font-size:13px;color:#1e293b;"><strong>Message Snippet:</strong><br/>{snippet or 'Reply detected via email/LinkedIn notification.'}</p>
          </div>
          <div style="background:#eef2ff;border-left:4px solid #4f46e5;padding:12px 14px;border-radius:8px;">
            <p style="margin:0;font-size:13px;color:#1e1b4b;"><strong>Suggested AI Follow-Up Reply:</strong><br/>{suggested_followup}</p>
          </div>
        </div>
        """
        async with httpx.AsyncClient(timeout=15) as client:
            await client.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "from": "Career Agent Alerts <onboarding@resend.dev>",
                    "to": [to_email],
                    "subject": f"Referral Reply: {person or company} responded for {job_title}",
                    "html": html_body,
                },
            )
    except Exception as exc:
        print(f"[referral-reply-email] Warning: {exc}")


@app.post("/api/referrals/custom-message")
async def generate_custom_referral_message(req: CustomReferralRequest, user=Depends(get_current_user)):
    try:
        _prof = supabase.table("profiles").select("full_name").eq("id", user.id).maybe_single().execute().data or {}
    except Exception:
        _prof = {}
    sender_name = (_prof.get("full_name") or (user.email or "").split("@")[0] or "A Clinical SAS Programmer").strip()
    sender_first = sender_name.split(" ")[0]
    greeting = f"Hi {req.person_name.strip()}," if req.person_name.strip() else "Hi,"
    fallback_full = (
        f"{greeting} I came across the {req.job_title} opening at {req.company_name} and would love to be considered. "
        f"I have hands-on experience in Clinical SAS Programming (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, and CDISC SDTM/ADaM standards) "
        f"and am open to both remote work and relocation. Would you be open to referring me or sharing brief advice on the biometrics team? Thank you! — {sender_name}"
    )
    fallback_note = (
        f"{greeting} I'm a Clinical SAS Programmer (Base SAS, SAS EG, PROC SQL/Macros, CDISC SDTM/ADaM) interested in the "
        f"{req.job_title} role at {req.company_name}. Open to remote/relocation—would love to connect! — {sender_first}"
    )[:280]

    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return {"full_message": fallback_full, "connect_note": fallback_note}

    prompt = f"""
    Write two tailored referral outreach messages from {sender_name} (Clinical SAS Programmer skilled in Base SAS, SAS Enterprise Guide, Altair Analytics Workbench, PROC SQL, SAS Macros, CDISC SDTM/ADaM, and TLF validation; open to Indian hubs, global remote, and international relocation).
    Target Company: {req.company_name}
    Job Title: {req.job_title}
    Recipient Name: {req.person_name or 'Hiring Manager / Biometrics Peer'}
    Recipient Role: {req.person_role}
    Job Context: {req.job_summary}

    Return ONLY valid JSON:
    {{
      "full_message": "3-sentence warm, specific referral message referencing the role and SAS/CDISC alignment",
      "connect_note": "Strictly under 270 characters LinkedIn connection note"
    }}
    """
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={gemini_key}",
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            cleaned = re.sub(r"^```json\s*|\s*```$", "", raw.strip())
            parsed = json.loads(cleaned)
            return {
                "full_message": parsed.get("full_message") or fallback_full,
                "connect_note": (parsed.get("connect_note") or fallback_note)[:285],
            }
    except Exception:
        return {"full_message": fallback_full, "connect_note": fallback_note}


@app.post("/api/referrals/log")
async def log_referral_outreach(req: ReferralOutreachLogRequest, user=Depends(get_current_user)):
    now_iso = datetime.now(timezone.utc).isoformat()
    row_payload = {
        "user_id": user.id,
        "notification_id": req.notification_id,
        "company_name": req.company_name,
        "job_title": req.job_title,
        "person_name": req.person_name.strip() or "Referral Contact",
        "person_role": req.person_role.strip(),
        "linkedin_url": req.linkedin_url.strip(),
        "custom_message": req.custom_message.strip(),
        "status": req.status,
        "reply_snippet": req.reply_snippet.strip() or None,
        "replied_at": now_iso if req.status == "replied" else None,
    }
    try:
        supabase.table("referral_outreach").insert(row_payload).execute()
    except Exception as exc:
        print(f"[referral_outreach] Table insert note: {exc}")

    if req.notification_id:
        try:
            n_res = supabase.table("notifications").select("raw_payload").eq("id", req.notification_id).eq("user_id", user.id).maybe_single().execute()
            payload = (n_res.data or {}).get("raw_payload") or {}
            refs = payload.get("tracked_referrals") or []
            updated = False
            for item in refs:
                if item.get("person_name", "").lower() == row_payload["person_name"].lower():
                    item["status"] = req.status
                    item["reply_snippet"] = req.reply_snippet
                    item["updated_at"] = now_iso
                    updated = True
                    break
            if not updated:
                refs.append({
                    "person_name": row_payload["person_name"],
                    "person_role": row_payload["person_role"],
                    "status": req.status,
                    "reply_snippet": req.reply_snippet,
                    "updated_at": now_iso,
                })
            payload["tracked_referrals"] = refs
            supabase.table("notifications").update({"raw_payload": payload}).eq("id", req.notification_id).eq("user_id", user.id).execute()
        except Exception as exc:
            print(f"[notifications.raw_payload] Update warning: {exc}")

    if req.status == "replied":
        suggested_followup = (
            f"Thank you so much for getting back to me, {row_payload['person_name']}! "
            f"I've attached my Clinical SAS resume highlighting my Base SAS, SAS Enterprise Guide, and CDISC SDTM/ADaM experience. "
            f"Please let me know if you need any additional details for the {req.job_title} referral at {req.company_name}."
        )
        try:
            supabase.table("notifications").insert({
                "user_id": user.id,
                "company_name": req.company_name,
                "job_title": f"Referral Reply: {row_payload['person_name']} ({req.job_title})",
                "match_score": 100,
                "decision": "referral_reply",
                "is_read": False,
                "overall_summary": f"{row_payload['person_name']} replied regarding {req.job_title} at {req.company_name}. {req.reply_snippet or 'Open Referral Tracker to send your resume.'}",
                "raw_payload": {
                    "type": "referral_reply",
                    "person_name": row_payload["person_name"],
                    "reply_snippet": req.reply_snippet,
                    "suggested_followup": suggested_followup,
                },
            }).execute()
        except Exception as exc:
            print(f"[referral-reply-notif] Warning: {exc}")

        await _send_referral_reply_email(
            user.id,
            req.company_name,
            req.job_title,
            row_payload["person_name"],
            req.reply_snippet,
            suggested_followup,
        )

    return {"ok": True, "status": req.status}


@app.post("/api/webhooks/referral-reply")
async def webhook_referral_reply(payload: InboundReplyWebhookPayload, x_webhook_secret: str | None = Header(default=None)):
    verify_webhook_secret(x_webhook_secret)
    """Receives forwarded LinkedIn message alerts or recruiter email replies and notifies the user immediately."""
    raw_body = payload.body or payload.text or _clean_html(payload.html)
    content = f"From: {payload.sender}\nSubject: {payload.subject}\nBody: {raw_body}"
    gemini_key = os.getenv("GEMINI_API_KEY")

    extracted = {
        "is_reply": True,
        "person_name": payload.sender.split("<")[0].strip() or "LinkedIn / Email Contact",
        "company_name": "Target CRO",
        "job_title": "Clinical SAS Programmer",
        "reply_snippet": (raw_body or payload.subject)[:280],
    }

    if gemini_key:
        prompt = f"""
        Analyze this inbound email or LinkedIn message notification to see if a recruiter or employee replied to a job referral/application inquiry.
        Extract JSON ONLY:
        {{
          "is_reply": true or false,
          "person_name": "Sender's full name",
          "company_name": "Company name mentioned",
          "job_title": "Role title if mentioned else Clinical SAS Programmer",
          "reply_snippet": "1-2 sentence summary of their reply"
        }}
        Message:
        {content[:3000]}
        """
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={gemini_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = re.sub(r"^```json\s*|\s*```$", "", raw.strip())
                extracted.update(json.loads(cleaned))
        except Exception:
            pass

    if not extracted.get("is_reply", True):
        return {"ok": True, "ignored": True}

    prof_res = supabase.table("profiles").select("id").limit(1).execute()
    user_id = prof_res.data[0]["id"] if prof_res.data else None
    if not user_id:
        return {"ok": False, "error": "No user profile found"}

    await log_referral_outreach(
        ReferralOutreachLogRequest(
            user_id=user_id,
            company_name=extracted["company_name"],
            job_title=extracted["job_title"],
            person_name=extracted["person_name"],
            status="replied",
            reply_snippet=extracted["reply_snippet"],
        )
    )
    return {"ok": True, "notified": True, "extracted": extracted}


# ==============================================================================
# COMPANY INTELLIGENCE "ABOUT THE COMPANY" GENERATOR
# ==============================================================================
class CompanyAboutRequest(BaseModel):
    company_name: str
    domain: str = ""
    careers_url: str = ""
    notes: str = ""


def _fallback_company_about(company_name: str, domain: str = "", notes: str = "") -> str:
    clean_name = (company_name or "This organization").strip()
    clean_domain = (domain or "Clinical Research & Biometrics").strip()
    extra = f" Key focus areas noted: {notes.strip()}." if notes and notes.strip() else ""
    return (
        f"{clean_name} is an established {clean_domain} organization supporting global pharmaceutical, "
        f"biotechnology, and medical device clinical development programs. Its biometrics and clinical data "
        f"teams leverage Base SAS, SAS Enterprise Guide, and CDISC (SDTM/ADaM) standards for regulatory "
        f"submissions and statistical reporting.{extra}"
    )


async def _generate_company_about_text(
    company_name: str, domain: str = "", careers_url: str = "", notes: str = ""
) -> str:
    fallback = _fallback_company_about(company_name, domain, notes)
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return fallback

    prompt = (
        f"Write a concise, factual 3-sentence 'About the Company' overview for {company_name} "
        f"(Domain: {domain or 'Life Sciences / CRO'}, Careers URL: {careers_url or 'N/A'}, "
        f"Notes: {notes or 'None'}). Highlight its core therapeutic or clinical research services, "
        f"global footprint, and relevance to Clinical SAS Programming / Biometrics / CDISC teams. "
        f"Return plain text only (no markdown headings or bullet points)."
    )

    for model_id in ("gemini-3.5-flash-lite", "gemini-4-hydrogen"):
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={gemini_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                if resp.status_code == 200:
                    data = resp.json()
                    text = (
                        data.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [{}])[0]
                        .get("text", "")
                        .strip()
                    )
                    if text:
                        return text
        except Exception as exc:
            print(f"[company-about:{model_id}] fallback triggered: {exc}")

    return fallback


@app.post("/api/company/about")
async def generate_company_about_endpoint(req: CompanyAboutRequest, user=Depends(get_current_user)):
    about_text = await _generate_company_about_text(
        req.company_name, req.domain, req.careers_url, req.notes
    )
    return {
        "ok": True,
        "company_name": req.company_name,
        "about": about_text,
        "summary": about_text,
        "overview": about_text,
        "description": about_text,
    }
