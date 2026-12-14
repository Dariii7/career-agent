import re
import shutil
from pathlib import Path

root = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent")
page_file = root / "frontend" / "app" / "page.tsx"

shutil.copy2(page_file, page_file.with_suffix(".tsx.dynamic_ux.bak"))
code = page_file.read_text(encoding="utf-8")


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


# 1. Inject Dynamic URL Resolver, Smart Apply+Track, JD Auto-Detector & Pipeline Stage Advancer
if "resolveDynamicJobUrl" not in code:
    active_tab_line = re.search(r"const\s+\[activeTab,\s*setActiveTab\][^\n]*\n", code)
    if not active_tab_line:
        raise RuntimeError("Could not locate activeTab state declaration in frontend/app/page.tsx")

    dynamic_ux_helpers = r"""
  const resolveDynamicJobUrl = (notif: NotificationItem): string => {
    const raw = (notif as any).raw_payload || {};
    const candidate =
      (notif as any).job_url ||
      (notif as any).apply_url ||
      (notif as any).url ||
      raw.job_url ||
      raw.apply_url ||
      raw.url ||
      '';
    if (typeof candidate === 'string' && candidate.startsWith('http') && candidate !== '#') {
      return candidate;
    }
    const matched = findMatchingWorldwideCro(notif.company_name || '');
    if (matched && matched.careersUrl && matched.careersUrl.startsWith('http')) {
      return matched.careersUrl;
    }
    const q = encodeURIComponent(`${notif.job_title || 'Clinical SAS Programmer'} ${notif.company_name || ''} jobs`);
    return `https://www.google.com/search?q=${q}`;
  };

  const handleSmartApplyAndTrack = async (notif: NotificationItem) => {
    const targetUrl = resolveDynamicJobUrl(notif);
    window.open(targetUrl, '_blank', 'noopener,noreferrer');

    if (!user?.id) return;
    try {
      await supabase
        .from('notifications')
        .update({ decision: 'manual', is_read: true })
        .eq('id', notif.id);

      const alreadyTracked = applications.some(
        (a: any) =>
          (a.company_name || '').trim().toLowerCase() === (notif.company_name || '').trim().toLowerCase() &&
          (a.job_title || '').trim().toLowerCase() === (notif.job_title || '').trim().toLowerCase()
      );

      if (!alreadyTracked) {
        const insertRes = await supabase.from('applications').insert({
          user_id: user.id,
          company_name: notif.company_name,
          job_title: notif.job_title,
          status: 'applied',
          job_url: targetUrl,
          notes: 'Opened & tracked via Zehra Studio Smart Apply',
        });
        if (insertRes.error) {
          await supabase.from('applications').insert({
            user_id: user.id,
            company_name: notif.company_name,
            job_title: notif.job_title,
            status: 'applied',
          });
        }
      }

      if (typeof loadAllData === 'function') {
        await loadAllData(user.id);
      }
      showPopup(
        'success',
        `Opened ${notif.company_name} posting & added "${notif.job_title}" to your Application Board!`,
        'Applied & Tracked ✨'
      );
    } catch {
      showPopup('info', `Opened ${notif.company_name} careers page in a new tab.`, 'External Link Opened');
    }
  };

  const handleAdvanceApplicationStage = async (appItem: any) => {
    const order = ['queued', 'applied', 'interview', 'offer'];
    const current = (appItem.status || 'queued').toLowerCase();
    const idx = order.indexOf(current);
    const nextStage = idx >= 0 && idx < order.length - 1 ? order[idx + 1] : 'applied';
    try {
      const { error } = await supabase
        .from('applications')
        .update({ status: nextStage })
        .eq('id', appItem.id);
      if (error) throw error;
      if (typeof loadAllData === 'function' && user?.id) {
        await loadAllData(user.id);
      }
      showPopup(
        'success',
        `Moved ${appItem.company_name} (${appItem.job_title}) to ${nextStage.toUpperCase()}!`,
        'Pipeline Updated'
      );
    } catch (err: any) {
      showPopup('error', err?.message || 'Could not update application stage.');
    }
  };

  const detectDetailsFromJobDescription = (
    jdText: string,
    currentTitle: string,
    setTitleFn: (v: string) => void,
    currentComp: string,
    setCompFn: (v: string) => void,
    currentLoc: string,
    setLocFn: (v: string) => void
  ) => {
    const low = (jdText || '').toLowerCase();
    if (low.length < 35) return;
    const detectedParts: string[] = [];

    if (!currentComp.trim()) {
      const foundCro = WORLDWIDE_CRO_DIRECTORY.find((c) => {
        const shortName = c.name.toLowerCase().split('(')[0].replace(/\bplc\b|\bdrug development\b|\blife sciences\b/g, '').trim();
        return shortName.length >= 3 && low.includes(shortName);
      });
      if (foundCro) {
        setCompFn(foundCro.name);
        detectedParts.push(foundCro.name);
      }
    }

    if (!currentTitle.trim()) {
      const foundRole = CLINICAL_ROLE_OPTIONS.find((r) => low.includes(r.title.toLowerCase()));
      if (foundRole) {
        setTitleFn(foundRole.title);
        detectedParts.push(foundRole.title);
      } else if (low.includes('statistical programmer')) {
        setTitleFn('Statistical Programmer');
        detectedParts.push('Statistical Programmer');
      } else if (low.includes('clinical sas')) {
        setTitleFn('Clinical SAS Programmer');
        detectedParts.push('Clinical SAS Programmer');
      }
    }

    if (!currentLoc.trim()) {
      const foundLoc = WORLDWIDE_LOCATION_OPTIONS.find((l) => {
        const city = l.name.toLowerCase().split('/')[0].split('(')[0].trim();
        return city.length >= 4 && low.includes(city);
      });
      if (foundLoc) {
        setLocFn(foundLoc.name);
        detectedParts.push(foundLoc.name);
      } else if (low.includes('remote')) {
        setLocFn('Global / Overseas Remote');
        detectedParts.push('Remote');
      }
    }

    if (detectedParts.length > 0) {
      showPopup('info', `Auto-detected from JD: ${detectedParts.join(' • ')}`, 'Smart JD Fill ✨');
    }
  };
"""
    pos = active_tab_line.end()
    code = code[:pos] + dynamic_ux_helpers + code[pos:]

