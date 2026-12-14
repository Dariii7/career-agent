import py_compile
import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
backend_main = root / "backend" / "main.py"
backend_bak = backend_main.with_suffix(".py.referral_engine.bak")
frontend_page = root / "frontend" / "app" / "page.tsx"

# Restore clean pre-patch backend/main.py if backup exists
if backend_bak.exists():
    shutil.copy2(backend_bak, backend_main)
else:
    shutil.copy2(backend_main, backend_bak)

if not frontend_page.with_suffix(".tsx.referral_engine.bak").exists():
    shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.referral_engine.bak"))

# ==============================================================================
# 1. UPDATE BACKEND/MAIN.PY (RAW STRINGS SO \n STAYS ESCAPED)
# ==============================================================================
b_code = backend_main.read_text(encoding="utf-8")

# 1a. Scan all saved target companies
b_code = re.sub(r"for comp in targets\[:\d+\]:", "for comp in targets:", b_code)

# 1b. Upgrade Gemini job evaluation prompt with custom referral message & connect note
old_json_schema = '"overall_summary": "2-sentence plain-English overview of the role responsibilities, remote/relocation or visa sponsorship notes, and core SAS/data stack required."'
new_json_schema = (
    '"overall_summary": "2-sentence plain-English overview of the role responsibilities, remote/relocation or visa sponsorship notes, and core SAS/data stack required.",\n'
    '  "custom_referral_message": "3-sentence personalized referral outreach message from Fathima Zehra Mohammed (Clinical SAS Programmer skilled in Base SAS, SAS Enterprise Guide, PROC SQL, Macros, CDISC SDTM/ADaM, open to remote & relocation) tailored specifically to this job title, company, and required skills.",\n'
    '  "linkedin_connect_note": "Under-270-character LinkedIn connection request note referencing this exact role and Clinical SAS background."'
)
if old_json_schema in b_code and "custom_referral_message" not in b_code:
    b_code = b_code.replace(old_json_schema, new_json_schema, 1)

# 1c. Build 4 targeted LinkedIn referral persona searches per company
old_leads_block = re.search(
    r"referral_leads\s*=\s*\[.*?\]\s*\n",
    b_code,
    re.DOTALL,
)
new_leads_block = r'''from urllib.parse import quote_plus
            comp_q = quote_plus(job["company"])
            title_q = quote_plus(job["title"])
            referral_leads = [
                {
                    "role": "Statistical Programming / Biometrics Manager",
                    "persona": "Hiring Manager",
                    "url": f"https://www.linkedin.com/search/results/people/?keywords={comp_q}%20Statistical%20Programming%20Manager",
                },
                {
                    "role": "Clinical / Biometrics Talent Acquisition",
                    "persona": "Recruiter",
                    "url": f"https://www.linkedin.com/search/results/people/?keywords={comp_q}%20Biometrics%20Recruiter",
                },
                {
                    "role": "Senior Clinical SAS Programmer",
                    "persona": "Team Peer",
                    "url": f"https://www.linkedin.com/search/results/people/?keywords={comp_q}%20Clinical%20SAS%20Programmer",
                },
                {
                    "role": "Biometrics / SDTM Programmer (India & Global)",
                    "persona": "Alumni / Peer",
                    "url": f"https://www.linkedin.com/search/results/people/?keywords={comp_q}%20SAS%20{title_q}",
                },
            ]
'''
if old_leads_block and "Hiring Manager" not in b_code:
    b_code = b_code[: old_leads_block.start()] + new_leads_block + b_code[old_leads_block.end() :]

# 1d. Store custom_referral_message & linkedin_connect_note inside notification raw_payload
if '"referral_leads": referral_leads,' in b_code and '"custom_referral_message"' not in b_code:
    b_code = b_code.replace(
        '"referral_leads": referral_leads,',
        '"referral_leads": referral_leads,\n                    "custom_referral_message": eval_data.get("custom_referral_message", ""),\n                    "linkedin_connect_note": eval_data.get("linkedin_connect_note", ""),',
        1,
    )

