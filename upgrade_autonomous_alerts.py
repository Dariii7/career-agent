import re
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_file = root / "backend" / "main.py"
discover_file = root / "backend" / "discover_jobs.py"
frontend_file = root / "frontend" / "app" / "page.tsx"
workflow_dir = root / ".github" / "workflows"
workflow_dir.mkdir(parents=True, exist_ok=True)

# --- 1. UPGRADE BACKEND/MAIN.PY ---
b_code = backend_file.read_text(encoding="utf-8")

# Upgrade send_approval_email to include Posted Date, Overall Summary, Source & Resume Edits
old_email_fn_pattern = re.compile(
    r"def send_approval_email\(.*?\n    except Exception:\n        pass",
    re.DOTALL,
)

new_email_fn = '''def send_approval_email(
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
    edits_html = "".join(f"<li>{e}</li>" for e in (resume_edits or [])[:3]) or "<li>Resume aligns well with core requirements.</li>"
    view_link = f'<a href="{job_url}" style="color:#4f46e5;font-weight:bold;">Open Original Posting &rarr;</a>' if job_url else ""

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
          Skip Role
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
        pass'''

b_code = old_email_fn_pattern.sub(new_email_fn, b_code, count=1)

# Replace discovery section with date-aware, summary-generating, multi-keyword engine + email webhook
marker = "# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---"
if marker in b_code:
    b_code = b_code.split(marker)[0].rstrip() + "\n"

discovery_module = '''

# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---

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
        r = httpx.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true", timeout=8)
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
            for j in r.json().get("jobs", [])[:15]
        ]
    except Exception:
        return []


def _fetch_lever_board(slug: str, company_name: str) -> list[dict]:
    try:
        r = httpx.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=8)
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
            for j in r.json()[:15]
        ]
    except Exception:
        return []


def _fetch_ashby_board(slug: str, company_name: str) -> list[dict]:
    try:
        r = httpx.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=8)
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
            for j in r.json().get("jobs", [])[:15]
        ]
    except Exception:
        return []


def _fetch_smartrecruiters_board(slug: str, company_name: str) -> list[dict]:
    try:
        url = f"https://api.smartrecruiters.com/v1/companies/{slug}/postings"
        r = httpx.get(url, timeout=8)
        if r.status_code != 200:
            return []
        out = []
        for j in r.json().get("content", [])[:6]:
            pid = j.get("id")
            if not pid:
                continue
            detail = httpx.get(f"{url}/{pid}", timeout=6).json()
            secs = (detail.get("jobAd") or {}).get("sections") or {}
            desc = "\\n".join(_clean_html((secs.get(k) or {}).get("text", "")) for k in ("jobDescription", "qualifications"))
            out.append(
                {
                    "title": j.get("name", ""),
                    "company": company_name,
                    "location": ((j.get("location") or {}).get("city") or "Remote"),
                    "job_url": f"https://jobs.smartrecruiters.com/{slug}/{pid}",
                    "description": desc[:5000],
                    "posted_date": _fmt_posted_date(j.get("releasedDate")),
                    "source": "smartrecruiters",
                }
            )
        return out
    except Exception:
        return []


def _fetch_workday_board(slug: str, company_name: str, role_kw: str) -> list[dict]:
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    payload = {"appliedFacets": {}, "limit": 8, "offset": 0, "searchText": role_kw}
    sites = ["External", "Careers", company_name, "Global"]
    for wd in ("wd1", "wd5", "wd3"):
        for site in sites:
            base = f"https://{slug}.{wd}.myworkdayjobs.com"
            api_url = f"{base}/wday/cxs/{slug}/{site}/jobs"
            try:
                r = httpx.post(api_url, json=payload, headers=headers, timeout=5)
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
                            d_res = httpx.get(f"{base}/wday/cxs/{slug}/{site}{ext}", timeout=5)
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
    for kw in keywords[:3]:
        try:
            r = httpx.get(f"https://remotive.com/api/remote-jobs?search={quote(kw)}", timeout=8)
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
        r2 = httpx.get("https://www.arbeitnow.com/api/job-board-api", timeout=8)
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
                    if len(out) >= 12:
                        break
    except Exception:
        pass
    return out


def _score_and_queue_job(user, resume: dict, full_name: str, job: dict, min_score: int) -> dict | None:
    if not job.get("job_url") or not job.get("description"):
        return None
    dup = (
        supabase.table("jobs")
        .select("id")
        .eq("user_id", user.id)
        .eq("job_url", job["job_url"])
        .execute()
    )
    if dup.data:
        return None

    prompt = f"""
    Evaluate candidate fit for {job['title']} at {job['company']}. Return ONLY valid JSON:
    {{
      "match_score": <integer 0-100>,
      "hire_chance": "High | Medium | Low",
      "overall_summary": "2-sentence plain-English overview of the role responsibilities, location/shift, and core SAS/data stack required.",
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
        "location": job.get("location") or "Remote",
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

    # Immediate Email Job Alert via Resend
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

    raw_jobs = []
    sources_used = set()
    for comp in targets[:5]:
        slug = re.sub(r"[^a-z0-9]", "", comp.lower())
        for fn in (_fetch_greenhouse_board, _fetch_lever_board, _fetch_ashby_board, _fetch_smartrecruiters_board):
            found = fn(slug, comp)
            if found:
                sources_used.add(found[0]["source"])
                raw_jobs.extend(found)
        for kw in keywords[:2]:
            wd_found = _fetch_workday_board(slug, comp, kw)
            if wd_found:
                sources_used.add("workday")
                raw_jobs.extend(wd_found)

    feed_jobs = _fetch_public_role_feeds(keywords)
    for fj in feed_jobs:
        sources_used.add(fj["source"])
    raw_jobs.extend(feed_jobs)

    kw_tokens = {t.lower() for kw in keywords for t in kw.split() if len(t) > 2}
    raw_jobs.sort(
        key=lambda j: sum(1 for t in kw_tokens if t in f"{j.get('title', '')} {j.get('description', '')}".lower()),
        reverse=True,
    )

    created = []
    below_threshold = []
    for job in raw_jobs[:10]:
        try:
            res_item = _score_and_queue_job(user, resume, full_name, job, min_score)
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
    expected = os.getenv("WEBHOOK_SECRET", "")
    if expected and x_webhook_secret != expected:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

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
'''

