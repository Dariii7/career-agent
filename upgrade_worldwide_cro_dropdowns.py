import re
import shutil
from pathlib import Path

frontend_page = Path(r"C:\Users\FATHIMA\OneDrive\Desktop\Documents\Desktop\career-agent\frontend\app\page.tsx")
shutil.copy2(frontend_page, frontend_page.with_suffix(".tsx.worldwide_dropdown.bak"))
code = frontend_page.read_text(encoding="utf-8")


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


# 1. Ensure useRef is imported from 'react'
react_imp = re.search(r"import\s+\{([^}]+)\}\s+from\s+['\"]react['\"];?", code)
if react_imp and "useRef" not in react_imp.group(1):
    items = [x.strip() for x in react_imp.group(1).split(",") if x.strip()]
    items.append("useRef")
    code = code[: react_imp.start()] + f"import {{ {', '.join(items)} }} from 'react';" + code[react_imp.end() :]

# 2. Inject WORLDWIDE_CRO_DIRECTORY (60 Global CROs) + Reusable CompanySearchDropdown Component
if "WORLDWIDE_CRO_DIRECTORY" not in code:
    export_match = re.search(r"export\s+default\s+function\s+", code)
    if not export_match:
        raise RuntimeError("Could not find 'export default function' in frontend/app/page.tsx")

    worldwide_cro_and_component = r"""
interface WorldwideCroItem {
  name: string;
  category: string;
  regions: string[];
  locations: string[];
  focus: string;
  careersUrl: string;
}

const WORLDWIDE_CRO_DIRECTORY: WorldwideCroItem[] = [
  // TIER-1 GLOBAL CROs
  { name: 'IQVIA', category: 'Tier-1 Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical SAS, CDISC SDTM/ADaM, Biostatistics, Real-World Evidence', careersUrl: 'https://jobs.iqvia.com/en/search-jobs/SAS/24443/1' },
  { name: 'Parexel', category: 'Tier-1 Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Statistical Programming, SAS Enterprise Guide, Phase I-IV Clinical Trials', careersUrl: 'https://jobs.parexel.com/en/search-jobs/SAS' },
  { name: 'ICON plc', category: 'Tier-1 Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'Ireland & USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biometrics, SDTM/ADaM Dataset Programming, TLF Validation', careersUrl: 'https://careers.iconplc.com/jobs?keywords=SAS' },
  { name: 'Syneos Health', category: 'Tier-1 Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'USA & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical Data Management, Statistical Programming, Oncology Biometrics', careersUrl: 'https://www.syneoshealth.com/careers' },
  { name: 'Fortrea', category: 'Tier-1 Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical Pharmacology, SAS Macros, CDISC Standards, Regulatory Submissions', careersUrl: 'https://careers.fortrea.com/global/en/search-results?keywords=SAS' },
  { name: 'PPD (Thermo Fisher)', category: 'Tier-1 Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics & Programming, Global Clinical Trial Analytics', careersUrl: 'https://jobs.thermofisher.com/global/en/search-results?keywords=Statistical%20Programmer' },
  { name: 'Labcorp Drug Development', category: 'Tier-1 Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Central Lab Data, Clinical SAS Programming, Biomarker Analytics', careersUrl: 'https://careers.labcorp.com/global/en/search-results?keywords=SAS' },
  { name: 'Medpace', category: 'Full-Service Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Bengaluru', 'Mumbai / Pune / NCR', 'USA & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Phase I-IV Biometrics, SAS Programming, Medical Device & Pharma Trials', careersUrl: 'https://careers.medpace.com/' },
  { name: 'Charles River Laboratories', category: 'Preclinical & Clinical CRO', regions: ['USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['USA & Canada', 'UK & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Safety Assessment, Biostatistics & Regulatory Data Programming', careersUrl: 'https://jobs.criver.com/' },
  { name: 'WuXi Clinical (WuXi AppTec)', category: 'Global & APAC CRO', regions: ['USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['USA', 'Europe', 'China & APAC', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Global Biometrics, Statistical Programming & Multi-Regional Trials', careersUrl: 'https://www.wuxiclinical.com/careers/' },

  // SPECIALTY BIOMETRICS & STATISTICAL PROGRAMMING CROs
  { name: 'Cytel', category: 'Biometrics & Trial Design CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'USA & Switzerland', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Adaptive Clinical Trials, Statistical Programming, Biostatistical Consulting', careersUrl: 'https://www.cytel.com/careers' },
  { name: 'Phastar', category: 'Specialist Biometrics CRO', regions: ['UK/Europe', 'USA/NA', 'APAC', 'Remote'], locations: ['UK & Europe', 'USA', 'Australia', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Pure-Play Biometrics, SAS & R Statistical Programming, CDISC', careersUrl: 'https://phastar.com/careers' },
  { name: 'Quanticate', category: 'Biometrics & Data CRO', regions: ['India', 'UK/Europe', 'USA/NA', 'Remote'], locations: ['Bengaluru', 'UK & Europe', 'USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Centralized Biometrics, Clinical SAS Programming, Pharmacovigilance', careersUrl: 'https://www.quanticate.com/careers' },
  { name: 'Ephicacy', category: 'Biometrics Specialist CRO', regions: ['India', 'USA/NA', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'USA & Canada', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Pure-Play Clinical SAS Programming, CDISC SDTM/ADaM, R & Python Biometrics', careersUrl: 'https://www.ephicacy.com/careers/' },
  { name: 'Veristat', category: 'Scientific-Minded CRO', regions: ['USA/NA', 'UK/Europe', 'Remote'], locations: ['USA & Canada', 'UK & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics, Statistical Programming, FDA/EMA Regulatory Submissions', careersUrl: 'https://www.veristat.com/careers' },
  { name: 'Exploristics', category: 'Biostatistics & Simulation CRO', regions: ['UK/Europe', 'Remote'], locations: ['UK & Ireland', 'Europe', 'Global / Overseas Remote'], focus: 'Clinical Trial Simulation, Statistical Programming & Data Science', careersUrl: 'https://exploristics.com/careers/' },
  { name: 'Everest Clinical Research', category: 'Full-Service Biometrics CRO', regions: ['USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Canada & USA', 'Europe', 'China', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics, SAS Programming, CDISC & EDC Data Management', careersUrl: 'https://www.everestclinical.com/careers/' },
  { name: 'Instat Consulting', category: 'Biometrics & SAS CRO', regions: ['USA/NA', 'Remote'], locations: ['USA', 'Global / Overseas Remote'], focus: 'Statistical Programming, SDTM/ADaM Conversion, ISS/ISE Pooling', careersUrl: 'https://www.instatconsulting.com/' },

  // UK & EUROPEAN CROs
  { name: 'PSI CRO', category: 'Swiss Global CRO', regions: ['UK/Europe', 'USA/NA', 'APAC', 'Remote'], locations: ['Switzerland & Europe', 'UK', 'USA', 'APAC', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Oncology & Infectious Disease Clinical Trials, Biometrics & SAS', careersUrl: 'https://www.psi-cro.com/careers/' },
  { name: 'Ergomed', category: 'UK & European Specialty CRO', regions: ['UK/Europe', 'USA/NA', 'APAC', 'Remote'], locations: ['UK & Europe', 'USA', 'APAC', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Oncology, Rare Disease, Pharmacovigilance & Statistical Programming', careersUrl: 'https://ergomedplc.com/careers/' },
  { name: 'TFS HealthScience', category: 'European Mid-Size CRO', regions: ['UK/Europe', 'USA/NA', 'Remote'], locations: ['Sweden & Europe', 'UK', 'USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Dermatology, Ophthalmology, Oncology Biometrics & SAS', careersUrl: 'https://tfscro.com/careers/' },
  { name: 'Simbec-Orion', category: 'UK & European Boutique CRO', regions: ['UK/Europe', 'USA/NA', 'Remote'], locations: ['UK & France', 'Europe', 'USA', 'Overseas / Relocation'], focus: 'Rare Disease & Oncology Phase I-III Biometrics, SAS Programming', careersUrl: 'https://www.simbecorion.com/careers/' },
  { name: 'SGS Clinical Research', category: 'European Testing & CRO', regions: ['UK/Europe', 'USA/NA', 'Remote'], locations: ['Switzerland & Belgium', 'Europe', 'North America', 'Overseas / Relocation'], focus: 'Early Phase Clinical Trials, Biometrics & Data Management', careersUrl: 'https://www.sgs.com/en/careers' },
  { name: 'Aixial Group', category: 'European Clinical CRO', regions: ['UK/Europe', 'Remote'], locations: ['France, UK & Belgium', 'Czechia', 'Europe', 'Overseas / Relocation'], focus: 'Biostatistics, SAS Statistical Programming, Clinical Data Operations', careersUrl: 'https://www.aixialgroup.com/careers/' },
  { name: 'Venn Life Sciences', category: 'European Clinical Consultancy', regions: ['UK/Europe', 'Remote'], locations: ['UK, Ireland & Netherlands', 'France', 'Overseas / Relocation'], focus: 'Early & Late Phase Biometrics, Statistical Analysis & PK/PD', careersUrl: 'https://www.vennlifesciences.com/' },
  { name: 'KCR', category: 'European & US CRO', regions: ['UK/Europe', 'USA/NA', 'Remote'], locations: ['Germany, Poland & UK', 'USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Cardiovascular, Oncology & CNS Biometrics & Trial Execution', careersUrl: 'https://www.kcrcro.com/careers/' },
  { name: 'Richmond Pharmacology', category: 'UK Early-Phase CRO', regions: ['UK/Europe'], locations: ['London (UK)', 'Overseas / Relocation'], focus: 'Phase I Clinical Pharmacology, Cardiac Safety & SAS Reporting', careersUrl: 'https://www.richmondpharmacology.com/careers' },
  { name: 'Keyrus Life Science', category: 'Connected CRO (EU & NA)', regions: ['UK/Europe', 'USA/NA', 'Remote'], locations: ['France, Belgium & Switzerland', 'Canada & USA', 'Global / Overseas Remote'], focus: 'Clinical Data Science, SAS/R Biometrics & RWE Analytics', careersUrl: 'https://keyrus.com/careers' },

  // NORTH AMERICAN & GLOBAL MID-SIZE CROs
  { name: 'Worldwide Clinical Trials', category: 'Full-Service Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'CNS, Cardiovascular & Oncology Statistical Programming, CDISC Compliance', careersUrl: 'https://www.worldwide.com/careers/' },
  { name: 'Precision for Medicine', category: 'Biomarker & Oncology CRO', regions: ['USA/NA', 'UK/Europe', 'Remote'], locations: ['USA', 'UK & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Translational Informatics, Oncology Biometrics & SAS Programming', careersUrl: 'https://www.precisionformedicine.com/careers/' },
  { name: 'Premier Research', category: 'Biotech-Focused Global CRO', regions: ['USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['USA', 'UK & Europe', 'APAC', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Rare Disease, Pediatrics & CNS Biostatistics & SAS Programming', careersUrl: 'https://premier-research.com/careers/' },
  { name: 'Allucent', category: 'Global Biotech CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Bengaluru', 'USA', 'UK & Europe', 'APAC', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical Pharmacology, Biometrics & Statistical Programming', careersUrl: 'https://www.allucent.com/careers' },
  { name: 'Emmes', category: 'Public Health & Clinical CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Bengaluru', 'USA & Canada', 'UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Ophthalmology, Vaccine, Cell/Gene Therapy Biostatistics & SAS', careersUrl: 'https://emmes.com/careers/' },
  { name: 'Rho', category: 'Full-Service US CRO', regions: ['USA/NA', 'Remote'], locations: ['USA', 'Global / Overseas Remote'], focus: 'Federal & Commercial Clinical Trials, Statistical Programming & CDISC', careersUrl: 'https://www.rhoworld.com/careers/' },
  { name: 'Advanced Clinical', category: 'Global CRO & FSP', regions: ['USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['USA', 'UK & Europe', 'APAC', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'FSP Biometrics, Clinical SAS Programming & Data Management', careersUrl: 'https://www.advancedclinical.com/careers' },
  { name: 'Alimentiv', category: 'GI & Specialty Global CRO', regions: ['USA/NA', 'UK/Europe', 'Remote'], locations: ['Canada & USA', 'UK & Europe', 'Global / Overseas Remote'], focus: 'Gastroenterology Clinical Trials, Medical Imaging & Biometrics', careersUrl: 'https://alimentiv.com/careers/' },
  { name: 'Atlantic Research Group', category: 'Rare Disease CRO', regions: ['USA/NA', 'UK/Europe', 'Remote'], locations: ['USA', 'UK & Europe', 'Global / Overseas Remote'], focus: 'Orphan Drug & Oncology Biometrics, Statistical Programming', careersUrl: 'https://www.atlanticresearchgroup.com/careers' },

  // APAC, INDIA & CLINICAL TECH CROs
  { name: 'Novotech', category: 'APAC & Global Biotech CRO', regions: ['India', 'APAC', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'Australia & APAC', 'USA & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biotech Clinical Trials, Statistical Programming, SDTM/ADaM Validation', careersUrl: 'https://novotech-cro.com/careers' },
  { name: 'George Clinical', category: 'Academic & Scientific CRO', regions: ['India', 'APAC', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'Australia & APAC', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Renal, Cardiovascular & Oncology Clinical Trials, Biometrics', careersUrl: 'https://www.georgeclinical.com/careers' },
  { name: 'Tigermed', category: 'APAC & Global CRO', regions: ['India', 'APAC', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Bengaluru', 'Mumbai / Pune / NCR', 'China & APAC', 'USA & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biometrics, Statistical Analysis, Multi-Regional Clinical Trials', careersUrl: 'https://www.tigermedgrp.com/careers' },
  { name: 'Caidya', category: 'Mid-Size Global CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'USA', 'Europe & China', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Hematology/Oncology Biometrics, Clinical SAS & Data Standardization', careersUrl: 'https://www.caidya.com/careers/' },
  { name: 'ClinChoice', category: 'Global Life Sciences CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'USA & UK', 'China & Japan', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics, Clinical SAS Programming, Regulatory & Safety Analytics', careersUrl: 'https://clinchoice.com/careers/' },
  { name: 'Navitas Life Sciences', category: 'Clinical & Regulatory CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'USA, UK & Germany', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biometrics, Statistical Programming, Pharmacovigilance & Regulatory Data', careersUrl: 'https://www.navitaslifesciences.com/careers' },
  { name: 'Syngene International', category: 'CRO & CDMO Hub', regions: ['India'], locations: ['Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR'], focus: 'Clinical Development, Biometrics, SAS Statistical Programming', careersUrl: 'https://www.syngeneintl.com/careers/' },
  { name: 'Clario', category: 'Clinical Endpoint Tech CRO', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'USA, UK & Germany', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'eCOA, Cardiac Safety & Imaging Clinical Data Analytics, SAS Reporting', careersUrl: 'https://clario.com/careers/' },
  { name: 'Veeva Systems', category: 'Clinical Cloud & Data', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Bengaluru', 'Hyderabad', 'USA & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Veeva Vault EDC/CDMS, Clinical Data Standards & Trial Analytics', careersUrl: 'https://careers.veeva.com/' },
  { name: 'Medidata (Dassault Systèmes)', category: 'Clinical Trial Cloud', regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'], locations: ['Mumbai / Pune / NCR', 'USA & UK', 'France & Japan', 'Global / Overseas Remote'], focus: 'Rave EDC, Clinical Data Analytics & Statistical Computing', careersUrl: 'https://www.medidata.com/en/careers/' },
  { name: 'MaxisIT', category: 'Clinical Data Analytics Platform', regions: ['India', 'USA/NA', 'Remote'], locations: ['Chennai', 'Bengaluru', 'USA', 'Global / Overseas Remote'], focus: 'Clinical Data Lake, SDTM/ADaM Automation, Statistical Computing Environments', careersUrl: 'https://www.maxisit.com/careers/' },
  { name: 'Eurofins Clinical', category: 'Global BioPharma Testing & CRO', regions: ['India', 'UK/Europe', 'USA/NA', 'Remote'], locations: ['Bengaluru', 'France, Germany & UK', 'USA', 'Overseas / Relocation'], focus: 'Bioanalytical & Clinical Trial Data Management, SAS Reporting', careersUrl: 'https://careers.eurofins.com/' },

  // FSP BIOMETRICS PARTNERS & GLOBAL PHARMA R&D CENTERS
  { name: 'Cognizant Life Sciences', category: 'FSP Biometrics Partner', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'USA & UK', 'Overseas / Relocation'], focus: 'FSP Statistical Programming for Top-10 Pharma, Base SAS & Macros', careersUrl: 'https://careers.cognizant.com/global-en/' },
  { name: 'TCS Life Sciences', category: 'FSP Biometrics Partner', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'USA & UK', 'Overseas / Relocation'], focus: 'Clinical Data Management, Statistical Programming, Regulatory Submissions', careersUrl: 'https://www.tcs.com/careers' },
  { name: 'Accenture Life Sciences', category: 'FSP Clinical Data Partner', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Mumbai / Pune / NCR', 'USA & Europe', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Clinical Data Engineering, SAS/R Biometrics, RWE Analytics', careersUrl: 'https://www.accenture.com/in-en/careers' },
  { name: 'Infosys Life Sciences', category: 'FSP Biometrics Partner', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'Thiruvananthapuram', 'USA & Europe', 'Overseas / Relocation'], focus: 'Clinical Trial Analytics, CDISC SDTM/ADaM Programming', careersUrl: 'https://www.infosys.com/careers/' },
  { name: 'Wipro Life Sciences', category: 'FSP Biometrics Partner', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Bengaluru', 'Hyderabad', 'USA & UK', 'Overseas / Relocation'], focus: 'Biometrics FSP, Statistical Programming & Regulatory Data', careersUrl: 'https://careers.wipro.com/' },
  { name: 'Pfizer (Global Biometrics)', category: 'Pharma R&D Center', regions: ['India', 'USA/NA', 'UK/Europe', 'Remote'], locations: ['Chennai', 'Mumbai / Pune / NCR', 'USA & UK', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Global Biometrics & Data Management, Statistical Programming, CDISC', careersUrl: 'https://www.pfizer.com/about/careers' },
  { name: 'Novartis Biometrics', category: 'Pharma R&D Center', regions: ['India', 'UK/Europe', 'USA/NA', 'Remote'], locations: ['Hyderabad', 'Switzerland & UK', 'USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Global Drug Development Biometrics, SAS & R Statistical Programming', careersUrl: 'https://www.novartis.com/careers' },
  { name: 'Roche / Genentech Biometrics', category: 'Pharma R&D Center', regions: ['UK/Europe', 'USA/NA', 'India', 'Remote'], locations: ['Switzerland & Germany', 'USA & UK', 'India', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Product Development Data Sciences, Oncology Biometrics & SAS', careersUrl: 'https://careers.roche.com/' },
  { name: 'AstraZeneca Biometrics', category: 'Pharma R&D Center', regions: ['India', 'UK/Europe', 'USA/NA', 'Remote'], locations: ['Chennai', 'Bengaluru', 'UK & Sweden', 'USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Oncology & BioPharma Biometrics, Statistical Programming', careersUrl: 'https://careers.astrazeneca.com/' },
  { name: 'Sanofi Biometrics', category: 'Pharma R&D Center', regions: ['India', 'UK/Europe', 'USA/NA', 'Remote'], locations: ['Hyderabad', 'France & UK', 'USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Global Biostatistics & Programming, Vaccine & Immunology Trials', careersUrl: 'https://jobs.sanofi.com/' },
  { name: 'GSK (Global Capability Center)', category: 'Pharma R&D Center', regions: ['India', 'UK/Europe', 'USA/NA', 'Remote'], locations: ['Bengaluru', 'Mumbai / Pune / NCR', 'UK & USA', 'Global / Overseas Remote', 'Overseas / Relocation'], focus: 'Biostatistics, Clinical Programming, Vaccine & Specialty Medicine Trials', careersUrl: 'https://www.gsk.com/en-gb/careers/' },
];

interface CompanySearchDropdownProps {
  value: string;
  onChange: (val: string) => void;
  onSelectCompany?: (companyName: string) => void;
  placeholder?: string;
  allowAllOption?: boolean;
  allLabel?: string;
  selectedCompanies?: string[];
  multiAddMode?: boolean;
  extraOptions?: string[];
}

function CompanySearchDropdown({
  value,
  onChange,
  onSelectCompany,
  placeholder = 'Type or select any worldwide CRO...',
  allowAllOption = false,
  allLabel = 'All Companies',
  selectedCompanies = [],
  multiAddMode = false,
  extraOptions = [],
}: CompanySearchDropdownProps) {
  const [open, setOpen] = useState(false);
  const [dropdownSearch, setDropdownSearch] = useState('');
  const [regionTab, setRegionTab] = useState<string>('All World');
  const wrapperRef = useRef<HTMLDivElement | null>(null);
  const innerInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    const handleOutside = (e: MouseEvent) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, []);

  const mergedDirectory: WorldwideCroItem[] = [...WORLDWIDE_CRO_DIRECTORY];
  const knownLower = new Set(mergedDirectory.map((c) => c.name.toLowerCase()));
  for (const extra of extraOptions) {
    const clean = (extra || '').trim();
    if (clean && !knownLower.has(clean.toLowerCase())) {
      knownLower.add(clean.toLowerCase());
      mergedDirectory.push({
        name: clean,
        category: 'Active Alert Company',
        regions: ['India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'],
        locations: ['Global'],
        focus: 'Clinical SAS / Biometrics',
        careersUrl: '#',
      });
    }
  }

  const activeQuery = (dropdownSearch || (value === 'ALL' ? '' : value)).trim().toLowerCase();

  // Live match detection as the user types directly in the box
  const exactMatch =
    value && value !== 'ALL'
      ? mergedDirectory.find((c) => c.name.toLowerCase() === value.trim().toLowerCase())
      : undefined;
  const prefixOrPartialMatch =
    !exactMatch && value && value !== 'ALL' && value.trim().length >= 2
      ? mergedDirectory.find((c) => c.name.toLowerCase().includes(value.trim().toLowerCase()))
      : undefined;

  const filteredList = mergedDirectory.filter((item) => {
    const matchesRegion =
      regionTab === 'All World' || item.regions.includes(regionTab);
    const matchesQuery =
      !activeQuery ||
      item.name.toLowerCase().includes(activeQuery) ||
      item.category.toLowerCase().includes(activeQuery) ||
      item.locations.some((l) => l.toLowerCase().includes(activeQuery)) ||
      item.focus.toLowerCase().includes(activeQuery);
    return matchesRegion && matchesQuery;
  });

  const selectedLower = new Set(selectedCompanies.map((s) => s.toLowerCase()));

  const handlePick = (name: string) => {
    if (onSelectCompany) {
      onSelectCompany(name);
    }
    if (multiAddMode) {
      onChange('');
      setDropdownSearch('');
    } else {
      onChange(name);
      setDropdownSearch('');
      setOpen(false);
    }
  };

  return (
    <div ref={wrapperRef} className="relative w-full max-w-full min-w-0">
      <div className="flex items-center w-full max-w-full min-w-0 rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500 transition-all shadow-2xs">
        <span className="pl-3 pr-1.5 text-slate-400 text-xs select-none">🔍</span>
        <input
          type="text"
          value={value === 'ALL' ? '' : value}
          onFocus={() => setOpen(true)}
          onChange={(e) => {
            onChange(e.target.value);
            setDropdownSearch('');
            if (!open) setOpen(true);
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault();
              if (exactMatch) {
                handlePick(exactMatch.name);
              } else if (prefixOrPartialMatch && filteredList.length === 1) {
                handlePick(prefixOrPartialMatch.name);
              } else if (value.trim() && value !== 'ALL') {
                handlePick(value.trim());
              }
            }
          }}
          placeholder={allowAllOption && value === 'ALL' ? allLabel : placeholder}
          className="w-full min-w-0 flex-1 py-2 px-1.5 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && value !== 'ALL' && (
          <button
            type="button"
            onClick={() => {
              onChange(allowAllOption ? 'ALL' : '');
              setDropdownSearch('');
            }}
            title="Clear"
            className="px-2 text-slate-400 hover:text-rose-600 text-sm font-bold"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            const next = !open;
            setOpen(next);
            if (next) {
              setTimeout(() => innerInputRef.current?.focus(), 40);
            }
          }}
          aria-label="Toggle worldwide CRO dropdown"
          className="px-3 py-2 border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 hover:text-indigo-700 rounded-r-xl text-xs font-bold shrink-0 transition-colors"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {/* LIVE TYPING MATCH STATUS PILL */}
      {value && value !== 'ALL' && value.trim().length > 0 && (
        <div className="mt-1 flex flex-wrap items-center justify-between gap-1 text-[11px]">
          {exactMatch ? (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
              ✓ Matched CRO: <strong>{exactMatch.name}</strong> ({exactMatch.category})
            </span>
          ) : prefixOrPartialMatch ? (
            <button
              type="button"
              onClick={() => handlePick(prefixOrPartialMatch.name)}
              className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 font-semibold hover:bg-indigo-100"
            >
              ↳ Closest CRO match: <strong>{prefixOrPartialMatch.name}</strong> (Click to select)
            </button>
          ) : (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200 font-medium">
              Custom company: &ldquo;{value.trim()}&rdquo;
            </span>
          )}
        </div>
      )}

      {/* SEARCHABLE WORLDWIDE CRO DROPDOWN PANEL */}
      {open && (
        <div className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden max-w-full">
          {/* Search bar INSIDE the dropdown */}
          <div className="p-2.5 bg-slate-50 border-b border-slate-200 space-y-2">
            <input
              ref={innerInputRef}
              type="text"
              value={dropdownSearch}
              onChange={(e) => setDropdownSearch(e.target.value)}
              placeholder={`Search ${mergedDirectory.length} worldwide CROs by name, country, or skill...`}
              className="w-full px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
            />
            <div className="flex flex-wrap gap-1">
              {['All World', 'India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'].map((reg) => (
                <button
                  key={reg}
                  type="button"
                  onClick={() => setRegionTab(reg)}
                  className={`px-2 py-0.5 rounded-full text-[10px] font-bold border transition-colors ${
                    regionTab === reg
                      ? 'bg-indigo-600 text-white border-indigo-600'
                      : 'bg-white text-slate-600 border-slate-200 hover:bg-indigo-50'
                  }`}
                >
                  {reg}
                </button>
              ))}
            </div>
          </div>

          <div className="max-h-60 overflow-y-auto divide-y divide-slate-100">
            {allowAllOption && (
              <button
                type="button"
                onClick={() => handlePick('ALL')}
                className="w-full text-left px-3.5 py-2 text-xs font-bold text-indigo-700 bg-indigo-50/40 hover:bg-indigo-50 flex items-center justify-between"
              >
                <span>{allLabel}</span>
                {value === 'ALL' && <span>✓</span>}
              </button>
            )}

            {filteredList.length === 0 ? (
              <div className="p-3 text-xs text-slate-500 text-center space-y-1.5">
                <p>No listed CRO matched &ldquo;{activeQuery}&rdquo; in {regionTab}.</p>
                {activeQuery && (
                  <button
                    type="button"
                    onClick={() => handlePick((dropdownSearch || value).trim())}
                    className="px-3 py-1 rounded-lg bg-indigo-600 text-white text-xs font-bold hover:bg-indigo-700"
                  >
                    + Use &ldquo;{(dropdownSearch || value).trim()}&rdquo;
                  </button>
                )}
              </div>
            ) : (
              filteredList.map((cro) => {
                const isAlreadySelected =
                  selectedLower.has(cro.name.toLowerCase()) ||
                  (!multiAddMode && value.toLowerCase() === cro.name.toLowerCase());
                return (
                  <button
                    key={cro.name}
                    type="button"
                    onClick={() => handlePick(cro.name)}
                    className="w-full text-left px-3.5 py-2 hover:bg-indigo-50/70 transition-colors flex items-start justify-between gap-2"
                  >
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        <span className="text-xs font-bold text-slate-900">{cro.name}</span>
                        <span className="text-[10px] font-semibold px-1.5 py-0.2 rounded bg-slate-100 text-slate-600">
                          {cro.category}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500 truncate mt-0.5">
                        {cro.locations.slice(0, 4).join(' • ')}
                      </p>
                    </div>
                    <span
                      className={`text-[11px] font-bold shrink-0 px-2 py-0.5 rounded-full ${
                        isAlreadySelected
                          ? 'bg-emerald-100 text-emerald-700'
                          : 'bg-slate-100 text-slate-600'
                      }`}
                    >
                      {isAlreadySelected ? '✓ Selected' : '+ Select'}
                    </span>
                  </button>
                );
              })
            )}
          </div>
        </div>
      )}
    </div>
  );
}

"""
    code = code[: export_match.start()] + worldwide_cro_and_component + code[export_match.start() :]