# 1e. Append Referral Customizer, Outreach Tracker & Inbound Reply Notification Endpoints
if "/api/webhooks/referral-reply" not in b_code:
    referral_endpoints = r'''

# ==============================================================================
# REFERRAL MESSAGE GENERATOR, OUTREACH TRACKER & REPLY NOTIFICATION WEBHOOK
# ==============================================================================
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
async def generate_custom_referral_message(req: CustomReferralRequest):
    greeting = f"Hi {req.person_name.strip()}," if req.person_name.strip() else "Hi,"
    fallback_full = (
        f"{greeting} I came across the {req.job_title} opening at {req.company_name} and would love to be considered. "
        f"I have hands-on experience in Clinical SAS Programming (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, and CDISC SDTM/ADaM standards) "
        f"and am open to both remote work and relocation. Would you be open to referring me or sharing brief advice on the biometrics team? Thank you! — Fathima Zehra Mohammed"
    )
    fallback_note = (
        f"{greeting} I'm a Clinical SAS Programmer (Base SAS, SAS EG, PROC SQL/Macros, CDISC SDTM/ADaM) interested in the "
        f"{req.job_title} role at {req.company_name}. Open to remote/relocation—would love to connect! — Fathima"
    )[:280]

    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return {"full_message": fallback_full, "connect_note": fallback_note}

    prompt = f"""
    Write two tailored referral outreach messages from Fathima Zehra Mohammed (Clinical SAS Programmer skilled in Base SAS, SAS Enterprise Guide, Altair Analytics Workbench, PROC SQL, SAS Macros, CDISC SDTM/ADaM, and TLF validation; open to Indian hubs, global remote, and international relocation).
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
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}",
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
async def log_referral_outreach(req: ReferralOutreachLogRequest):
    now_iso = datetime.now(timezone.utc).isoformat()
    row_payload = {
        "user_id": req.user_id,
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
            n_res = supabase.table("notifications").select("raw_payload").eq("id", req.notification_id).maybe_single().execute()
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
            supabase.table("notifications").update({"raw_payload": payload}).eq("id", req.notification_id).execute()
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
                "user_id": req.user_id,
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
            req.user_id,
            req.company_name,
            req.job_title,
            row_payload["person_name"],
            req.reply_snippet,
            suggested_followup,
        )

    return {"ok": True, "status": req.status}


@app.post("/api/webhooks/referral-reply")
async def webhook_referral_reply(payload: InboundReplyWebhookPayload):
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
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}",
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
'''
    b_code = b_code.rstrip() + "\n" + referral_endpoints

backend_main.write_text(b_code, encoding="utf-8")
py_compile.compile(str(backend_main), doraise=True)
print("Backend main.py compiled cleanly!")

# ==============================================================================
# 2. UPDATE FRONTEND/APP/PAGE.TSX (3-4 LEADS + AI CUSTOM MESSAGE + REPLY TRACKER)
# ==============================================================================
def check_ts_structure(src: str) -> tuple[bool, int, int]:
    i, n, depth, return_depth = 0, len(src), 0, -1
    stack = ["code"]
    while i < n:
        state = stack[-1]
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if state in ("code", "tpl_expr"):
            if ch == "/" and nxt == "/":
                stack.append("line_comment"); i += 2; continue
            if ch == "/" and nxt == "*":
                stack.append("block_comment"); i += 2; continue
            if ch == "'":
                stack.append("sq"); i += 1; continue
            if ch == '"':
                stack.append("dq"); i += 1; continue
            if ch == "`":
                stack.append("tpl"); i += 1; continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if state == "tpl_expr":
                    stack.pop()
                if depth < 0:
                    return False, depth, return_depth
            elif src[i : i + 8] == "return (" and return_depth == -1 and depth <= 1:
                return_depth = depth
        elif state == "line_comment" and ch == "\n":
            stack.pop()
        elif state == "block_comment" and ch == "*" and nxt == "/":
            stack.pop(); i += 2; continue
        elif state == "sq":
            if ch == "\\": i += 2; continue
            if ch == "'": stack.pop()
        elif state == "dq":
            if ch == "\\": i += 2; continue
            if ch == '"': stack.pop()
        elif state == "tpl":
            if ch == "\\": i += 2; continue
            if ch == "$" and nxt == "{":
                depth += 1; stack.append("tpl_expr"); i += 2; continue
            if ch == "`": stack.pop()
        i += 1
    return (depth == 0 and return_depth == 1), depth, return_depth


