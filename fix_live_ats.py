import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_file = root / "backend" / "main.py"
frontend_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(backend_file, backend_file.with_suffix(".py.bak3"))
shutil.copy2(frontend_file, frontend_file.with_suffix(".tsx.bak3"))

# --- 1. UPGRADE BACKEND DISCOVERY ENGINE ---
b_code = backend_file.read_text(encoding="utf-8")
marker = "# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---"
if marker in b_code:
    b_code = b_code.split(marker)[0].rstrip() + "\n"

backend_addition = '''

# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---

def _clean_html(raw: str) -> str:
    return re.sub(r"<[^>]+>", " ", raw or "").strip()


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
                    "source": "smartrecruiters",
                }
            )
        return out
    except Exception:
        return []


def _fetch_workday_board(slug: str, company_name: str, role_kw: str) -> list[dict]:
    """Probes public Workday CXS job boards (used by IQVIA, Parexel, Fortrea, Syneos, ICON, etc.)."""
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
                            "source": "workday",
                        }
                    )
                if results:
                    return results
            except Exception:
                continue
    return []


def _fetch_public_role_feeds(role_kw: str) -> list[dict]:
    """Zero-auth public job feeds (Remotive & Arbeitnow) matched by role keyword."""
    out = []
    try:
        r = httpx.get(f"https://remotive.com/api/remote-jobs?search={quote(role_kw)}", timeout=8)
        if r.status_code == 200:
            for j in r.json().get("jobs", [])[:6]:
                out.append(
                    {
                        "title": j.get("title", ""),
                        "company": j.get("company_name", "Remote Company"),
                        "location": j.get("candidate_required_location") or "Remote",
                        "job_url": j.get("url", ""),
                        "description": _clean_html(j.get("description", ""))[:5000],
                        "source": "remotive",
                    }
                )
    except Exception:
        pass

    try:
        r2 = httpx.get("https://www.arbeitnow.com/api/job-board-api", timeout=8)
        if r2.status_code == 200:
            tokens = [t for t in role_kw.lower().split() if len(t) > 2]
            for j in r2.json().get("data", []):
                blob = f"{j.get('title', '')} {j.get('description', '')}".lower()
                if any(t in blob for t in tokens):
                    out.append(
                        {
                            "title": j.get("title", ""),
                            "company": j.get("company_name", "Company"),
                            "location": j.get("location") or "Remote",
                            "job_url": j.get("url", ""),
                            "description": _clean_html(j.get("description", ""))[:5000],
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
      "chance_reason": "1-2 sentences on shortlisting odds",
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
    if score < min_score:
        return {"skipped_low_score": True, "title": job["title"], "company": job["company"], "score": score}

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

    job_row = supabase.table("jobs").insert({"user_id": user.id, **job}).execute().data[0]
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
            "resume_edits": fit.get("resume_edits") or [],
            "referral_leads": [
                {
                    "role": f"Recruiter at {job['company']}",
                    "linkedin_search": f"https://www.linkedin.com/search/results/people/?keywords={quote(job['company'] + ' recruiter')}",
                }
            ],
        }
    ).execute()

    return {"title": job["title"], "company": job["company"], "score": score, "source": job["source"]}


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
    targets = custom_companies or prof.get("target_companies") or ["IQVIA", "Parexel", "Fortrea", "Veeva"]
    role_kw = (payload.get("role_keyword") or "Clinical SAS Programmer").strip()

    raw_jobs = []
    sources_used = set()
    for comp in targets[:4]:
        slug = re.sub(r"[^a-z0-9]", "", comp.lower())
        for fn in (_fetch_greenhouse_board, _fetch_lever_board, _fetch_ashby_board, _fetch_smartrecruiters_board):
            found = fn(slug, comp)
            if found:
                sources_used.add(found[0]["source"])
                raw_jobs.extend(found)
        wd_found = _fetch_workday_board(slug, comp, role_kw)
        if wd_found:
            sources_used.add("workday")
            raw_jobs.extend(wd_found)

    feed_jobs = _fetch_public_role_feeds(role_kw)
    for fj in feed_jobs:
        sources_used.add(fj["source"])
    raw_jobs.extend(feed_jobs)

    # Rank postings by keyword relevance to role_kw before scoring with Gemini
    kw_tokens = [t for t in role_kw.lower().split() if len(t) > 2]
    raw_jobs.sort(
        key=lambda j: sum(1 for t in kw_tokens if t in f"{j.get('title', '')} {j.get('description', '')}".lower()),
        reverse=True,
    )

    created = []
    below_threshold = []
    errors = []
    for job in raw_jobs[:8]:
        try:
            res_item = _score_and_queue_job(user, resume, full_name, job, min_score)
            if res_item and res_item.get("skipped_low_score"):
                below_threshold.append(res_item)
            elif res_item:
                created.append(res_item)
        except Exception as e:
            errors.append(str(e)[:120])

    return {
        "scanned": len(raw_jobs),
        "matched": len(created),
        "below_threshold": len(below_threshold),
        "min_score": min_score,
        "sources": sorted(sources_used),
        "jobs": created,
        "errors": errors[:2],
    }


@app.post("/api/jobs/clip")
async def clip_external_job(payload: dict, user=Depends(get_current_user)):
    resume_res = (
        supabase.table("resumes")
        .select("*")
        .eq("user_id", user.id)
        .eq("is_primary", True)
        .limit(1)
        .execute()
    )
    if not resume_res.data:
        raise HTTPException(status_code=400, detail="Upload a primary resume in Career Agent first.")
    resume = resume_res.data[0]

    prof_res = supabase.table("profiles").select("*").eq("id", user.id).maybe_single().execute()
    full_name = (prof_res.data or {}).get("full_name") or user.email

    raw_title = (payload.get("title") or "Clipped Job Opening").strip()[:140]
    page_text = (payload.get("description") or "").strip()[:5500]
    job_url = (payload.get("job_url") or f"https://clipped.local/{uuid.uuid4().hex[:8]}").strip()

    extract_prompt = f"""
    Extract the job title, company name, and location from this clipped job webpage. Return ONLY JSON:
    {{"title": "...", "company": "...", "location": "..."}}
    Page Title: {raw_title}
    URL: {job_url}
    Text: {page_text[:2000]}
    """
    meta = gemini_json(extract_prompt)
    job = {
        "title": meta.get("title") or raw_title,
        "company": meta.get("company") or "Target Company",
        "location": meta.get("location") or "India / Remote",
        "job_url": job_url,
        "description": page_text or raw_title,
        "source": "browser_clipper",
    }
    queued = _score_and_queue_job(user, resume, full_name, job, min_score=0)
    return {"status": "clipped", "job": queued or job}


@app.post("/api/applications/run-auto-apply")
async def trigger_auto_apply_queue(user=Depends(get_current_user)):
    approved = (
        supabase.table("applications")
        .select("*, jobs(*)")
        .eq("user_id", user.id)
        .eq("status", "approved")
        .execute()
        .data
        or []
    )
    if not approved:
        return {"processed": 0, "message": "No cards in Auto-Apply Queued right now."}

    count = 0
    for item in approved:
        job = item.get("jobs") or {}
        supabase.table("applications").update({"status": "manual_applying"}).eq("id", item["id"]).execute()
        supabase.table("notifications").insert(
            {
                "user_id": user.id,
                "application_id": item["id"],
                "company_name": job.get("company", "Company"),
                "job_title": job.get("title", "Role"),
                "match_score": item.get("match_score"),
                "hire_chance": "Quick-Apply Ready",
                "chance_reason": "Tailored PDF & form answers prepared. Open Quick-Apply Helper on your Board to finish submission.",
            }
        ).execute()
        count += 1

    return {
        "processed": count,
        "message": f"Prepared {count} queued job(s) with Tailored PDFs in Manual Applying / Quick-Apply Helper.",
    }
'''