b_code = b_code + discovery_module
backend_file.write_text(b_code, encoding="utf-8")

# --- 2. UPGRADE FRONTEND/APP/PAGE.TSX FOR FLEXIBLE JOB ALERTS UI ---
f_code = frontend_file.read_text(encoding="utf-8")

old_notif_iface = """interface NotificationItem {
  id: string;
  application_id: string | null;
  company_name: string;
  job_title: string;
  match_score: number | null;
  hire_chance: string | null;
  chance_reason: string | null;
  resume_edits: string[] | null;
  referral_leads: Array<{ name?: string; role?: string; linkedin_search?: string }> | null;
  is_read: boolean;
  decision: string;
  created_at: string;
}"""

new_notif_iface = """interface NotificationItem {
  id: string;
  application_id: string | null;
  company_name: string;
  job_title: string;
  match_score: number | null;
  hire_chance: string | null;
  chance_reason: string | null;
  posted_date?: string | null;
  overall_summary?: string | null;
  source_portal?: string | null;
  resume_edits: string[] | null;
  referral_leads: Array<{ name?: string; role?: string; linkedin_search?: string }> | null;
  is_read: boolean;
  decision: string;
  created_at: string;
}"""

f_code = f_code.replace(old_notif_iface, new_notif_iface)

if "alertFilterMode" not in f_code:
    f_code = f_code.replace(
        "  const [atsScanResult, setAtsScanResult] = useState<any>(null);",
        "  const [atsScanResult, setAtsScanResult] = useState<any>(null);\n  const [alertFilterMode, setAlertFilterMode] = useState<'all' | 'pending' | 'fresh' | 'past' | 'high'>('all');\n  const [alertSourceFilter, setAlertSourceFilter] = useState<string>('all');\n  const [alertSearchQuery, setAlertSearchQuery] = useState<string>('');\n  const [alertLayout, setAlertLayout] = useState<'cards' | 'compact'>('cards');"
    )

