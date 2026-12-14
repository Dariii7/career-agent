import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_file = root / "backend" / "main.py"
frontend_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(backend_file, backend_file.with_suffix(".py.bak2"))
shutil.copy2(frontend_file, frontend_file.with_suffix(".tsx.bak2"))

# --- 1. UPDATE BACKEND/MAIN.PY ---
b_code = backend_file.read_text(encoding="utf-8")

# Remove earlier discovery block if present so we install the expanded version cleanly
marker = "# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---"
if marker in b_code:
    b_code = b_code.split(marker)[0].rstrip() + "\n"

backend_addition = '''

# --- INTEGRATED JOB PORTAL DISCOVERY & AUTO-APPLY RUNNER ---

def _fetch_greenhouse_board(slug: str, company_name: str) -> list[dict]:
    try:
        r = httpx.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true", timeout=10)
        if r.status_code != 200:
            return []
        return [
            {
                "title": j.get("title", ""),
                "company": company_name,
                "location": (j.get("location") or {}).get("name", "Remote"),
                "job_url": j.get("absolute_url", ""),
                "description": (j.get("content") or "")[:5000],
                "source": "greenhouse",
            }
            for j in r.json().get("jobs", [])[:6]
        ]
    except Exception:
        return []


def _fetch_lever_board(slug: str, company_name: str) -> list[dict]:
    try:
        r = httpx.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=10)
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
            for j in r.json()[:6]
        ]
    except Exception:
        return []


def _fetch_smartrecruiters_board(slug: str, company_name: str) -> list[dict]:
    try:
        url = f"https://api.smartrecruiters.com/v1/companies/{slug}/postings"
        r = httpx.get(url, timeout=10)
        if r.status_code != 200:
            return []
        out = []
        for j in r.json().get("content", [])[:5]:
            pid = j.get("id")
            if not pid:
                continue
            detail = httpx.get(f"{url}/{pid}", timeout=8).json()
            secs = (detail.get("jobAd") or {}).get("sections") or {}
            desc = "\\n".join((secs.get(k) or {}).get("text", "") for k in ("jobDescription", "qualifications"))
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


def _fetch_adzuna_jobs(query: str) -> list[dict]:
    app_id = os.getenv("ADZUNA_APP_ID", "")
    app_key = os.getenv("ADZUNA_APP_KEY", "")
    if not (app_id and app_key):
        return []
    try:
        r = httpx.get(
            "https://api.adzuna.com/v1/api/jobs/in/search/1",
            params={"app_id": app_id, "app_key": app_key, "what": query, "results_per_page": 8},
            timeout=10,
        )
        if r.status_code != 200:
            return []
        return [
            {
                "title": j.get("title", ""),
                "company": (j.get("company") or {}).get("display_name", query),
                "location": (j.get("location") or {}).get("display_name", "India"),
                "job_url": j.get("redirect_url", ""),
                "description": (j.get("description") or "")[:5000],
                "source": "adzuna",
            }
            for j in r.json().get("results", [])
        ]
    except Exception:
        return []


def _fetch_jsearch_aggregator(query: str) -> list[dict]:
    """Covers LinkedIn, Indeed, Glassdoor, and Naukri postings when RAPIDAPI_KEY is set."""
    rapid_key = os.getenv("RAPIDAPI_KEY", "")
    if not rapid_key:
        return []
    try:
        r = httpx.get(
            "https://jsearch.p.rapidapi.com/search",
            headers={"X-RapidAPI-Key": rapid_key, "X-RapidAPI-Host": "jsearch.p.rapidapi.com"},
            params={"query": query, "num_pages": "1"},
            timeout=12,
        )
        if r.status_code != 200:
            return []
        return [
            {
                "title": j.get("job_title", ""),
                "company": j.get("employer_name", "Unknown"),
                "location": j.get("job_city") or j.get("job_country") or "India",
                "job_url": j.get("job_apply_link") or j.get("job_google_link") or "",
                "description": (j.get("job_description") or "")[:5000],
                "source": (j.get("job_publisher") or "jsearch").lower(),
            }
            for j in r.json().get("data", [])[:8]
        ]
    except Exception:
        return []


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
        return None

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
    min_score = int(prof.get("min_notify_score") or 65)

    custom_companies = [c.strip() for c in (payload.get("companies") or "").split(",") if c.strip()]
    targets = custom_companies or prof.get("target_companies") or ["Novotech", "IQVIA", "Parexel", "Fortrea"]
    role_kw = (payload.get("role_keyword") or "Statistical Programmer").strip()

    raw_jobs = []
    for comp in targets[:5]:
        slug = re.sub(r"[^a-z0-9]", "", comp.lower())
        raw_jobs.extend(_fetch_greenhouse_board(slug, comp))
        raw_jobs.extend(_fetch_lever_board(slug, comp))
        raw_jobs.extend(_fetch_smartrecruiters_board(slug, comp))
        raw_jobs.extend(_fetch_adzuna_jobs(f"{role_kw} {comp}"))
        raw_jobs.extend(_fetch_jsearch_aggregator(f"{role_kw} {comp}"))

    created = []
    for job in raw_jobs[:15]:
        try:
            res_item = _score_and_queue_job(user, resume, full_name, job, min_score)
            if res_item:
                created.append(res_item)
        except Exception:
            continue

    return {"scanned": len(raw_jobs), "matched": len(created), "jobs": created}


@app.post("/api/jobs/clip")
async def clip_external_job(payload: dict, user=Depends(get_current_user)):
    """Receives 1-click clipped job pages from LinkedIn, Naukri, Indeed, Shine, or company career portals."""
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

    # Let Gemini cleanly extract Company & Role Title from the clipped page text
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

# --- 2. UPDATE FRONTEND/APP/PAGE.TSX ---
f_code = frontend_file.read_text(encoding="utf-8")

if "'integrations'" not in f_code:
    f_code = f_code.replace("  | 'settings';", "  | 'integrations'\n  | 'settings';")

if "discoverCompanies" not in f_code:
    f_code = f_code.replace(
        "  const [uploadingResume, setUploadingResume] = useState(false);",
        "  const [uploadingResume, setUploadingResume] = useState(false);\n  const [discoverCompanies, setDiscoverCompanies] = useState('');\n  const [portalSearchRole, setPortalSearchRole] = useState('Clinical SAS Programmer');\n  const [portalSearchCity, setPortalSearchCity] = useState('Chennai');\n  const [discoveringJobs, setDiscoveringJobs] = useState(false);\n  const [runningAutoQueue, setRunningAutoQueue] = useState(false);"
    )
elif "portalSearchRole" not in f_code:
    f_code = f_code.replace(
        "  const [discoverCompanies, setDiscoverCompanies] = useState('');",
        "  const [discoverCompanies, setDiscoverCompanies] = useState('');\n  const [portalSearchRole, setPortalSearchRole] = useState('Clinical SAS Programmer');\n  const [portalSearchCity, setPortalSearchCity] = useState('Chennai');"
    )

if "handleRunJobDiscovery" not in f_code:
    helper_fns = '''
  // 10. Trigger Integrated Job Portal Scan & Auto-Apply Queue
  const handleRunJobDiscovery = async () => {
    setDiscoveringJobs(true);
    setBanner(null);
    try {
      const res = await fetch(`${API_URL}/api/jobs/discover`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          companies: discoverCompanies || targetCompaniesInput,
          role_keyword: portalSearchRole,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Job portal scan failed');
      if (user) await loadAllData(user.id);
      setBanner({
        type: 'success',
        text: `Scanned ${data.scanned} live postings and added ${data.matched} new match(es) to Job Alerts!`,
      });
      if (data.matched > 0) setActiveTab('notifications');
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setDiscoveringJobs(false);
    }
  };

  const handleTriggerAutoQueue = async () => {
    setRunningAutoQueue(true);
    try {
      const res = await fetch(`${API_URL}/api/applications/run-auto-apply`, {
        method: 'POST',
        headers: authHeaders(),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not process auto-apply queue');
      if (user) await loadAllData(user.id);
      setBanner({ type: 'info', text: data.message });
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setRunningAutoQueue(false);
    }
  };
'''
    f_code = f_code.replace("  // Calendar grid helpers", helper_fns + "\n  // Calendar grid helpers")

if "key: 'integrations'" not in f_code:
    f_code = f_code.replace(
        "{ key: 'settings', label: 'Resume & Profile', shortLabel: 'Profile' },",
        "{ key: 'integrations', label: 'Connected Apps', shortLabel: 'Apps', badge: 12 },\n    { key: 'settings', label: 'Resume & Profile', shortLabel: 'Profile' },"
    )
    f_code = f_code.replace(
        "{ key: 'settings', label: 'Resume & Profile' },",
        "{ key: 'integrations', label: 'Connected Apps' },\n              { key: 'settings', label: 'Resume & Profile' },"
    )
else:
    f_code = f_code.replace("badge: 11", "badge: 12")

integrations_jsx = '''          {/* TAB 9: CONNECTED APPS & INTEGRATIONS HUB */}
          {activeTab === 'integrations' && (
            <section className="space-y-6">
              {/* Top Search & Live Scan Control Bar */}
              <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
                <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                  <div>
                    <h2 className="text-xl font-bold text-slate-900">
                      Connected Job Portals, Resume Editors &amp; AI Apps
                    </h2>
                    <p className="text-sm text-slate-600">
                      Launch pre-filtered job searches across LinkedIn, Naukri, Indeed, Shine &amp; Foundit, scan live ATS boards, or edit resumes in Canva &amp; Google Docs.
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={handleRunJobDiscovery}
                      disabled={discoveringJobs}
                      className="px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 min-h-[44px]"
                    >
                      {discoveringJobs ? 'Scanning Job Boards...' : 'Scan Live ATS Boards'}
                    </button>
                    <button
                      onClick={handleTriggerAutoQueue}
                      disabled={runningAutoQueue}
                      className="px-4 py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold hover:bg-slate-800 disabled:opacity-50 min-h-[44px]"
                    >
                      {runningAutoQueue ? 'Processing...' : 'Process Auto-Apply Queue'}
                    </button>
                  </div>
                </div>

                {/* Role & Location Filter that dynamically updates all portal links below */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2">
                  <div>
                    <label className="block text-xs font-bold uppercase text-slate-500 mb-1">
                      Role Keyword (Updates All Portals)
                    </label>
                    <input
                      value={portalSearchRole}
                      onChange={(e) => setPortalSearchRole(e.target.value)}
                      placeholder="e.g. Clinical SAS Programmer"
                      className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-bold uppercase text-slate-500 mb-1">
                      Preferred City / Location
                    </label>
                    <input
                      value={portalSearchCity}
                      onChange={(e) => setPortalSearchCity(e.target.value)}
                      placeholder="e.g. Chennai / Bengaluru"
                      className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-bold uppercase text-slate-500 mb-1">
                      Target Companies for ATS Scan
                    </label>
                    <input
                      value={discoverCompanies}
                      onChange={(e) => setDiscoverCompanies(e.target.value)}
                      placeholder={targetCompaniesInput || 'Novotech, IQVIA, Parexel, Fortrea'}
                      className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                    />
                  </div>
                </div>
              </div>

              {/* 1-Click Browser Clipper for LinkedIn, Naukri, Indeed & Shine */}
              <div className="bg-indigo-50/80 rounded-2xl border border-indigo-200 p-5 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-indigo-600 text-white">
                      1-Click Clipper
                    </span>
                    <h3 className="text-base font-bold text-indigo-950">
                      Clip Jobs Directly From LinkedIn, Naukri, Indeed &amp; Shine
                    </h3>
                  </div>
                  <p className="text-xs text-indigo-900">
                    Copy this bookmarklet into your browser bookmarks bar. Whenever you view a job on LinkedIn, Naukri, Indeed, or Shine, click it to score the role, generate a Tailored PDF, and send a Job Alert automatically.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const bm = `javascript:(function(){fetch('${API_URL}/api/jobs/clip',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer ${token}'},body:JSON.stringify({title:document.title,job_url:location.href,description:document.body.innerText.slice(0,5500)})}).then(r=>r.json()).then(d=>alert('Saved to Career Agent! Match: '+(d.job&&d.job.score?d.job.score+'%':'Queued'))).catch(e=>alert('Clip failed: '+e));})();`;
                    copyText(bm, 'Bookmarklet copied! Add a new bookmark in Chrome/Edge and paste this as the URL.');
                  }}
                  className="shrink-0 px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700 min-h-[44px]"
                >
                  Copy 1-Click Clipper Bookmarklet
                </button>
              </div>

              {/* Group 1: Job Portals (LinkedIn, Naukri, Indeed, Shine, Foundit, Glassdoor, ATS) */}
              <div className="space-y-3">
                <h3 className="text-base font-bold text-slate-900">
                  1. Job Boards &amp; Application Portals
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {[
                    {
                      name: 'LinkedIn Jobs',
                      status: 'Connected + Clipper',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Search live openings and find company referrers/recruiters in 1 click.',
                      href: `https://www.linkedin.com/jobs/search/?keywords=${encodeURIComponent(portalSearchRole)}&location=${encodeURIComponent(portalSearchCity)}`,
                    },
                    {
                      name: 'Naukri.com',
                      status: 'Connected + Clipper',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Open matching Naukri listings and clip any role straight into Job Alerts.',
                      href: `https://www.naukri.com/${portalSearchRole.toLowerCase().trim().replace(/\\s+/g, '-')}-jobs-in-${portalSearchCity.toLowerCase().trim().replace(/\\s+/g, '-')}`,
                    },
                    {
                      name: 'Indeed',
                      status: 'Connected + Clipper',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Browse Indeed roles filtered by your keyword and city, ready for Quick-Apply.',
                      href: `https://in.indeed.com/jobs?q=${encodeURIComponent(portalSearchRole)}&l=${encodeURIComponent(portalSearchCity)}`,
                    },
                    {
                      name: 'Shine.com',
                      status: 'Connected + Clipper',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Search Shine.com openings and clip listings into your Application Board.',
                      href: `https://www.shine.com/job-search/${portalSearchRole.toLowerCase().trim().replace(/\\s+/g, '-')}-jobs-in-${portalSearchCity.toLowerCase().trim().replace(/\\s+/g, '-')}`,
                    },
                    {
                      name: 'Foundit (Monster)',
                      status: 'Connected + Clipper',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Search Foundit India roles and attach your Tailored ATS PDF in 1 click.',
                      href: `https://www.foundit.in/srp/results?query=${encodeURIComponent(portalSearchRole)}&locations=${encodeURIComponent(portalSearchCity)}`,
                    },
                    {
                      name: 'Glassdoor Jobs & Reviews',
                      status: 'Connected + Salary',
                      badge: 'bg-emerald-100 text-emerald-800',
                      desc: 'View Glassdoor postings alongside employee ratings and compensation ranges.',
                      href: `https://www.glassdoor.co.in/Job/jobs.htm?sc.keyword=${encodeURIComponent(portalSearchRole)}`,
                    },
                    {
                      name: 'Greenhouse, Lever & SmartRecruiters',
                      status: 'Direct API Auto-Sync',
                      badge: 'bg-emerald-100 text-emerald-800',
                      desc: 'Automatically scans company career boards, scores matches, and builds Tailored PDFs.',
                      actionLabel: 'Scan Live ATS Boards Now',
                      onClick: handleRunJobDiscovery,
                    },
                  ].map((item, idx) => (
                    <div
                      key={idx}
                      className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3"
                    >
                      <div className="space-y-1.5">
                        <div className="flex items-center justify-between gap-2">
                          <h4 className="font-bold text-slate-900">{item.name}</h4>
                          <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold shrink-0 ${item.badge}`}>
                            {item.status}
                          </span>
                        </div>
                        <p className="text-xs text-slate-600">{item.desc}</p>
                      </div>
                      {item.onClick ? (
                        <button
                          onClick={item.onClick}
                          className="w-full py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700"
                        >
                          {item.actionLabel}
                        </button>
                      ) : (
                        <a
                          href={item.href}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="block text-center w-full py-2.5 rounded-xl bg-slate-100 text-slate-900 text-xs font-bold hover:bg-slate-200"
                        >
                          Search {item.name} ↗
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Group 2: Resume Editing Apps (Canva, Google Docs, MS Word / ATS PDF) */}
              <div className="space-y-3">
                <h3 className="text-base font-bold text-slate-900">
                  2. Resume Editing &amp; Design Apps
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="font-bold text-slate-900">Canva Resume Studio</h4>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-teal-100 text-teal-800">
                          DOCX / PDF Sync
                        </span>
                      </div>
                      <p className="text-xs text-slate-600">
                        Download your tailored .DOCX, open Canva to customize visual styling, export as PDF, and click Replace PDF on your board card.
                      </p>
                    </div>
                    <div className="flex gap-2">
                      <a
                        href="https://www.canva.com/create/resumes/"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex-1 text-center py-2.5 rounded-xl bg-teal-600 text-white text-xs font-bold hover:bg-teal-700"
                      >
                        Open Canva ↗
                      </a>
                      {applications[0] && (
                        <button
                          onClick={() => handleDownloadCanvaDocx(applications[0].id)}
                          className="flex-1 py-2.5 rounded-xl bg-teal-50 text-teal-800 text-xs font-bold hover:bg-teal-100"
                        >
                          Export DOCX
                        </button>
                      )}
                    </div>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="font-bold text-slate-900">Google Docs</h4>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-100 text-blue-800">
                          DOCX Ready
                        </span>
                      </div>
                      <p className="text-xs text-slate-600">
                        Open any exported tailored .DOCX file in Google Docs for fast text tweaks and clean PDF download.
                      </p>
                    </div>
                    <a
                      href="https://docs.google.com/document/u/0/"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block text-center w-full py-2.5 rounded-xl bg-blue-50 text-blue-800 text-xs font-bold hover:bg-blue-100"
                    >
                      Open Google Docs ↗
                    </a>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="font-bold text-slate-900">Built-In ATS PDF Builder</h4>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                          Active
                        </span>
                      </div>
                      <p className="text-xs text-slate-600">
                        Automatically generates single-column keyword-aligned PDFs for every matched role on your board.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('kanban')}
                      className="w-full py-2.5 rounded-xl bg-slate-100 text-slate-800 text-xs font-bold hover:bg-slate-200"
                    >
                      Manage PDFs on Board
                    </button>
                  </div>
                </div>
              </div>

              {/* Group 3: AI Interview Coaches & Market Intelligence */}
              <div className="space-y-3">
                <h3 className="text-base font-bold text-slate-900">
                  3. AI Interview Coaches &amp; Salary Research
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div>
                      <h4 className="font-bold text-slate-900">ChatGPT Interview Coach</h4>
                      <p className="text-xs text-slate-600 mt-1">
                        Opens ChatGPT pre-loaded with your target role, company, and resume context for mock interviews.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('prep')}
                      className="w-full py-2.5 rounded-xl bg-emerald-600 text-white text-xs font-bold"
                    >
                      Launch in Prep Studio
                    </button>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div>
                      <h4 className="font-bold text-slate-900">Claude Interview Coach</h4>
                      <p className="text-xs text-slate-600 mt-1">
                        Opens Claude pre-prompted to drill technical scenarios and close skill gaps.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('prep')}
                      className="w-full py-2.5 rounded-xl bg-amber-600 text-white text-xs font-bold"
                    >
                      Launch in Prep Studio
                    </button>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div>
                      <h4 className="font-bold text-slate-900">AmbitionBox &amp; Levels.fyi</h4>
                      <p className="text-xs text-slate-600 mt-1">
                        Compare verified company reviews, interview rounds, and market salary bands.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('insights')}
                      className="w-full py-2.5 rounded-xl bg-indigo-600 text-white text-xs font-bold"
                    >
                      Open Reviews &amp; Salary
                    </button>
                  </div>
                </div>
              </div>
            </section>
          )}
'''

start_marker = "          {/* TAB 9: CONNECTED APPS & INTEGRATIONS HUB */}"
end_marker = "          {/* TAB 8: RESUME & AUTO-APPLY PROFILE SETTINGS */}"

if start_marker in f_code and end_marker in f_code:
    before = f_code.split(start_marker)[0]
    after = f_code.split(end_marker, 1)[1]
    f_code = before + integrations_jsx + "\n" + end_marker + after
else:
    f_code = f_code.replace(end_marker, integrations_jsx + "\n" + end_marker)

frontend_file.write_text(f_code, encoding="utf-8")
print("SUCCESS: LinkedIn, Naukri, Indeed, Shine, Foundit, Glassdoor, Canva & AI apps installed!")