f_code = frontend_page.read_text(encoding="utf-8")

# 2a. Add referral outreach state & real-time reply polling hook right before handleCopyReferralNote
if "referralPersonInputs" not in f_code:
    anchor_fn = "  const handleCopyReferralNote ="
    idx_fn = f_code.find(anchor_fn)
    if idx_fn == -1:
        raise RuntimeError("Could not find handleCopyReferralNote in frontend/app/page.tsx")

    referral_state_and_handlers = r"""  const [referralPersonInputs, setReferralPersonInputs] = useState<Record<string, { name: string; role: string; reply: string }>>({});
  const [customReferralDrafts, setCustomReferralDrafts] = useState<Record<string, { full: string; connect: string; mode: 'full' | 'connect'; loading?: boolean }>>({});
  const seenReplyIdsRef = useRef<Set<string>>(new Set());

  // Poll every 25s for new referral replies received via webhook or background sync
  useEffect(() => {
    if (!user?.id) return;
    const pollReplies = async () => {
      try {
        const { data } = await supabase
          .from('notifications')
          .select('*')
          .eq('user_id', user.id)
          .eq('decision', 'referral_reply')
          .eq('is_read', false)
          .order('created_at', { ascending: false })
          .limit(5);

        if (data && data.length > 0) {
          for (const item of data) {
            if (!seenReplyIdsRef.current.has(item.id)) {
              seenReplyIdsRef.current.add(item.id);
              showPopup(
                'success',
                item.overall_summary || `${item.company_name} replied to your referral outreach!`,
                'Referral Reply Received!'
              );
            }
          }
        }
      } catch {
        // Silent background poll
      }
    };
    pollReplies();
    const timer = setInterval(pollReplies, 25000);
    return () => clearInterval(timer);
  }, [user?.id]);

  const handleGeneratePersonalizedReferral = async (notif: NotificationItem) => {
    const entry = referralPersonInputs[notif.id] || { name: '', role: 'Statistical Programming Manager', reply: '' };
    setCustomReferralDrafts((prev) => ({
      ...prev,
      [notif.id]: {
        full: prev[notif.id]?.full || (notif as any).raw_payload?.custom_referral_message || '',
        connect: prev[notif.id]?.connect || (notif as any).raw_payload?.linkedin_connect_note || '',
        mode: prev[notif.id]?.mode || 'full',
        loading: true,
      },
    }));
    try {
      const res = await fetch(`${API_URL}/api/referrals/custom-message`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          company_name: notif.company_name,
          job_title: notif.job_title,
          job_summary: notif.overall_summary || '',
          person_name: entry.name,
          person_role: entry.role,
        }),
      });
      const data = await res.json();
      setCustomReferralDrafts((prev) => ({
        ...prev,
        [notif.id]: {
          full: data.full_message || '',
          connect: data.connect_note || '',
          mode: prev[notif.id]?.mode || 'full',
          loading: false,
        },
      }));
      showPopup('success', `Custom referral message tailored for ${entry.name || notif.company_name}!`, 'AI Message Ready');
    } catch {
      setCustomReferralDrafts((prev) => ({
        ...prev,
        [notif.id]: {
          full: prev[notif.id]?.full || '',
          connect: prev[notif.id]?.connect || '',
          mode: prev[notif.id]?.mode || 'full',
          loading: false,
        },
      }));
      showPopup('error', 'Could not reach backend to customize message.');
    }
  };

  const handleLogReferralStatus = async (notif: NotificationItem, status: 'sent' | 'replied') => {
    if (!user?.id) return;
    const entry = referralPersonInputs[notif.id] || { name: '', role: 'Biometrics Team', reply: '' };
    const personName = entry.name.trim() || 'Referral Contact';
    const activeDraft =
      customReferralDrafts[notif.id]?.full ||
      (notif as any).raw_payload?.custom_referral_message ||
      '';

    try {
      await fetch(`${API_URL}/api/referrals/log`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: user.id,
          notification_id: notif.id,
          company_name: notif.company_name,
          job_title: notif.job_title,
          person_name: personName,
          person_role: entry.role || 'Biometrics Team',
          custom_message: activeDraft,
          status,
          reply_snippet: entry.reply || '',
        }),
      });

      setNotifications((prev) =>
        prev.map((item) => {
          if (item.id !== notif.id) return item;
          const raw = (item as any).raw_payload || {};
          const existing = raw.tracked_referrals || [];
          const nextRefs = [
            ...existing.filter((r: any) => (r.person_name || '').toLowerCase() !== personName.toLowerCase()),
            {
              person_name: personName,
              person_role: entry.role || 'Biometrics Team',
              status,
              reply_snippet: entry.reply || '',
            },
          ];
          return { ...item, raw_payload: { ...raw, tracked_referrals: nextRefs } } as NotificationItem;
        })
      );

      if (status === 'replied') {
        showPopup(
          'success',
          `${personName} at ${notif.company_name} marked as Replied! Email & dashboard alert triggered.`,
          'Referral Reply Logged!'
        );
      } else {
        showPopup('info', `Logged referral outreach sent to ${personName} (${notif.company_name}).`, 'Outreach Tracked');
      }
    } catch {
      showPopup('error', 'Could not save referral status.');
    }
  };

"""
    f_code = f_code[:idx_fn] + referral_state_and_handlers + f_code[idx_fn:]