# 2. Deduplicate identical (Company + Job Title) cards in Job Alerts feed so duplicate IQVIA/CRO cards collapse cleanly
filter_block_anchor = "const filteredNotifications = notifications.filter((n) => {"
if filter_block_anchor in code and "seenAlertKeys" not in code:
    dedup_init = """const seenAlertKeys = new Set<string>();
            const filteredNotifications = notifications.filter((n) => {"""
    code = code.replace(filter_block_anchor, dedup_init, 1)

    dedup_guard = """if (n.decision === 'dismissed' || n.decision === 'skipped') return false;
              const dedupKey = `${(n.company_name || '').trim().toLowerCase()}::${(n.job_title || '').trim().toLowerCase()}`;
              if (seenAlertKeys.has(dedupKey)) return false;
              seenAlertKeys.add(dedupKey);"""
    code = code.replace("if (n.decision === 'dismissed' || n.decision === 'skipped') return false;", dedup_guard, 1)
    print("Enabled automatic duplicate-alert deduplication in Job Alerts feed.")

# 3. Upgrade "Apply Manually" button on Job Alert cards to run handleSmartApplyAndTrack(notif)
#    (opens resolved posting URL AND logs to Application Board in one click)
manual_btn_re = re.compile(
    r"<button\b[^>]*onClick=\{\(\)\s*=>\s*handleManualApply\(notif\)\}[^>]*>.*?Apply Manually.*?</button>",
    re.DOTALL,
)
if manual_btn_re.search(code):
    code = manual_btn_re.sub(
        r"""<button
                                  type="button"
                                  onClick={() => handleSmartApplyAndTrack(notif)}
                                  className="px-3.5 py-2 rounded-xl border border-pink-200 bg-white text-slate-800 text-xs font-bold hover:bg-pink-50 transition-colors"
                                >
                                  Apply &amp; Track ↗
                                </button>""",
        code,
        count=1,
    )
    print("Upgraded 'Apply Manually' to 1-click 'Apply & Track' with live Application Board sync.")