b_code = b_code + backend_addition
backend_file.write_text(b_code, encoding="utf-8")

# --- 2. ADD INLINE SCAN STATUS & RESULTS INSIDE THE ATS CARD IN FRONTEND ---
f_code = frontend_file.read_text(encoding="utf-8")

if "atsScanResult" not in f_code:
    f_code = f_code.replace(
        "  const [runningAutoQueue, setRunningAutoQueue] = useState(false);",
        "  const [runningAutoQueue, setRunningAutoQueue] = useState(false);\n  const [atsScanResult, setAtsScanResult] = useState<any>(null);"
    )

    f_code = f_code.replace(
        "    setDiscoveringJobs(true);\n    setBanner(null);",
        "    setDiscoveringJobs(true);\n    setAtsScanResult(null);\n    setBanner(null);"
    )

    f_code = f_code.replace(
        "      const data = await res.json();\n      if (!res.ok) throw new Error(data.detail || 'Job portal scan failed');\n      if (user) await loadAllData(user.id);",
        "      const data = await res.json();\n      if (!res.ok) throw new Error(data.detail || 'Job portal scan failed');\n      setAtsScanResult(data);\n      if (user) await loadAllData(user.id);"
    )

    f_code = f_code.replace(
        "      if (data.matched > 0) setActiveTab('notifications');",
        "      // Keep user on Connected Apps briefly so they can see the scan breakdown"
    )

    old_ats_card = """                    {
                      name: 'Greenhouse, Lever & SmartRecruiters',
                      status: 'Direct API Auto-Sync',
                      badge: 'bg-emerald-100 text-emerald-800',
                      desc: 'Automatically scans company career boards, scores matches, and builds Tailored PDFs.',
                      actionLabel: 'Scan Live ATS Boards Now',
                      onClick: handleRunJobDiscovery,
                    },"""

    new_ats_card = """                    {
                      name: 'Workday, Greenhouse, Lever & Ashby',
                      status: 'Direct API Auto-Sync',
                      badge: 'bg-emerald-100 text-emerald-800',
                      desc: 'Scans live Workday, Greenhouse, Lever, Ashby, SmartRecruiters & public feeds for your role keyword.',
                      actionLabel: discoveringJobs ? 'Scanning Live ATS Boards...' : 'Scan Live ATS Boards Now',
                      onClick: handleRunJobDiscovery,
                    },"""

    f_code = f_code.replace(old_ats_card, new_ats_card)

    old_btn_block = """                      {item.onClick ? (
                        <button
                          onClick={item.onClick}
                          className="w-full py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700"
                        >
                          {item.actionLabel}
                        </button>
                      ) : ("""

    new_btn_block = """                      {item.onClick ? (
                        <div className="space-y-2">
                          <button
                            onClick={item.onClick}
                            disabled={discoveringJobs}
                            className="w-full py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700 disabled:opacity-50"
                          >
                            {item.actionLabel}
                          </button>
                          {atsScanResult && (
                            <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs space-y-1.5">
                              <p className="font-bold text-slate-900">
                                Scanned {atsScanResult.scanned} posting(s) • Matched {atsScanResult.matched}
                              </p>
                              <p className="text-slate-600">
                                Active feeds: {(atsScanResult.sources || []).join(', ') || 'Probed company slugs'}
                              </p>
                              {atsScanResult.below_threshold > 0 && (
                                <p className="text-amber-700">
                                  {atsScanResult.below_threshold} job(s) scored below your {atsScanResult.min_score}% alert threshold.
                                </p>
                              )}
                              {atsScanResult.errors?.length > 0 && (
                                <p className="text-rose-600">Note: {atsScanResult.errors[0]}</p>
                              )}
                              {atsScanResult.matched > 0 && (
                                <button
                                  type="button"
                                  onClick={() => setActiveTab('notifications')}
                                  className="mt-1 w-full py-1.5 rounded-lg bg-emerald-600 text-white font-bold"
                                >
                                  Review {atsScanResult.matched} New Alert(s) →
                                </button>
                              )}
                            </div>
                          )}
                        </div>
                      ) : ("""

    f_code = f_code.replace(old_btn_block, new_btn_block)
    frontend_file.write_text(f_code, encoding="utf-8")

print("SUCCESS: Workday + ATS + Public Job Feeds & Inline Results installed!")