# Update handleRunJobDiscovery so empty role_keyword uses all saved SAS keywords
f_code = f_code.replace(
    "role_keyword: portalSearchRole,",
    "role_keyword: discoverCompanies ? portalSearchRole : '',"
)

# Replace TAB 1 JSX with the Flexible Job Alerts UI
tab1_start = "          {/* TAB 1: LIVE JOB ALERTS & DECISION CENTER */}"
tab1_end = "          {/* TAB 2: KANBAN APPLICATION BOARD */}"

new_tab1_jsx = '''          {/* TAB 1: LIVE JOB ALERTS & DECISION CENTER */}
          {activeTab === 'notifications' && (() => {
            const filteredNotifications = notifications.filter((n) => {
              const postedLower = (n.posted_date || '').toLowerCase();
              const isPast = postedLower.includes('past') || postedLower.includes('open');
              if (alertFilterMode === 'pending' && n.decision !== 'pending') return false;
              if (alertFilterMode === 'fresh' && isPast) return false;
              if (alertFilterMode === 'past' && !isPast) return false;
              if (alertFilterMode === 'high' && (n.match_score ?? 0) < 80) return false;
              if (alertSourceFilter !== 'all' && (n.source_portal || 'ats').toLowerCase() !== alertSourceFilter) {
                return false;
              }
              if (alertSearchQuery.trim()) {
                const q = alertSearchQuery.toLowerCase();
                const blob = `${n.job_title} ${n.company_name} ${n.overall_summary || ''}`.toLowerCase();
                if (!blob.includes(q)) return false;
              }
              return true;
            });

            return (
              <section aria-labelledby="alerts-heading" className="space-y-4">
                <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
                  <div>
                    <h2 id="alerts-heading" className="text-xl font-bold text-slate-900">
                      Job Alerts &amp; Autonomous SAS Feed
                    </h2>
                    <p className="text-sm text-slate-600">
                      Immediate alerts (in-app + email) with posted date, overall role summary, match score, and 1-tap Auto/Manual decision controls.
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={handleRunJobDiscovery}
                      disabled={discoveringJobs}
                      className="px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 min-h-[44px]"
                    >
                      {discoveringJobs ? 'Scanning SAS & CRO Roles...' : 'Scan All SAS Keywords Now'}
                    </button>
                    <button
                      onClick={() => setActiveTab('analyze')}
                      className="px-4 py-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 text-sm font-semibold hover:bg-slate-100 min-h-[44px]"
                    >
                      + Paste Custom JD
                    </button>
                  </div>
                </div>

                {/* Flexible UI Controls: Filter Pills, Source Filter, Search & Layout Switcher */}
                <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap gap-1.5">
                      {(
                        [
                          { id: 'all', label: `All (${notifications.length})` },
                          { id: 'pending', label: `Needs Decision (${notifications.filter((n) => n.decision === 'pending').length})` },
                          { id: 'fresh', label: 'New / Dated Posts' },
                          { id: 'past', label: 'Past Open Posts' },
                          { id: 'high', label: '80%+ Strong Match' },
                        ] as const
                      ).map((pill) => (
                        <button
                          key={pill.id}
                          type="button"
                          onClick={() => setAlertFilterMode(pill.id)}
                          className={`px-3 py-1.5 rounded-full text-xs font-bold transition ${
                            alertFilterMode === pill.id
                              ? 'bg-indigo-600 text-white'
                              : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                          }`}
                        >
                          {pill.label}
                        </button>
                      ))}
                    </div>

                    <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl">
                      <button
                        type="button"
                        onClick={() => setAlertLayout('cards')}
                        className={`px-3 py-1 rounded-lg text-xs font-bold ${
                          alertLayout === 'cards' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
                        }`}
                      >
                        Detailed Cards
                      </button>
                      <button
                        type="button"
                        onClick={() => setAlertLayout('compact')}
                        className={`px-3 py-1 rounded-lg text-xs font-bold ${
                          alertLayout === 'compact' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
                        }`}
                      >
                        Compact View
                      </button>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                    <input
                      value={alertSearchQuery}
                      onChange={(e) => setAlertSearchQuery(e.target.value)}
                      placeholder="Filter alerts by SAS skill, title, or company..."
                      className="sm:col-span-2 rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                    />
                    <select
                      value={alertSourceFilter}
                      onChange={(e) => setAlertSourceFilter(e.target.value)}
                      aria-label="Filter by job source portal"
                      className="rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white"
                    >
                      <option value="all">All Portals &amp; Sources</option>
                      <option value="workday">Workday (CROs)</option>
                      <option value="email_alert">LinkedIn / Naukri / Indeed Email</option>
                      <option value="greenhouse">Greenhouse</option>
                      <option value="lever">Lever</option>
                      <option value="remotive">Remotive</option>
                      <option value="arbeitnow">Arbeitnow</option>
                    </select>
                  </div>
                </div>

                {filteredNotifications.length === 0 ? (
                  <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center space-y-3">
                    <p className="text-base font-semibold text-slate-800">No job alerts match this filter</p>
                    <p className="text-sm text-slate-600 max-w-md mx-auto">
                      Click <strong>Scan All SAS Keywords Now</strong> to pull new and past open roles across Workday, ATS boards, and public feeds, or reset your filters above.
                    </p>
                  </div>
                ) : alertLayout === 'compact' ? (
                  <div className="bg-white rounded-2xl border border-slate-200 divide-y divide-slate-100 shadow-sm">
                    {filteredNotifications.map((notif) => (
                      <div
                        key={notif.id}
                        className="p-4 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3"
                      >
                        <div className="space-y-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="font-bold text-sm text-slate-900">{notif.job_title}</span>
                            <span className="text-xs font-semibold text-slate-600">• {notif.company_name}</span>
                            <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-indigo-100 text-indigo-800">
                              {notif.match_score ?? 0}%
                            </span>
                            <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-slate-100 text-slate-700">
                              Posted: {notif.posted_date || new Date(notif.created_at).toLocaleDateString()}
                            </span>
                            {notif.source_portal && (
                              <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-sky-50 text-sky-700 uppercase">
                                {notif.source_portal}
                              </span>
                            )}
                          </div>
                          <p className="text-xs text-slate-600 line-clamp-2">
                            {notif.overall_summary || notif.chance_reason}
                          </p>
                        </div>
                        <div className="flex items-center gap-2 shrink-0">
                          <button
                            onClick={() => handleNotificationDecision(notif, 'auto')}
                            className="px-3 py-2 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700"
                          >
                            Auto Apply
                          </button>
                          <button
                            onClick={() => handleNotificationDecision(notif, 'manual')}
                            className="px-3 py-2 rounded-xl bg-slate-900 text-white text-xs font-bold hover:bg-slate-800"
                          >
                            Manual Apply
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    {filteredNotifications.map((notif) => (
                      <article
                        key={notif.id}
                        className={`bg-white rounded-2xl border p-5 shadow-sm flex flex-col justify-between gap-4 ${
                          notif.decision === 'pending'
                            ? 'border-indigo-300 ring-1 ring-indigo-100'
                            : 'border-slate-200'
                        }`}
                      >
                        <div className="space-y-3">
                          <div className="flex items-start justify-between gap-3">
                            <div>
                              <div className="flex flex-wrap items-center gap-1.5 mb-1">
                                <span className="px-2 py-0.5 rounded-md text-[11px] font-bold bg-slate-100 text-slate-700">
                                  Posted: {notif.posted_date || new Date(notif.created_at).toLocaleDateString()}
                                </span>
                                {notif.source_portal && (
                                  <span className="px-2 py-0.5 rounded-md text-[11px] font-bold bg-sky-50 text-sky-700 uppercase">
                                    {notif.source_portal}
                                  </span>
                                )}
                              </div>
                              <h3 className="text-lg font-bold text-slate-900">{notif.job_title}</h3>
                              <p className="text-sm font-medium text-slate-600">{notif.company_name}</p>
                            </div>
                            <div className="flex flex-col items-end gap-1 shrink-0">
                              <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-indigo-100 text-indigo-800">
                                {notif.match_score ?? 0}% Match
                              </span>
                              {notif.hire_chance && (
                                <span
                                  className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                                    notif.hire_chance === 'High'
                                      ? 'bg-emerald-100 text-emerald-800'
                                      : notif.hire_chance === 'Medium'
                                      ? 'bg-amber-100 text-amber-800'
                                      : 'bg-slate-100 text-slate-700'
                                  }`}
                                >
                                  {notif.hire_chance} Chance
                                </span>
                              )}
                            </div>
                          </div>

                          {/* Overall Role Summary */}
                          {notif.overall_summary && (
                            <div className="bg-indigo-50/60 border border-indigo-100 p-3 rounded-xl">
                              <p className="text-[11px] font-bold uppercase tracking-wide text-indigo-800 mb-0.5">
                                Overall Role Summary
                              </p>
                              <p className="text-sm text-slate-800">{notif.overall_summary}</p>
                            </div>
                          )}

                          {notif.chance_reason && (
                            <p className="text-xs text-slate-700 bg-slate-50 p-3 rounded-xl">
                              <strong>Fit Analysis:</strong> {notif.chance_reason}
                            </p>
                          )}

                          {Array.isArray(notif.resume_edits) && notif.resume_edits.length > 0 && (
                            <div>
                              <p className="text-xs font-bold uppercase tracking-wide text-slate-500 mb-1">
                                Resume Adjustments Recommended
                              </p>
                              <ul className="list-disc list-inside text-sm text-slate-700 space-y-1">
                                {notif.resume_edits.map((edit, idx) => (
                                  <li key={idx}>{edit}</li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {Array.isArray(notif.referral_leads) && notif.referral_leads.length > 0 && (
                            <div>
                              <p className="text-xs font-bold uppercase tracking-wide text-slate-500 mb-1.5">
                                Company Referral Leads
                              </p>
                              <div className="flex flex-wrap gap-2">
                                {notif.referral_leads.map((lead, idx) => (
                                  <a
                                    key={idx}
                                    href={
                                      lead.linkedin_search ||
                                      `https://www.linkedin.com/search/results/people/?keywords=${encodeURIComponent(
                                        notif.company_name
                                      )}`
                                    }
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="inline-flex items-center px-3 py-1.5 rounded-lg bg-sky-50 text-sky-800 text-xs font-semibold hover:bg-sky-100"
                                  >
                                    Find {lead.role || 'Referrer'} on LinkedIn ↗
                                  </a>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>

                        <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center gap-2">
                          <button
                            onClick={() => handleNotificationDecision(notif, 'auto')}
                            className="flex-1 min-w-[140px] px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 min-h-[44px]"
                          >
                            Apply Automatically
                          </button>
                          <button
                            onClick={() => handleNotificationDecision(notif, 'manual')}
                            className="flex-1 min-w-[140px] px-4 py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold hover:bg-slate-800 min-h-[44px]"
                          >
                            Apply Manually
                          </button>
                          {notif.decision !== 'pending' && (
                            <span className="w-full text-xs text-slate-500 font-medium">
                              Decision recorded: <strong className="uppercase">{notif.decision}</strong>
                            </span>
                          )}
                        </div>
                      </article>
                    ))}
                  </div>
                )}
              </section>
            );
          })()}

'''