# 4. Wire Smart JD Auto-Detection into the Analyze & Tailor Resume Job Description textarea
analyze_heading = "Analyze & Tailor Resume"
ah_idx = code.find(analyze_heading)
if ah_idx != -1 and "detectDetailsFromJobDescription" not in code[ah_idx : ah_idx + 3500]:
    analyze_window = code[ah_idx : ah_idx + 3500]
    # Extract the 3 RoleSearchDropdown, CompanySearchDropdown, LocationSearchDropdown bindings in Analyze & Tailor
    role_m = re.search(r"<RoleSearchDropdown\s+value=\{([^}]+)\}\s+onChange=\{\(val\)\s*=>\s*([a-zA-Z0-9_$.]+)\(", analyze_window)
    comp_m = re.search(r"<CompanySearchDropdown\s+value=\{([^}]+)\}\s+onChange=\{\(val\)\s*=>\s*([a-zA-Z0-9_$.]+)\(", analyze_window)
    loc_m = re.search(r"<LocationSearchDropdown\s+value=\{([^}]+)\}\s+onChange=\{\(val\)\s*=>\s*([a-zA-Z0-9_$.]+)\(", analyze_window)
    jd_ta_m = re.search(
        r'<textarea\b[^>]*placeholder="Paste the full job description here\.\.\."[^>]*/>',
        analyze_window,
        re.DOTALL,
    )
    if role_m and comp_m and loc_m and jd_ta_m:
        t_val, t_set = role_m.group(1).strip(), role_m.group(2).strip()
        c_val, c_set = comp_m.group(1).strip(), comp_m.group(2).strip()
        l_val, l_set = loc_m.group(1).strip(), loc_m.group(2).strip()
        orig_jd_ta = jd_ta_m.group(0)

        jd_chg_m = re.search(r"onChange=\{\(([^)]+)\)\s*=>\s*([^}]+)\}", orig_jd_ta)
        if jd_chg_m:
            ev_param = jd_chg_m.group(1).strip()
            orig_body = jd_chg_m.group(2).strip()
            new_jd_ta = orig_jd_ta.replace(
                jd_chg_m.group(0),
                f"onChange={{({ev_param}) => {{ {orig_body}; detectDetailsFromJobDescription({ev_param}.target.value, {t_val}, {t_set}, {c_val}, {c_set}, {l_val}, {l_set}); }}}}",
                1,
            )
            code = code[:ah_idx] + analyze_window.replace(orig_jd_ta, new_jd_ta, 1) + code[ah_idx + 3500 :]
            print("Wired Smart JD Auto-Detection into Analyze & Tailor Resume.")

# 5. Add "Draft Referral" quick action on every card in CRO Directory
cro_toggle_btn = "onClick={() => handleToggleCroTarget(cro.name)}"
idx_cro_btn = code.find(cro_toggle_btn)
if idx_cro_btn != -1 and "Draft Referral" not in code[idx_cro_btn : idx_cro_btn + 650]:
    close_cro_btn = code.find("</button>", idx_cro_btn)
    if close_cro_btn != -1:
        insert_pos = close_cro_btn + len("</button>")
        referral_jump_btn = r"""
                            <button
                              type="button"
                              onClick={() => {
                                setActiveTab('companies' as any);
                                showPopup('info', `Switched to Company Board — select ${cro.name} to generate a custom referral message!`, 'Referral Ready');
                              }}
                              className="px-3 py-2 rounded-xl border border-pink-200 bg-pink-50/70 text-pink-800 text-xs font-bold hover:bg-pink-100 shrink-0 transition-colors"
                            >
                              🤝 Referral
                            </button>"""
        code = code[:insert_pos] + referral_jump_btn + code[insert_pos:]
        print("Added 1-click Referral quick action to CRO Directory cards.")

# 6. Add 1-Click "Advance Stage ->" action on Application Board cards
kanban_tab_m = re.search(r"\{\s*activeTab\s*===\s*['\"]kanban['\"]\s*&&\s*\(", code)
if kanban_tab_m and "handleAdvanceApplicationStage" not in code[kanban_tab_m.start() : kanban_tab_m.start() + 4500]:
    k_window = code[kanban_tab_m.start() : kanban_tab_m.start() + 4500]
    # Look for applications.filter(...).map((app) => or similar
    app_map_m = re.search(r"\.map\(\(\s*([a-zA-Z0-9_]+)\s*(?::\s*any)?\)\s*=>", k_window)
    if app_map_m:
        app_var = app_map_m.group(1)
        title_render = f"{{{app_var}.job_title}}"
        tr_idx = k_window.find(title_render)
        if tr_idx != -1:
            end_p = k_window.find("</p>", tr_idx)
            if end_p != -1:
                ins_k = end_p + len("</p>")
                advance_btn_jsx = f"""
                                  {{({app_var}.status || '').toLowerCase() !== 'offer' && (
                                    <button
                                      type="button"
                                      onClick={{() => handleAdvanceApplicationStage({app_var})}}
                                      className="mt-2 inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 border border-indigo-200 text-[11px] font-bold hover:bg-indigo-100 transition-colors"
                                    >
                                      Advance Stage →
                                    </button>
                                  )}}"""
                k_window = k_window[:ins_k] + advance_btn_jsx + k_window[ins_k:]
                code = code[: kanban_tab_m.start()] + k_window + code[kanban_tab_m.start() + 4500 :]
                print("Added 1-click 'Advance Stage ->' button to Application Board cards.")

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

page_file.write_text(code, encoding="utf-8")
print("SUCCESS: All dynamic job-applicant UX improvements applied to Zehra Studio!")