# 2b. Upgrade the referral section on each Job Alert card
wrap_m = re.search(r'<div\s+key=\{[^}]+\}\s+className="inline-flex flex-wrap items-center gap-2">', f_code)
if wrap_m and "Custom AI Referral Message" not in f_code:
    idx_wrap = wrap_m.start()
    end_wrap = f_code.find("</div>", idx_wrap) + len("</div>")

    enhanced_referral_card_ui = r"""<div key={idx} className="w-full rounded-xl border border-indigo-100 bg-indigo-50/50 p-3.5 space-y-3">
                                  <div className="flex flex-wrap items-center justify-between gap-2">
                                    <span className="text-xs font-extrabold text-indigo-900">
                                      Referral Contact #{idx + 1}: {lead.role || 'Biometrics / SAS Team'}
                                    </span>
                                    <a
                                      href={lead.url || `https://www.linkedin.com/search/results/people/?keywords=${encodeURIComponent(notif.company_name + ' Clinical SAS')}`}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      className="inline-flex items-center px-3 py-1.5 rounded-lg bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-700"
                                    >
                                      Find {lead.persona || lead.role || 'People'} on LinkedIn ↗
                                    </a>
                                  </div>

                                  {idx === 0 && (() => {
                                    const draftState = customReferralDrafts[notif.id] || {
                                      full:
                                        (notif as any).raw_payload?.custom_referral_message ||
                                        `Hi, I came across the ${notif.job_title} role at ${notif.company_name} and would love to be considered. I have hands-on Clinical SAS Programming experience (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, CDISC SDTM/ADaM) and am open to remote work and relocation. Would you be open to referring me? Thank you! — ${fullName || 'Fathima Zehra Mohammed'}`,
                                      connect:
                                        (notif as any).raw_payload?.linkedin_connect_note ||
                                        `Hi! Clinical SAS Programmer (Base SAS, SAS EG, PROC SQL/Macros, CDISC SDTM/ADaM) interested in ${notif.job_title} at ${notif.company_name}. Open to remote/relocation—would love to connect! — Fathima`,
                                      mode: 'full' as const,
                                    };
                                    const personInput = referralPersonInputs[notif.id] || {
                                      name: '',
                                      role: 'Statistical Programming Manager',
                                      reply: '',
                                    };
                                    const activeText = draftState.mode === 'connect' ? draftState.connect : draftState.full;
                                    const trackedRefs: any[] = (notif as any).raw_payload?.tracked_referrals || [];

                                    return (
                                      <div className="pt-2 border-t border-indigo-100 space-y-2.5">
                                        <div className="flex flex-wrap items-center justify-between gap-2">
                                          <span className="text-[11px] font-bold uppercase tracking-wide text-indigo-700">
                                            Custom AI Referral Message
                                          </span>
                                          <div className="flex items-center gap-1.5">
                                            <button
                                              type="button"
                                              onClick={() =>
                                                setCustomReferralDrafts((prev) => ({
                                                  ...prev,
                                                  [notif.id]: { ...draftState, mode: 'full' },
                                                }))
                                              }
                                              className={`px-2.5 py-1 rounded-md text-[11px] font-bold ${
                                                draftState.mode === 'full'
                                                  ? 'bg-indigo-600 text-white'
                                                  : 'bg-white text-slate-600 border border-slate-200'
                                              }`}
                                            >
                                              Full Message
                                            </button>
                                            <button
                                              type="button"
                                              onClick={() =>
                                                setCustomReferralDrafts((prev) => ({
                                                  ...prev,
                                                  [notif.id]: { ...draftState, mode: 'connect' },
                                                }))
                                              }
                                              className={`px-2.5 py-1 rounded-md text-[11px] font-bold ${
                                                draftState.mode === 'connect'
                                                  ? 'bg-indigo-600 text-white'
                                                  : 'bg-white text-slate-600 border border-slate-200'
                                              }`}
                                            >
                                              Connect Note (&lt;300c)
                                            </button>
                                            <button
                                              type="button"
                                              onClick={() => {
                                                navigator.clipboard.writeText(activeText);
                                                showPopup('success', 'Tailored referral message copied to clipboard!', 'Copied');
                                              }}
                                              className="px-2.5 py-1 rounded-md bg-emerald-600 text-white text-[11px] font-bold hover:bg-emerald-700"
                                            >
                                              Copy
                                            </button>
                                          </div>
                                        </div>

                                        <p className="text-xs text-slate-800 bg-white rounded-lg p-2.5 border border-indigo-100 leading-relaxed">
                                          {activeText}
                                        </p>

                                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                                          <input
                                            type="text"
                                            value={personInput.name}
                                            onChange={(e) =>
                                              setReferralPersonInputs((prev) => ({
                                                ...prev,
                                                [notif.id]: { ...personInput, name: e.target.value },
                                              }))
                                            }
                                            placeholder="Referrer name (e.g., Priya K.)"
                                            className="px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs"
                                          />
                                          <input
                                            type="text"
                                            value={personInput.reply}
                                            onChange={(e) =>
                                              setReferralPersonInputs((prev) => ({
                                                ...prev,
                                                [notif.id]: { ...personInput, reply: e.target.value },
                                              }))
                                            }
                                            placeholder="Optional reply note..."
                                            className="px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs"
                                          />
                                          <div className="flex items-center gap-1.5">
                                            <button
                                              type="button"
                                              disabled={draftState.loading}
                                              onClick={() => handleGeneratePersonalizedReferral(notif)}
                                              className="px-2.5 py-1.5 rounded-lg bg-slate-800 text-white text-[11px] font-bold hover:bg-slate-700"
                                            >
                                              {draftState.loading ? '...' : 'Personalize'}
                                            </button>
                                            <button
                                              type="button"
                                              onClick={() => handleLogReferralStatus(notif, 'sent')}
                                              className="px-2.5 py-1.5 rounded-lg bg-white border border-slate-300 text-slate-700 text-[11px] font-bold hover:bg-slate-100"
                                            >
                                              Sent
                                            </button>
                                            <button
                                              type="button"
                                              onClick={() => handleLogReferralStatus(notif, 'replied')}
                                              className="px-2.5 py-1.5 rounded-lg bg-emerald-600 text-white text-[11px] font-bold hover:bg-emerald-700"
                                            >
                                              Got Reply!
                                            </button>
                                          </div>
                                        </div>

                                        {trackedRefs.length > 0 && (
                                          <div className="flex flex-wrap gap-1.5 pt-1">
                                            {trackedRefs.map((tr: any, rIdx: number) => (
                                              <span
                                                key={rIdx}
                                                className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${
                                                  tr.status === 'replied'
                                                    ? 'bg-emerald-100 text-emerald-900 border-emerald-300'
                                                    : 'bg-amber-50 text-amber-800 border-amber-200'
                                                }`}
                                              >
                                                {tr.person_name}: {tr.status === 'replied' ? 'Replied!' : 'Sent'}
                                              </span>
                                            ))}
                                          </div>
                                        )}
                                      </div>
                                    );
                                  })()}
                                </div>"""

    f_code = f_code[:idx_wrap] + enhanced_referral_card_ui + f_code[end_wrap:]

ok_ts, d_eof, d_ret = check_ts_structure(f_code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(f_code, encoding="utf-8")
print("SUCCESS: Backend compiled & Frontend Referral + Reply Alert Engine installed!")