# 3. Point CRO_DIRECTORY_LIST and CRO_LOCATION_OPTIONS to the 60 Worldwide CROs
old_cro_list_re = re.compile(
    r"const CRO_DIRECTORY_LIST:\s*Array<\{.*?\}>\s*=\s*\[.*?\];",
    re.DOTALL,
)
if old_cro_list_re.search(code):
    code = old_cro_list_re.sub("const CRO_DIRECTORY_LIST = WORLDWIDE_CRO_DIRECTORY;", code, count=1)

old_loc_opts_re = re.compile(r"const CRO_LOCATION_OPTIONS\s*=\s*\[.*?\];", re.DOTALL)
new_loc_opts = """const CRO_LOCATION_OPTIONS = [
    'All Locations',
    'Chennai',
    'Bengaluru',
    'Hyderabad',
    'Thiruvananthapuram',
    'Mumbai / Pune / NCR',
    'USA & UK',
    'USA & Europe',
    'UK & Europe',
    'Australia & APAC',
    'Global / Overseas Remote',
    'Overseas / Relocation',
  ];"""
if old_loc_opts_re.search(code):
    code = old_loc_opts_re.sub(new_loc_opts, code, count=1)

# 4. Fix Top Command Bar placement & styling so it is never cut off at the top
old_cmd_re = re.compile(
    r"\{\s*/\*\s*TOP 1-CLICK CAREER COMMAND BAR\s*\*/\s*\}.*?</div>\s*</div>\s*\n",
    re.DOTALL,
)
if old_cmd_re.search(code):
    code = old_cmd_re.sub("", code, count=1)

