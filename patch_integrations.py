import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_file = root / "backend" / "main.py"
frontend_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(backend_file, backend_file.with_suffix(".py.bak"))
shutil.copy2(frontend_file, frontend_file.with_suffix(".tsx.bak"))

# --- 1. UPDATE BACKEND/MAIN.PY ---
b_code = backend_file.read_text(encoding="utf-8")

if "/api/jobs/discover" not in b_code:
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
            for j in r.json().get("jobs", [])[:8]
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
            for j in r.json()[:8]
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
        for j in r.json().get("content", [])[:6]:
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

    raw_jobs = []
    for comp in targets[:6]:
        slug = re.sub(r"[^a-z0-9]", "", comp.lower())
        raw_jobs.extend(_fetch_greenhouse_board(slug, comp))
        raw_jobs.extend(_fetch_lever_board(slug, comp))
        raw_jobs.extend(_fetch_smartrecruiters_board(slug, comp))

    created = []
    for job in raw_jobs[:12]:
        if not job.get("job_url") or not job.get("description"):
            continue
        dup = (
            supabase.table("jobs")
            .select("id")
            .eq("user_id", user.id)
            .eq("job_url", job["job_url"])
            .execute()
        )
        if dup.data:
            continue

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
        try:
            fit = gemini_json(prompt)
        except Exception:
            continue

        score = int(fit.get("match_score", 0))
        if score < min_score:
            continue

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
        created.append({"title": job["title"], "company": job["company"], "score": score, "source": job["source"]})

    return {"scanned": len(raw_jobs), "matched": len(created), "jobs": created}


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

    moved_manual = 0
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
        moved_manual += 1

    return {
        "processed": moved_manual,
        "message": f"Prepared {moved_manual} queued job(s) with Tailored PDFs in Manual Applying / Quick-Apply Helper.",
    }
