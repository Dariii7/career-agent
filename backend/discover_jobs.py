import os
from supabase import create_client
from dotenv import load_dotenv
from main import (
    _is_preferred_location,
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
        raw_jobs = [j for j in raw_jobs if _is_preferred_location(j.get('location', ''))]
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