# 5. Replace Job Alerts native <select value={alertCompanyFilter}> with CompanySearchDropdown
old_alert_select_re = re.compile(
    r"<select\s+value=\{alertCompanyFilter\}.*?</select>",
    re.DOTALL,
)
new_alert_dropdown = r"""<CompanySearchDropdown
                    value={alertCompanyFilter}
                    onChange={(val) => setAlertCompanyFilter(val || 'ALL')}
                    allowAllOption={true}
                    allLabel={`All Companies (${notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length})`}
                    placeholder="Type or pick any worldwide CRO..."
                    extraOptions={notifications.map((n) => n.company_name).filter(Boolean)}
                  />"""
if old_alert_select_re.search(code):
    code = old_alert_select_re.sub(new_alert_dropdown, code, count=1)

# 6. Replace Resume & Profile overflowing <select> block with bounded CompanySearchDropdown + Deduplicate + Clean Chips
old_profile_picker_re = re.compile(
    r"\{\s*/\*\s*INTERACTIVE COMPANY DROPDOWN \+ ONE-CLICK PRESETS \+ REMOVABLE CHIPS\s*\*/\s*\}.*?</div>\s*(?=<textarea)",
    re.DOTALL,
)
new_profile_picker = r"""{/* SEARCHABLE WORLDWIDE CRO DROPDOWN + ONE-CLICK PRESETS + CLEAN DEDUPLICATED CHIPS */}
                  <div className="space-y-2.5 mb-2.5 p-3.5 rounded-xl bg-slate-50 border border-slate-200 w-full max-w-full min-w-0">
                    <CompanySearchDropdown
                      value={profileDropdownCompany}
                      onChange={(val) => setProfileDropdownCompany(val)}
                      onSelectCompany={(compName) => addCompanyToTargetList(compName)}
                      multiAddMode={true}
                      selectedCompanies={(targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean)}
                      placeholder="Type to match or open dropdown of 60 worldwide CROs..."
                    />

                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="text-[11px] font-bold text-slate-400 mr-1">Quick Add:</span>
                      <button
                        type="button"
                        onClick={() => applyCompanyPresetGroup('tier1')}
                        className="px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 border border-indigo-200 text-[11px] font-bold hover:bg-indigo-100"
                      >
                        + Tier-1 CROs
                      </button>
                      <button
                        type="button"
                        onClick={() => applyCompanyPresetGroup('chennai')}
                        className="px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 border border-emerald-200 text-[11px] font-bold hover:bg-emerald-100"
                      >
                        + Chennai Hubs
                      </button>
                      <button
                        type="button"
                        onClick={() => applyCompanyPresetGroup('all')}
                        className="px-2.5 py-1 rounded-lg bg-slate-200/80 text-slate-700 text-[11px] font-bold hover:bg-slate-200"
                      >
                        + All {WORLDWIDE_CRO_DIRECTORY.length} World CROs
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          const aliasMap: Record<string, string> = {
                            'icon': 'ICON plc',
                            'labcorp': 'Labcorp Drug Development',
                            'ppd thermo fisher': 'PPD (Thermo Fisher)',
                            'navitas lifesciences': 'Navitas Life Sciences',
                            'worldwide clinical trials': 'Worldwide Clinical Trials',
                          };
                          const raw = (targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean);
                          const seen = new Set<string>();
                          const cleaned: string[] = [];
                          for (const item of raw) {
                            const canonical = aliasMap[item.toLowerCase()] || item;
                            if (!seen.has(canonical.toLowerCase())) {
                              seen.add(canonical.toLowerCase());
                              cleaned.push(canonical);
                            }
                          }
                          setTargetCompaniesInput(cleaned.join(', '));
                          showPopup('success', `Cleaned & deduplicated to ${cleaned.length} unique CROs!`, 'List Cleaned');
                        }}
                        className="px-2.5 py-1 rounded-lg bg-amber-50 text-amber-800 border border-amber-200 text-[11px] font-bold hover:bg-amber-100"
                      >
                        Clean Duplicates
                      </button>
                    </div>

                    {(() => {
                      const chips = (targetCompaniesInput || '')
                        .split(',')
                        .map((s) => s.trim())
                        .filter(Boolean);
                      if (chips.length === 0) return null;
                      return (
                        <div className="flex flex-wrap gap-1.5 max-h-32 overflow-y-auto pt-1 w-full max-w-full">
                          {chips.map((comp, cIdx) => (
                            <span
                              key={`${comp}-${cIdx}`}
                              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white border border-slate-200 text-xs font-semibold text-slate-700 max-w-full"
                            >
                              <span className="truncate">{comp}</span>
                              <button
                                type="button"
                                onClick={() => removeCompanyFromTargetList(comp)}
                                aria-label={`Remove ${comp}`}
                                className="text-slate-400 hover:text-rose-600 font-bold leading-none shrink-0"
                              >
                                ×
                              </button>
                            </span>
                          ))}
                        </div>
                      );
                    })()}
                  </div>
                  """