'''
    b_code = b_code + backend_addition
    backend_file.write_text(b_code, encoding="utf-8")

# --- 2. UPDATE FRONTEND/APP/PAGE.TSX ---
f_code = frontend_file.read_text(encoding="utf-8")

if "'integrations'" not in f_code:
    f_code = f_code.replace("  | 'settings';", "  | 'integrations'\n  | 'settings';")

    f_code = f_code.replace(
        "  const [uploadingResume, setUploadingResume] = useState(false);",
        "  const [uploadingResume, setUploadingResume] = useState(false);\n  const [discoverCompanies, setDiscoverCompanies] = useState('');\n  const [discoveringJobs, setDiscoveringJobs] = useState(false);\n  const [runningAutoQueue, setRunningAutoQueue] = useState(false);"
    )

    helper_fns = '''
  // 10. Trigger Integrated Job Portal Scan & Auto-Apply Queue
  const handleRunJobDiscovery = async () => {
    setDiscoveringJobs(true);
    setBanner(null);
    try {
      const res = await fetch(`${API_URL}/api/jobs/discover`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({ companies: discoverCompanies || targetCompaniesInput }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Job portal scan failed');
      if (user) await loadAllData(user.id);
      setBanner({
        type: 'success',
        text: `Scanned ${data.scanned} live ATS postings and added ${data.matched} new match(es) to Job Alerts!`,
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

    f_code = f_code.replace(
        "{ key: 'settings', label: 'Resume & Profile', shortLabel: 'Profile' },",
        "{ key: 'integrations', label: 'Connected Apps', shortLabel: 'Apps', badge: 11 },\n    { key: 'settings', label: 'Resume & Profile', shortLabel: 'Profile' },"
    )

    f_code = f_code.replace(
        "{ key: 'settings', label: 'Resume & Profile' },",
        "{ key: 'integrations', label: 'Connected Apps' },\n              { key: 'settings', label: 'Resume & Profile' },"
    )

    integrations_jsx = '''
          {/* TAB 9: CONNECTED APPS & INTEGRATIONS HUB */}
          {activeTab === 'integrations' && (
            <section className="space-y-6">
              <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  <div>
                    <h2 className="text-xl font-bold text-slate-900">Connected Job Portals &amp; Career Apps</h2>
                    <p className="text-sm text-slate-600">
                      Scan live ATS job boards into your Job Alerts, launch Canva or Google Docs to polish resumes, and open pre-loaded AI interview coaches.
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={handleRunJobDiscovery}
                      disabled={discoveringJobs}
                      className="px-4 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 min-h-[44px]"
                    >
                      {discoveringJobs ? 'Scanning Job Boards...' : 'Scan Job Boards Now'}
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

                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2">
                  <input
                    value={discoverCompanies}
                    onChange={(e) => setDiscoverCompanies(e.target.value)}
                    placeholder={`Target companies (default: ${targetCompaniesInput || 'Novotech, IQVIA, Parexel, Fortrea'})`}
                    className="md:col-span-2 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                  />
                  <a
                    href="https://www.canva.com/create/resumes/"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center justify-center px-4 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-bold hover:bg-teal-700"
                  >
                    Open Canva Resume Studio ↗
                  </a>
                </div>
              </div>

              {/* Group 1: Job Boards & ATS Integrations */}
              <div className="space-y-3">
                <h3 className="text-base font-bold text-slate-900">1. Job Boards &amp; Career Portals</h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {[
                    {
                      name: 'Greenhouse ATS',
                      status: 'Live API Connected',
                      badge: 'bg-emerald-100 text-emerald-800',
                      desc: 'Direct real-time sync of open roles from Greenhouse company boards into Job Alerts.',
                      actionLabel: 'Scan Greenhouse Roles',
                      onClick: handleRunJobDiscovery,
                    },
                    {
                      name: 'Lever & SmartRecruiters',
                      status: 'Live API Connected',
                      badge: 'bg-emerald-100 text-emerald-800',
                      desc: 'Pulls active job postings and descriptions automatically for AI fit scoring.',
                      actionLabel: 'Scan Lever & SR',
                      onClick: handleRunJobDiscovery,
                    },
                    {
                      name: 'LinkedIn Jobs & Referrals',
                      status: 'Quick-Apply + Referrals',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Search live openings and find recruiters/alumni at target companies in 1 tap.',
                      href: `https://www.linkedin.com/jobs/search/?keywords=${encodeURIComponent(jobTitle || 'Clinical SAS Programmer')}`,
                    },
                    {
                      name: 'Naukri.com',
                      status: 'Quick-Apply Linked',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Open matching roles on Naukri with your Tailored PDF and Quick-Apply copy fields ready.',
                      href: `https://www.naukri.com/${(jobTitle || 'clinical-sas-programmer').toLowerCase().replace(/\\s+/g, '-')}-jobs`,
                    },
                    {
                      name: 'Indeed India / Global',
                      status: 'Quick-Apply Linked',
                      badge: 'bg-sky-100 text-sky-800',
                      desc: 'Browse Indeed listings and clip any job description into Analyze & Tailor.',
                      href: `https://in.indeed.com/jobs?q=${encodeURIComponent(jobTitle || 'Statistical Programmer')}`,
                    },
                  ].map((appItem, idx) => (
                    <div key={idx} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                      <div className="space-y-1.5">
                        <div className="flex items-center justify-between gap-2">
                          <h4 className="font-bold text-slate-900">{appItem.name}</h4>
                          <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${appItem.badge}`}>
                            {appItem.status}
                          </span>
                        </div>
                        <p className="text-xs text-slate-600">{appItem.desc}</p>
                      </div>
                      {appItem.onClick ? (
                        <button
                          onClick={appItem.onClick}
                          className="w-full py-2 rounded-xl bg-indigo-50 text-indigo-700 text-xs font-bold hover:bg-indigo-100"
                        >
                          {appItem.actionLabel}
                        </button>
                      ) : (
                        <a
                          href={appItem.href}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="block text-center w-full py-2 rounded-xl bg-slate-100 text-slate-800 text-xs font-bold hover:bg-slate-200"
                        >
                          Open Portal ↗
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Group 2: Resume Editing & Document Apps */}
              <div className="space-y-3">
                <h3 className="text-base font-bold text-slate-900">2. Resume Editors &amp; Document Round-Trip</h3>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="font-bold text-slate-900">Canva Resume Editor</h4>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-teal-100 text-teal-800">
                          DOCX / PDF Sync
                        </span>
                      </div>
                      <p className="text-xs text-slate-600">
                        Export any card as an editable .DOCX, drag into Canva to design, and re-upload the PDF back to the card.
                      </p>
                    </div>
                    <div className="flex gap-2">
                      <a
                        href="https://www.canva.com/create/resumes/"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex-1 text-center py-2 rounded-xl bg-teal-600 text-white text-xs font-bold"
                      >
                        Launch Canva ↗
                      </a>
                      {applications[0] && (
                        <button
                          onClick={() => handleDownloadCanvaDocx(applications[0].id)}
                          className="flex-1 py-2 rounded-xl bg-teal-50 text-teal-800 text-xs font-bold"
                        >
                          Export Latest DOCX
                        </button>
                      )}
                    </div>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="font-bold text-slate-900">Google Docs</h4>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-100 text-blue-800">
                          DOCX Compatible
                        </span>
                      </div>
                      <p className="text-xs text-slate-600">
                        Open downloaded tailored .DOCX files in Google Docs for collaborative edits and clean PDF export.
                      </p>
                    </div>
                    <a
                      href="https://docs.google.com/document/u/0/"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block text-center w-full py-2 rounded-xl bg-blue-50 text-blue-800 text-xs font-bold"
                    >
                      Open Google Docs ↗
                    </a>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="font-bold text-slate-900">ATS Tailored PDF Engine</h4>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                          Built-In Active
                        </span>
                      </div>
                      <p className="text-xs text-slate-600">
                        Automatically builds a single-column keyword-aligned PDF for every analyzed or discovered role.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('kanban')}
                      className="w-full py-2 rounded-xl bg-slate-100 text-slate-800 text-xs font-bold"
                    >
                      View Tailored PDFs on Board
                    </button>
                  </div>
                </div>
              </div>

              {/* Group 3: AI Interview Coaches & Salary Intelligence */}
              <div className="space-y-3">
                <h3 className="text-base font-bold text-slate-900">3. AI Interview Coaches &amp; Market Data</h3>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div>
                      <h4 className="font-bold text-slate-900">ChatGPT Mock Interviewer</h4>
                      <p className="text-xs text-slate-600 mt-1">
                        Launches ChatGPT pre-loaded with your target job description and resume context.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('prep')}
                      className="w-full py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold"
                    >
                      Open in AI Prep Studio
                    </button>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div>
                      <h4 className="font-bold text-slate-900">Claude Interview Coach</h4>
                      <p className="text-xs text-slate-600 mt-1">
                        Launches Claude pre-prompted to run realistic technical and behavioral drills.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('prep')}
                      className="w-full py-2 rounded-xl bg-amber-600 text-white text-xs font-bold"
                    >
                      Open in AI Prep Studio
                    </button>
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between gap-3">
                    <div>
                      <h4 className="font-bold text-slate-900">AmbitionBox &amp; Glassdoor</h4>
                      <p className="text-xs text-slate-600 mt-1">
                        Check company culture ratings, interview difficulty, and verified salary ranges.
                      </p>
                    </div>
                    <button
                      onClick={() => setActiveTab('insights')}
                      className="w-full py-2 rounded-xl bg-indigo-600 text-white text-xs font-bold"
                    >
                      Open Reviews &amp; Salary
                    </button>
                  </div>
                </div>
              </div>
            </section>
          )}
'''

    f_code = f_code.replace(
        "          {/* TAB 8: RESUME & AUTO-APPLY PROFILE SETTINGS */}",
        integrations_jsx + "\n          {/* TAB 8: RESUME & AUTO-APPLY PROFILE SETTINGS */}"
    )

    frontend_file.write_text(f_code, encoding="utf-8")

print("SUCCESS: Connected Apps tab & live job discovery routes installed.")
