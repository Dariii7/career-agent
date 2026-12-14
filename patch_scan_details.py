from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_file = root / "backend" / "main.py"
frontend_file = root / "frontend" / "app" / "page.tsx"

# --- 1. RETURN FULL DETAILS FOR BELOW-THRESHOLD SCANNED JOBS ---
b_code = backend_file.read_text(encoding="utf-8")

old_skip = 'return {"skipped_low_score": True, "title": job["title"], "company": job["company"], "score": score}'
new_skip = '''return {
            "skipped_low_score": True,
            "title": job["title"],
            "company": job["company"],
            "location": job.get("location", "Remote"),
            "job_url": job.get("job_url", ""),
            "description": job.get("description", ""),
            "source": job.get("source", "ats"),
            "score": score,
            "hire_chance": fit.get("hire_chance", "Low"),
            "chance_reason": fit.get("chance_reason", ""),
        }'''

b_code = b_code.replace(old_skip, new_skip)
b_code = b_code.replace(
    '"below_threshold": len(below_threshold),',
    '"below_threshold": len(below_threshold),\n        "below_threshold_jobs": below_threshold,'
)
backend_file.write_text(b_code, encoding="utf-8")

# --- 2. RENDER FULL SCAN RESULTS LIST IN CONNECTED APPS TAB ---
f_code = frontend_file.read_text(encoding="utf-8")

if "handlePromoteScannedJob" not in f_code:
    promote_fn = '''
  const handlePromoteScannedJob = async (item: any) => {
    setBanner({ type: 'info', text: `Adding "${item.title}" at ${item.company} to Job Alerts...` });
    try {
      const res = await fetch(`${API_URL}/api/jobs/analyze`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          title: item.title,
          company: item.company,
          location: item.location || 'Remote',
          job_url: item.job_url || '',
          description: item.description || item.title,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not add job');
      if (user) {
        const score = data.match_score ?? item.score ?? 60;
        await supabase.from('notifications').insert({
          user_id: user.id,
          application_id: data.application_id || null,
          company_name: item.company,
          job_title: item.title,
          match_score: score,
          hire_chance: item.hire_chance || (score >= 75 ? 'High' : 'Medium'),
          chance_reason: item.chance_reason || 'Added manually from Live ATS Scan results.',
          resume_edits: (data.missing_skills || []).map((s: string) => `Highlight experience with: ${s}`),
        });
        await loadAllData(user.id);
      }
      setActiveTab('notifications');
      setBanner({ type: 'success', text: `Added "${item.title}" to Job Alerts with Tailored PDF!` });
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    }
  };
'''
    f_code = f_code.replace("  // Calendar grid helpers", promote_fn + "\n  // Calendar grid helpers")

scan_details_panel = '''              {/* Detailed Breakdown of All Scanned ATS Postings */}
              {atsScanResult && (
                <div className="bg-white rounded-2xl border border-indigo-200 p-6 shadow-sm space-y-4">
                  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                    <div>
                      <h3 className="text-lg font-bold text-slate-900">
                        Latest Live Scan Details ({atsScanResult.scanned} Scanned • {atsScanResult.matched} Above {atsScanResult.min_score}%)
                      </h3>
                      <p className="text-xs text-slate-600">
                        Sources checked: {(atsScanResult.sources || []).join(', ') || 'Company ATS endpoints'}
                      </p>
                    </div>
                    {atsScanResult.matched > 0 && (
                      <button
                        type="button"
                        onClick={() => setActiveTab('notifications')}
                        className="px-4 py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold"
                      >
                        Go to Job Alerts ({atsScanResult.matched}) →
                      </button>
                    )}
                  </div>

                  {[
                    ...(atsScanResult.jobs || []).map((j: any) => ({ ...j, isMatched: true })),
                    ...(atsScanResult.below_threshold_jobs || []).map((j: any) => ({ ...j, isMatched: false })),
                  ].length === 0 ? (
                    <p className="text-sm text-slate-600">
                      All scanned jobs were already in your tracker, or no postings matched the current keyword. Try broadening Role Keyword (e.g., "Data Analyst" or "SAS").
                    </p>
                  ) : (
                    <div className="divide-y divide-slate-100">
                      {[
                        ...(atsScanResult.jobs || []).map((j: any) => ({ ...j, isMatched: true })),
                        ...(atsScanResult.below_threshold_jobs || []).map((j: any) => ({ ...j, isMatched: false })),
                      ].map((jobItem: any, i: number) => (
                        <div
                          key={i}
                          className="py-3.5 flex flex-col md:flex-row md:items-center md:justify-between gap-3"
                        >
                          <div className="space-y-1">
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="font-bold text-sm text-slate-900">{jobItem.title}</span>
                              <span className="text-xs font-semibold text-slate-600">• {jobItem.company}</span>
                              <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-slate-100 text-slate-700 uppercase">
                                {jobItem.source}
                              </span>
                              <span
                                className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                                  jobItem.isMatched
                                    ? 'bg-emerald-100 text-emerald-800'
                                    : 'bg-amber-100 text-amber-800'
                                }`}
                              >
                                {jobItem.score}% Match
                              </span>
                            </div>
                            {jobItem.chance_reason && (
                              <p className="text-xs text-slate-600">{jobItem.chance_reason}</p>
                            )}
                          </div>

                          <div className="flex items-center gap-2 shrink-0">
                            {jobItem.job_url && (
                              <a
                                href={jobItem.job_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="px-3 py-2 rounded-xl bg-slate-100 text-slate-800 text-xs font-bold hover:bg-slate-200"
                              >
                                View Posting ↗
                              </a>
                            )}
                            {jobItem.isMatched ? (
                              <button
                                type="button"
                                onClick={() => setActiveTab('notifications')}
                                className="px-3 py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold"
                              >
                                In Job Alerts ✓
                              </button>
                            ) : (
                              <button
                                type="button"
                                onClick={() => handlePromoteScannedJob(jobItem)}
                                className="px-3 py-2 rounded-xl bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700"
                              >
                                + Add to Job Alerts
                              </button>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* Group 2: Resume Editing Apps (Canva, Google Docs, MS Word / ATS PDF) */}'''

if "Latest Live Scan Details" not in f_code:
    f_code = f_code.replace(
        "              {/* Group 2: Resume Editing Apps (Canva, Google Docs, MS Word / ATS PDF) */}",
        scan_details_panel
    )
    frontend_file.write_text(f_code, encoding="utf-8")

print("SUCCESS: Full scanned job details panel added to Connected Apps!")