if old_profile_picker_re.search(code):
    code = old_profile_picker_re.sub(new_profile_picker, code, count=1)

# 7. Automatically upgrade EVERY other Company Name <input /> across all tabs (Custom JD, Company Board, Reviews, Calendar, Interview Prep)
def replace_company_inputs(src: str) -> tuple[str, int]:
    out = []
    pos = 0
    replaced_count = 0
    n = len(src)

    while pos < n:
        lt = src.find("<input", pos)
        if lt == -1:
            out.append(src[pos:])
            break
        # Ensure '<input' is a tag name (followed by whitespace or /)
        if lt + 6 < n and src[lt + 6] not in (" ", "\n", "\r", "\t", "/"):
            out.append(src[pos : lt + 6])
            pos = lt + 6
            continue

        # Scan to closing '/>' respecting {...} brace nesting and quotes
        i = lt + 6
        b_depth = 0
        q_char = None
        end_tag = -1
        while i < n:
            ch = src[i]
            if q_char:
                if ch == "\\":
                    i += 2
                    continue
                if ch == q_char:
                    q_char = None
            else:
                if ch in ("'", '"', "`"):
                    q_char = ch
                elif ch == "{":
                    b_depth += 1
                elif ch == "}":
                    b_depth -= 1
                elif b_depth == 0 and ch == "/" and i + 1 < n and src[i + 1] == ">":
                    end_tag = i + 2
                    break
            i += 1

        if end_tag == -1:
            out.append(src[pos : lt + 6])
            pos = lt + 6
            continue

        tag_text = src[lt:end_tag]
        # Skip inputs inside CompanySearchDropdown itself or non-company inputs
        val_m = re.search(r"\bvalue=\{([^}]+)\}", tag_text)
        chg_m = re.search(r"\bonChange=\{\(([^)]+)\)\s*=>\s*([^}]+)\}", tag_text)
        ph_m = re.search(r'\bplaceholder=(?:"([^"]+)"|\'([^\']+)\'|\{`([^`]+)`\})', tag_text)

        val_expr = val_m.group(1).strip() if val_m else ""
        ph_text = (ph_m.group(1) or ph_m.group(2) or ph_m.group(3) or "") if ph_m else ""

        is_company_field = (
            val_expr not in ("", "targetCompaniesInput", "alertSearchFilter", "croSearchQuery", "dropdownSearch", "value === 'ALL' ? '' : value")
            and (
                "company" in val_expr.lower()
                or "company" in ph_text.lower()
                or "iqvia" in ph_text.lower()
                or "parexel" in ph_text.lower()
            )
            and "role" not in val_expr.lower()
            and "title" not in val_expr.lower()
        )

        if is_company_field and val_m and chg_m:
            param_name = chg_m.group(1).strip()
            body_expr = chg_m.group(2).strip()
            converted_body = body_expr.replace(f"{param_name}.target.value", "val")
            safe_ph = ph_text.replace('"', "'") or "Type or select worldwide CRO..."
            replacement = (
                f'<CompanySearchDropdown value={{{val_expr}}} '
                f'onChange={{(val) => {converted_body}}} '
                f'placeholder="{safe_ph}" />'
            )
            out.append(src[pos:lt])
            out.append(replacement)
            pos = end_tag
            replaced_count += 1
        else:
            out.append(src[pos:end_tag])
            pos = end_tag

    return "".join(out), replaced_count

code, n_inputs_upgraded = replace_company_inputs(code)
print(f"Upgraded {n_inputs_upgraded} additional company input fields across tabs to CompanySearchDropdown.")

# 8. Fix container overflow so right-hand cards never stretch past viewport width
code = code.replace(
    'className="min-h-screen bg-slate-50',
    'className="min-h-screen overflow-x-hidden bg-slate-50',
)
code = code.replace(
    'className="flex-1 p-6',
    'className="flex-1 min-w-0 p-4 md:p-6',
)
code = code.replace(
    'className="grid grid-cols-1 lg:grid-cols-2 gap-6"',
    'className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-w-0"',
)

ok_ts, d_eof, d_ret = check_ts_structure(code)
if not ok_ts:
    raise RuntimeError(f"TypeScript brace check failed (eof={d_eof}, return={d_ret}); aborting write.")

frontend_page.write_text(code, encoding="utf-8")
print("SUCCESS: Worldwide 60-CRO Directory, Live-Match Searchable Company Dropdowns, and UI Layout Fixes applied!")
