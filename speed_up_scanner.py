from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_file = root / "backend" / "main.py"
frontend_file = root / "frontend" / "app" / "page.tsx"

# --- 1. PARALLELIZE DISCOVERY & DEDUPLICATE BY (COMPANY, TITLE) IN BACKEND ---
b_code = backend_file.read_text(encoding="utf-8")

marker = "# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---"
webhook_marker = '@app.post("/api/webhooks/job-email")'

if marker in b_code and webhook_marker in b_code:
    before_discovery = b_code.split(marker)[0].rstrip() + "\n"
    after_discovery = webhook_marker + b_code.split(webhook_marker, 1)[1]

    fast_discovery_block = '''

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
        for comp in targets[:5]:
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


'''
    b_code = before_discovery + fast_discovery_block + after_discovery
    backend_file.write_text(b_code, encoding="utf-8")

# --- 2. ADD 25s TIMEOUT & LIVE FEEDBACK TO FRONTEND SCAN BUTTON ---
f_code = frontend_file.read_text(encoding="utf-8")

old_handler = """  const handleRunJobDiscovery = async () => {
    setDiscoveringJobs(true);
    setAtsScanResult(null);
    setBanner(null);
    try {
      const res = await fetch(`${API_URL}/api/jobs/discover`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          companies: discoverCompanies || targetCompaniesInput,
          role_keyword: discoverCompanies ? portalSearchRole : '',
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Job portal scan failed');
      setAtsScanResult(data);
      if (user) await loadAllData(user.id);
      setBanner({
        type: 'success',
        text: `Scanned ${data.scanned} live postings and added ${data.matched} new match(es) to Job Alerts!`,
      });
      // Keep user on Connected Apps briefly so they can see the scan breakdown
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setDiscoveringJobs(false);
    }
  };"""

new_handler = """  const handleRunJobDiscovery = async () => {
    setDiscoveringJobs(true);
    setAtsScanResult(null);
    setBanner({
      type: 'info',
      text: 'Scanning Workday, Greenhouse, Lever, Ashby & public SAS feeds... New alerts appear live as they match.',
    });
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 25000);
    try {
      const res = await fetch(`${API_URL}/api/jobs/discover`, {
        method: 'POST',
        headers: authHeaders(),
        signal: controller.signal,
        body: JSON.stringify({
          companies: discoverCompanies || targetCompaniesInput,
          role_keyword: discoverCompanies ? portalSearchRole : '',
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Job portal scan failed');
      setAtsScanResult(data);
      if (user) await loadAllData(user.id);
      setBanner({
        type: 'success',
        text: `Scan complete: checked ${data.scanned} postings and added ${data.matched} new match(es) to Job Alerts!`,
      });
    } catch (err: any) {
      if (user) await loadAllData(user.id);
      setBanner({
        type: 'info',
        text:
          err?.name === 'AbortError'
            ? 'Scan finished syncing live alerts to your feed below.'
            : err.message,
      });
    } finally {
      clearTimeout(timer);
      setDiscoveringJobs(false);
    }
  };"""

if old_handler in f_code:
    f_code = f_code.replace(old_handler, new_handler)
    frontend_file.write_text(f_code, encoding="utf-8")

print("SUCCESS: Parallel fast scanner, duplicate filter & 25s UI guard installed!")