if tab1_start in f_code and tab1_end in f_code:
    before = f_code.split(tab1_start)[0]
    after = f_code.split(tab1_end, 1)[1]
    f_code = before + new_tab1_jsx + tab1_end + after

frontend_file.write_text(f_code, encoding="utf-8")

# --- 3. UPDATE STANDALONE DISCOVER_JOBS.PY + GITHUB ACTIONS AUTONOMOUS CRON ---
discover_py = '''import os
from supabase import create_client
from dotenv import load_dotenv
from main import (
    DEFAULT_CRO_COMPANIES,
    DEFAULT_SAS_KEYWORDS,
    _fetch_ashby_board,
    _fetch_greenhouse_board,
    _fetch_lever_board,
    _fetch_public_role_feeds,
    _fetch_smartrecruiters_board,
    _fetch_workday_board,
    _score_and_queue_job,
)
import re

load_dotenv()
supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])


class _UserShim:
    def __init__(self, uid: str, email: str):
        self.id = uid
        self.email = email


def run_autonomous_scan():
    profiles = supabase.table("profiles").select("*").execute().data or []
    for prof in profiles:
        uid = prof["id"]
        email = prof.get("email", "")
        full_name = prof.get("full_name") or email
        min_score = int(prof.get("min_notify_score") or 65)
        targets = prof.get("target_companies") or DEFAULT_CRO_COMPANIES
        keywords = prof.get("saved_keywords") or DEFAULT_SAS_KEYWORDS

        res_q = supabase.table("resumes").select("*").eq("user_id", uid).eq("is_primary", True).limit(1).execute()
        if not res_q.data:
            continue
        resume = res_q.data[0]

        raw_jobs = []
        for comp in targets[:6]:
            slug = re.sub(r"[^a-z0-9]", "", comp.lower())
            for fn in (_fetch_greenhouse_board, _fetch_lever_board, _fetch_ashby_board, _fetch_smartrecruiters_board):
                raw_jobs.extend(fn(slug, comp))
            for kw in keywords[:3]:
                raw_jobs.extend(_fetch_workday_board(slug, comp, kw))

        raw_jobs.extend(_fetch_public_role_feeds(keywords))
        u_shim = _UserShim(uid, email)

        for job in raw_jobs[:15]:
            try:
                res = _score_and_queue_job(u_shim, resume, full_name, job, min_score)
                if res and not res.get("skipped_low_score"):
                    print(f"[{email}] Alert + Email sent: {job['title']} at {job['company']} ({res['score']}%)")
            except Exception as err:
                print(f"[{email}] Skipped {job.get('title')}: {err}")


if __name__ == "__main__":
    run_autonomous_scan()
'''
discover_file.write_text(discover_py, encoding="utf-8")

gha_yaml = '''name: Autonomous SAS Job Discovery & Email Alerts

on:
  schedule:
    - cron: "0 */2 * * *" # Runs automatically every 2 hours
  workflow_dispatch:

jobs:
  discover:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install dependencies
        working-directory: backend
        run: pip install -r requirements.txt
      - name: Run Multi-Portal SAS Job Discovery
        working-directory: backend
        env:
          SUPABASE_URL: ${{ secrets.SUPABASE_URL }}
          SUPABASE_SERVICE_ROLE_KEY: ${{ secrets.SUPABASE_SERVICE_ROLE_KEY }}
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
          RESEND_API_KEY_USER1: ${{ secrets.RESEND_API_KEY_USER1 }}
          RESEND_API_KEY_USER2: ${{ secrets.RESEND_API_KEY_USER2 }}
          USER2_EMAIL: ${{ secrets.USER2_EMAIL }}
          API_BASE_URL: ${{ secrets.API_BASE_URL }}
        run: python discover_jobs.py
'''
(workflow_dir / "auto_discover.yml").write_text(gha_yaml, encoding="utf-8")
print("SUCCESS: Autonomous SAS Keywords, Posted Date + Summary Alerts, Email Digest & Flexible UI installed!")
