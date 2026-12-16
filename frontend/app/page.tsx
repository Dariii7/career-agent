'use client';

import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { createClient, User } from '@supabase/supabase-js';

const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
);

const API_URL = (process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');

type TabKey =
  | 'notifications'
  | 'kanban'
  | 'analyze'
  | 'companies'
  | 'insights'
  | 'calendar'
  | 'prep'
  | 'integrations'
  | 'settings' | 'cro_directory';

interface Profile {
  id: string;
  email: string;
  full_name: string | null;
  target_companies: string[] | null;
  phone?: string | null;
  linkedin_url?: string | null;
  current_location?: string | null;
  notice_period?: string | null;
  expected_salary?: string | null;
  min_notify_score?: number | null;
}

interface ResumeItem {
  id: string;
  file_name: string;
  is_primary: boolean;
  created_at: string;
}

interface ApplicationItem {
  id: string;
  status: string;
  apply_mode?: string;
  match_score: number | null;
  hire_chance?: string | null;
  chance_reason?: string | null;
  resume_edits?: string[] | null;
  gap_analysis: {
    match_score?: number;
    matched_skills?: string[];
    missing_skills?: string[];
    tailored_summary?: string;
  } | null;
  tailored_resume_path: string | null;
  created_at: string;
  applied_at?: string | null;
  jobs: {
    id: string;
    title: string;
    company: string;
    location: string | null;
    job_url: string | null;
    description: string | null;
    source?: string | null;
  } | null;
  updated_at?: string;
}

interface NotificationItem {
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
}

interface CompanyItem {
  id: string;
  name: string;
  industry: string | null;
  website: string | null;
  careers_url: string | null;
  status: string;
  rating_summary: string | null;
  salary_benchmark: any;
  notes: string | null;
}

interface ReferralContact {
  id: string;
  company_name: string;
  contact_name: string | null;
  role_title: string | null;
  linkedin_url: string | null;
  outreach_message: string | null;
  status: string;
}

interface InterviewItem {
  id: string;
  application_id: string | null;
  company_name: string;
  job_title: string;
  round_name: string;
  scheduled_at: string;
  duration_minutes: number;
  meeting_link: string | null;
  interviewer_names: string | null;
  prep_notes: string | null;
  status: string;
}

const KANBAN_STAGES = [
  { key: 'pending_approval', label: 'Pending Decision', badge: 'bg-amber-100 text-amber-800' },
  { key: 'approved', label: 'Auto-Apply Queued', badge: 'bg-indigo-100 text-indigo-800' },
  { key: 'manual_applying', label: 'Manual Applying', badge: 'bg-sky-100 text-sky-800' },
  { key: 'auto_applying', label: 'Auto-Applying', badge: 'bg-purple-100 text-purple-800' },
  { key: 'applied', label: 'Applied', badge: 'bg-emerald-100 text-emerald-800' },
  { key: 'interview', label: 'Interview', badge: 'bg-blue-100 text-blue-800' },
  { key: 'offer', label: 'Offer', badge: 'bg-green-100 text-green-800' },
  { key: 'rejected', label: 'Skipped / Rejected', badge: 'bg-slate-200 text-slate-700' },
];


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
  alertCountsByCompany?: Record<string, number>;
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
  alertCountsByCompany,
}: CompanySearchDropdownProps) {
  const [open, setOpen] = useState(false);
  const [dropdownSearch, setDropdownSearch] = useState('');
  const [isTypingMain, setIsTypingMain] = useState(false);
  const [regionTab, setRegionTab] = useState<string>('All World');
  const wrapperRef = useRef<HTMLDivElement | null>(null);
  const innerInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    const handleOutside = (e: MouseEvent) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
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

  // Only filter by main input while actively typing; opening dropdown always shows full dynamic list
  const activeQuery = (
    dropdownSearch || (isTypingMain && value !== 'ALL' ? value : '')
  ).trim().toLowerCase();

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
    setDropdownSearch('');
    setIsTypingMain(false);
    if (onSelectCompany) {
      onSelectCompany(name);
    }
    if (multiAddMode) {
      onChange('');
    } else {
      // Clear previous selection and replace with newly picked item
      onChange(name);
      setOpen(false);
    }
  };

  const handleClear = () => {
    setDropdownSearch('');
    setIsTypingMain(false);
    onChange(allowAllOption ? 'ALL' : '');
  };

  return (
    <div ref={wrapperRef} onKeyDown={(e) => { if (e.key === 'Escape' && open) { e.stopPropagation(); setOpen(false); (wrapperRef.current?.querySelector('input') as HTMLInputElement | null)?.focus(); } }} className="relative w-full max-w-full min-w-0">
      <div className="zs-dropdown-shell h-11 flex items-center w-full max-w-full min-w-0 rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500 transition-all shadow-2xs">
        <span aria-hidden="true" className="pl-3 pr-1.5 text-slate-500 text-xs select-none">🔍</span>
        <input
          type="text"
          aria-label="Company name. Type to search or press the arrow button to browse."
          aria-expanded={open}
          aria-haspopup="true"
          value={value === 'ALL' ? '' : value}
          onFocus={() => {
            setIsTypingMain(false);
            setDropdownSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setDropdownSearch('');
            onChange(e.target.value);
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
          className="w-full min-w-0 flex-1 py-2.5 px-1.5 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && value !== 'ALL' && (
          <button
            type="button"
            onClick={handleClear}
            title="Clear selection"
            className="px-2 text-slate-400 hover:text-rose-600 text-sm font-bold"
            aria-label="Clear selection"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            const next = !open;
            setIsTypingMain(false);
            setDropdownSearch('');
            setOpen(next);
            if (next) {
              setTimeout(() => innerInputRef.current?.focus(), 40);
            }
          }}
          aria-label="Toggle worldwide CRO dropdown"
          aria-expanded={open}
          className="h-full px-3 flex items-center justify-center border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 hover:text-indigo-700 rounded-r-xl text-xs font-bold shrink-0 transition-colors"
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
        <div role="group" aria-label="Choices" className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden max-w-full">
          {!multiAddMode && value && value !== 'ALL' && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">
                Selected: <strong>{value}</strong> (pick another below to replace)
              </span>
              <button
                type="button"
                onClick={() => {
                  handleClear();
                  innerInputRef.current?.focus();
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}

          <div className="p-2.5 bg-slate-50 border-b border-slate-200 space-y-2">
            <input
              ref={innerInputRef}
              type="text"
              value={dropdownSearch}
              onChange={(e) => setDropdownSearch(e.target.value)}
              placeholder={`Search ${mergedDirectory.length} worldwide CROs by name, country, or skill...`}
              aria-label="Search the list"
              className="zs-compact-input w-full px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
            />
            <div className="flex flex-wrap gap-1">
              {['All World', 'India', 'USA/NA', 'UK/Europe', 'APAC', 'Remote'].map((reg) => (
                <button
                  key={reg}
                  type="button"
                  onClick={() => setRegionTab(reg)}
                  aria-pressed={regionTab === reg}
                  className={`px-2 py-0.5 rounded-full text-[10px] font-bold border transition-colors ${
                    regionTab === reg
                      ? 'zs-pastel-btn text-white shadow-sm border-indigo-600'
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
                    className="px-3 py-1 rounded-lg zs-pastel-btn text-white shadow-sm text-xs font-bold hover:bg-indigo-700"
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
                    className={`w-full text-left px-3.5 py-2 hover:bg-indigo-50/70 transition-colors flex items-start justify-between gap-2 ${
                      isAlreadySelected ? 'bg-emerald-50/40' : ''
                    }`}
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
                    <div className="flex items-center gap-1.5 shrink-0">
                      {alertCountsByCompany && (() => {
                        const baseKey = cro.name.toLowerCase().split('(')[0].replace(/\bplc\b|\bdrug development\b|\blife sciences\b/g, '').trim();
                        const cnt = Object.entries(alertCountsByCompany).reduce((acc, [k, v]) => {
                          const kl = k.toLowerCase();
                          return (kl === cro.name.toLowerCase() || (baseKey.length >= 3 && kl.includes(baseKey))) ? acc + v : acc;
                        }, 0);
                        return (
                          <span
                            className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                              cnt > 0
                                ? 'bg-indigo-100 text-indigo-700'
                                : 'bg-slate-100 text-slate-400'
                            }`}
                          >
                            {cnt} {cnt === 1 ? 'alert' : 'alerts'}
                          </span>
                        );
                      })()}
                      <span
                        className={`text-[11px] font-bold px-2 py-0.5 rounded-full ${
                          isAlreadySelected
                            ? 'bg-emerald-100 text-emerald-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {isAlreadySelected ? '✓ Active' : 'Select'}
                      </span>
                    </div>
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

const CLINICAL_DOMAIN_OPTIONS: Array<{ name: string; desc: string }> = [
  { name: 'Tier-1 Global CRO', desc: 'Full-service global clinical research organizations (IQVIA, Parexel, ICON, Syneos, Fortrea)' },
  { name: 'Biometrics & Statistical Programming CRO', desc: 'Specialized SAS, R, CDISC SDTM/ADaM & TLF programming firms' },
  { name: 'FSP Biometrics Partner', desc: 'Functional Service Provider teams embedded with top-10 pharma sponsors' },
  { name: 'Pharma R&D Center', desc: 'In-house pharmaceutical biometrics, clinical data & biostatistics hubs' },
  { name: 'Clinical Trial Cloud & EDC', desc: 'Clinical data platforms, eCOA, imaging & analytics tech (Veeva, Medidata, Clario)' },
  { name: 'APAC & Regional CRO', desc: 'Asia-Pacific & multi-regional biotech clinical trial organizations' },
  { name: 'Pharmacovigilance & Regulatory', desc: 'Drug safety analytics, regulatory submissions & medical writing' },
  { name: 'Real-World Evidence (RWE)', desc: 'Post-market observational studies, epidemiology & healthcare outcomes' },
  { name: 'Healthcare Data & Life Sciences', desc: 'Hospital, payer & clinical data analytics organizations' },
];

const CLINICAL_ROLE_OPTIONS: Array<{ title: string; tag: string }> = [
  { title: 'Clinical SAS Programmer', tag: 'Core Match' },
  { title: 'Associate Statistical Programmer', tag: 'Entry / Mid' },
  { title: 'Statistical Programmer I', tag: 'Entry / Mid' },
  { title: 'Statistical Programmer II', tag: 'Mid-Level' },
  { title: 'Senior Statistical Programmer', tag: 'Senior' },
  { title: 'CDISC SDTM / ADaM Programmer', tag: 'Standards' },
  { title: 'SAS Enterprise Guide Programmer', tag: 'SAS EG' },
  { title: 'TLF Validation Programmer', tag: 'Biometrics' },
  { title: 'FSP Statistical Programmer', tag: 'Pharma FSP' },
  { title: 'Biostatistician', tag: 'Statistics' },
  { title: 'Healthcare Data Analyst (SAS)', tag: 'Analytics' },
  { title: 'Clinical Data Manager', tag: 'CDM / EDC' },
  { title: 'Principal Statistical Programmer', tag: 'Lead' },
];

const WORLDWIDE_LOCATION_OPTIONS: Array<{ name: string; badge: string }> = [
  { name: 'Chennai', badge: 'India Hub' },
  { name: 'Thiruvananthapuram', badge: 'India Hub' },
  { name: 'Bengaluru', badge: 'India Hub' },
  { name: 'Hyderabad', badge: 'India Hub' },
  { name: 'Mumbai / Pune / NCR', badge: 'India Hub' },
  { name: 'Pan India / Hybrid', badge: 'India' },
  { name: 'Global / Overseas Remote', badge: 'Remote' },
  { name: 'Overseas / Relocation', badge: 'Relocation' },
  { name: 'USA (Remote / Relocation)', badge: 'North America' },
  { name: 'UK & Ireland (Remote / Relocation)', badge: 'Europe' },
  { name: 'Europe / Switzerland / Germany', badge: 'Europe' },
  { name: 'Canada (Remote / Relocation)', badge: 'North America' },
  { name: 'Australia & APAC', badge: 'APAC' },
];

function findMatchingWorldwideCro(companyInput: string): WorldwideCroItem | undefined {
  const clean = (companyInput || '').trim().toLowerCase();
  if (!clean) return undefined;
  const aliases: Record<string, string> = {
    icon: 'icon plc',
    ppd: 'ppd (thermo fisher)',
    labcorp: 'labcorp drug development',
    navitas: 'navitas life sciences',
    syneos: 'syneos health',
    cognizant: 'cognizant life sciences',
    tcs: 'tcs life sciences',
    accenture: 'accenture life sciences',
    infosys: 'infosys life sciences',
    wipro: 'wipro life sciences',
    pfizer: 'pfizer (global biometrics)',
    novartis: 'novartis biometrics',
    roche: 'roche / genentech biometrics',
    astrazeneca: 'astrazeneca biometrics',
    sanofi: 'sanofi biometrics',
    gsk: 'gsk (global capability center)',
    wuxi: 'wuxi clinical (wuxi apptec)',
    medidata: 'medidata (dassault systèmes)',
    eurofins: 'eurofins clinical',
    'charles river': 'charles river laboratories',
  };
  const canonical = aliases[clean] || clean;
  return (
    WORLDWIDE_CRO_DIRECTORY.find((c) => c.name.toLowerCase() === canonical) ||
    (clean.length >= 3
      ? WORLDWIDE_CRO_DIRECTORY.find(
          (c) => c.name.toLowerCase().startsWith(clean) || c.name.toLowerCase().includes(clean)
        )
      : undefined)
  );
}

function DomainSearchDropdown({
  value,
  onChange,
  placeholder = 'Select or type industry domain...',
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [isTypingMain, setIsTypingMain] = useState(false);
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || (isTypingMain ? value : '')).trim().toLowerCase();
  const filtered = CLINICAL_DOMAIN_OPTIONS.filter(
    (d) => !q || d.name.toLowerCase().includes(q) || d.desc.toLowerCase().includes(q)
  );

  return (
    <div ref={boxRef} onKeyDown={(e) => { if (e.key === 'Escape' && open) { e.stopPropagation(); setOpen(false); (boxRef.current?.querySelector('input') as HTMLInputElement | null)?.focus(); } }} className="relative w-full min-w-0">
      <div className="zs-dropdown-shell h-11 flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
        <input
          type="text"
          aria-label="Industry domain. Type to search or press the arrow button to browse."
          aria-expanded={open}
          aria-haspopup="true"
          value={value}
          onFocus={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setSearch('');
            onChange(e.target.value);
            if (!open) setOpen(true);
          }}
          placeholder={placeholder}
          className="w-full min-w-0 flex-1 py-2.5 px-3 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && (
          <button
            type="button"
            onClick={() => {
              onChange('');
              setSearch('');
              setIsTypingMain(false);
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
            aria-label="Clear selection"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen((prev) => !prev);
          }}
          aria-label="Toggle domain dropdown"
          aria-expanded={open}
          className="h-full px-3 flex items-center justify-center border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {open && (
        <div role="group" aria-label="Choices" className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
          {value && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">Selected: <strong>{value}</strong></span>
              <button
                type="button"
                onClick={() => {
                  onChange('');
                  setSearch('');
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}
          <div className="p-2 bg-slate-50 border-b border-slate-200">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search industry domains..."
              aria-label="Search the list"
              className="zs-compact-input w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div className="max-h-56 overflow-y-auto divide-y divide-slate-100">
            {filtered.map((dom) => (
              <button
                key={dom.name}
                type="button"
                onClick={() => {
                  onChange(dom.name);
                  setSearch('');
                  setIsTypingMain(false);
                  setOpen(false);
                }}
                className="w-full text-left px-3 py-2 hover:bg-indigo-50/70 transition-colors"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold text-slate-900">{dom.name}</span>
                  {value.toLowerCase() === dom.name.toLowerCase() && (
                    <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">
                      ✓ Selected
                    </span>
                  )}
                </div>
                <p className="text-[11px] text-slate-500 truncate mt-0.5">{dom.desc}</p>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function RoleSearchDropdown({
  value,
  onChange,
  placeholder = 'Job Title / Target Role (e.g. Clinical SAS Programmer)',
  showQuickChips = true,
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
  showQuickChips?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [isTypingMain, setIsTypingMain] = useState(false);
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || (isTypingMain ? value : '')).trim().toLowerCase();
  const filtered = CLINICAL_ROLE_OPTIONS.filter(
    (r) => !q || r.title.toLowerCase().includes(q) || r.tag.toLowerCase().includes(q)
  );

  return (
    <div ref={boxRef} onKeyDown={(e) => { if (e.key === 'Escape' && open) { e.stopPropagation(); setOpen(false); (boxRef.current?.querySelector('input') as HTMLInputElement | null)?.focus(); } }} className="relative w-full min-w-0 space-y-2">
      <div className="zs-dropdown-shell h-11 flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
        <span className="pl-3 pr-1 text-slate-400 text-xs select-none">💼</span>
        <input
          type="text"
          aria-label="Job role. Type to search or press the arrow button to browse."
          aria-expanded={open}
          aria-haspopup="true"
          value={value}
          onFocus={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setSearch('');
            onChange(e.target.value);
            if (!open) setOpen(true);
          }}
          placeholder={placeholder}
          className="w-full min-w-0 flex-1 py-2.5 px-1.5 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && (
          <button
            type="button"
            onClick={() => {
              onChange('');
              setSearch('');
              setIsTypingMain(false);
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
            aria-label="Clear selection"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen((prev) => !prev);
          }}
          aria-label="Toggle role dropdown"
          aria-expanded={open}
          className="h-full px-3 flex items-center justify-center border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {showQuickChips && (
        <div className="flex flex-wrap gap-1.5">
          {[
            'Clinical SAS Programmer',
            'Statistical Programmer I',
            'CDISC SDTM / ADaM Programmer',
            'SAS Enterprise Guide Programmer',
            'Biostatistician',
          ].map((presetRole) => {
            const active = value.trim().toLowerCase() === presetRole.toLowerCase();
            return (
              <button
                key={presetRole}
                type="button"
                onClick={() => {
                  onChange(presetRole);
                  setSearch('');
                  setIsTypingMain(false);
                  setOpen(false);
                }}
                className={`px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${
                  active
                    ? 'zs-pastel-btn text-white shadow-sm border-indigo-600'
                    : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-indigo-50 hover:border-indigo-200'
                }`}
              >
                {presetRole}
              </button>
            );
          })}
        </div>
      )}

      {open && (
        <div role="group" aria-label="Choices" className="absolute left-0 right-0 mt-1 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
          {value && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">Selected: <strong>{value}</strong></span>
              <button
                type="button"
                onClick={() => {
                  onChange('');
                  setSearch('');
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}
          <div className="p-2 bg-slate-50 border-b border-slate-200">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search Clinical SAS & Biometrics job titles..."
              aria-label="Search the list"
              className="zs-compact-input w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div className="max-h-56 overflow-y-auto divide-y divide-slate-100">
            {filtered.map((roleItem) => (
              <button
                key={roleItem.title}
                type="button"
                onClick={() => {
                  onChange(roleItem.title);
                  setSearch('');
                  setIsTypingMain(false);
                  setOpen(false);
                }}
                className="w-full text-left px-3 py-2 hover:bg-indigo-50/70 transition-colors flex items-center justify-between gap-2"
              >
                <span className="text-xs font-bold text-slate-900">{roleItem.title}</span>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700">
                  {roleItem.tag}
                </span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function LocationSearchDropdown({
  value,
  onChange,
  placeholder = 'Select or type location (e.g. Chennai / Remote)...',
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
}) {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [isTypingMain, setIsTypingMain] = useState(false);
  const boxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) {
        setOpen(false);
        setIsTypingMain(false);
      }
    };
    document.addEventListener('mousedown', onDocClick);
    return () => document.removeEventListener('mousedown', onDocClick);
  }, []);

  const q = (search || (isTypingMain ? value : '')).trim().toLowerCase();
  const filtered = WORLDWIDE_LOCATION_OPTIONS.filter(
    (loc) => !q || loc.name.toLowerCase().includes(q) || loc.badge.toLowerCase().includes(q)
  );

  return (
    <div ref={boxRef} onKeyDown={(e) => { if (e.key === 'Escape' && open) { e.stopPropagation(); setOpen(false); (boxRef.current?.querySelector('input') as HTMLInputElement | null)?.focus(); } }} className="relative w-full min-w-0">
      <div className="zs-dropdown-shell h-11 flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
        <span className="pl-3 pr-1 text-slate-400 text-xs select-none">📍</span>
        <input
          type="text"
          aria-label="Location. Type to search or press the arrow button to browse."
          aria-expanded={open}
          aria-haspopup="true"
          value={value}
          onFocus={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen(true);
          }}
          onChange={(e) => {
            setIsTypingMain(true);
            setSearch('');
            onChange(e.target.value);
            if (!open) setOpen(true);
          }}
          placeholder={placeholder}
          className="w-full min-w-0 flex-1 py-2.5 px-1.5 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
        />
        {value && (
          <button
            type="button"
            onClick={() => {
              onChange('');
              setSearch('');
              setIsTypingMain(false);
            }}
            className="px-1.5 text-slate-400 hover:text-rose-600 text-sm font-bold"
            aria-label="Clear selection"
          >
            ×
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            setIsTypingMain(false);
            setSearch('');
            setOpen((prev) => !prev);
          }}
          aria-label="Toggle location dropdown"
          aria-expanded={open}
          className="h-full px-3 flex items-center justify-center border-l border-slate-200 bg-slate-50 hover:bg-indigo-50 text-slate-600 rounded-r-xl text-xs font-bold shrink-0"
        >
          {open ? '▲' : '▾'}
        </button>
      </div>

      {open && (
        <div role="group" aria-label="Choices" className="absolute left-0 right-0 mt-1.5 z-50 rounded-2xl bg-white border border-slate-200 shadow-2xl overflow-hidden">
          {value && (
            <div className="px-3 py-1.5 bg-indigo-50/80 border-b border-indigo-100 flex items-center justify-between gap-2 text-[11px]">
              <span className="text-indigo-900 truncate">Selected: <strong>{value}</strong></span>
              <button
                type="button"
                onClick={() => {
                  onChange('');
                  setSearch('');
                }}
                className="text-rose-600 hover:text-rose-800 font-bold shrink-0"
              >
                Clear
              </button>
            </div>
          )}
          <div className="p-2 bg-slate-50 border-b border-slate-200">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search Indian hubs, Global Remote, or Relocation..."
              aria-label="Search the list"
              className="zs-compact-input w-full px-2.5 py-1.5 rounded-lg border border-slate-200 bg-white text-xs text-slate-800 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div className="max-h-56 overflow-y-auto divide-y divide-slate-100">
            {filtered.map((locItem) => (
              <button
                key={locItem.name}
                type="button"
                onClick={() => {
                  onChange(locItem.name);
                  setSearch('');
                  setIsTypingMain(false);
                  setOpen(false);
                }}
                className="w-full text-left px-3 py-2 hover:bg-indigo-50/70 transition-colors flex items-center justify-between gap-2"
              >
                <span className="text-xs font-bold text-slate-900">{locItem.name}</span>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700">
                  {locItem.badge}
                </span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}


function ZehraCrestLogo({ size = 44 }: { size?: number }) {
  return (
    <div
      style={{ width: size, height: size }}
      className="zs-crest-frame relative shrink-0 rounded-2xl p-0.5 bg-gradient-to-br from-pink-400 via-purple-500 to-amber-400 shadow-xs flex items-center justify-center"
    >
      <div className="w-full h-full rounded-[14px] bg-white/95 dark:bg-[#171224] flex items-center justify-center overflow-hidden">
        <img
          src="/images/zehra-crest.svg"
          alt="Zehra Studio Crest"
          width={size - 4}
          height={size - 4}
          className="w-full h-full object-contain"
        />
      </div>
    </div>
  );
}


function SidebarTabVector({
  tabId,
  label,
  theme,
  active = false,
  darkMode = false,
}: {
  tabId?: string;
  label?: string;
  theme: string;
  active?: boolean;
  darkMode?: boolean;
}) {
  const rawKey = `${tabId || ''} ${label || ''}`.toLowerCase();
  const canonical =
    rawKey.includes('alert')
      ? 'alerts'
      : rawKey.includes('kanban') || rawKey.includes('application')
      ? 'kanban'
      : rawKey.includes('analyze') || rawKey.includes('tailor')
      ? 'analyze'
      : rawKey.includes('compan')
      ? 'companies'
      : rawKey.includes('cro') || rawKey.includes('directory')
      ? 'cro'
      : rawKey.includes('review') || rawKey.includes('salary')
      ? 'reviews'
      : rawKey.includes('calendar')
      ? 'calendar'
      : rawKey.includes('prep')
      ? 'prep'
      : rawKey.includes('integrat') || rawKey.includes('connect')
      ? 'apps'
      : 'profile';

  const lightPalette: Record<string, { primary: string; secondary: string; softBg: string }> = {
    couture_ivory: { primary: '#8c6d46', secondary: '#231f1e', softBg: 'rgba(140, 109, 70, 0.12)' },
    champagne_silk: { primary: '#7c4d58', secondary: '#9a7b4f', softBg: 'rgba(124, 77, 88, 0.12)' },
    botanical_linen: { primary: '#3d524b', secondary: '#8c7a62', softBg: 'rgba(61, 82, 75, 0.12)' },
    christmas_classic: { primary: '#2c5243', secondary: '#9e7338', softBg: 'rgba(44, 82, 67, 0.14)' },
    winter: { primary: '#4c6ba6', secondary: '#b36682', softBg: 'rgba(103, 125, 168, 0.14)' },
    spiderman: { primary: '#c93b59', secondary: '#345da8', softBg: 'rgba(201, 59, 89, 0.14)' },
    velvet: { primary: '#a65c7a', secondary: '#7b6aa6', softBg: 'rgba(166, 92, 122, 0.14)' },
    lavender: { primary: '#7868a8', secondary: '#5c7fb0', softBg: 'rgba(120, 104, 168, 0.14)' },
    cashmere: { primary: '#9e6e58', secondary: '#8c6b8e', softBg: 'rgba(158, 110, 88, 0.14)' },
  };

  const darkPalette: Record<string, { primary: string; secondary: string; softBg: string }> = {
    couture_ivory: { primary: '#cfa976', secondary: '#e6dfd3', softBg: 'rgba(207, 169, 118, 0.15)' },
    champagne_silk: { primary: '#d49aa7', secondary: '#d6b889', softBg: 'rgba(212, 154, 167, 0.15)' },
    botanical_linen: { primary: '#9ab5ab', secondary: '#cbb699', softBg: 'rgba(154, 181, 171, 0.15)' },
    christmas_classic: { primary: '#e0b979', secondary: '#98c2b0', softBg: 'rgba(224, 185, 121, 0.16)' },
    winter: { primary: '#9bb8f0', secondary: '#f0a3bf', softBg: 'rgba(155, 184, 240, 0.16)' },
    spiderman: { primary: '#fb7185', secondary: '#7aa7f7', softBg: 'rgba(251, 113, 133, 0.16)' },
    velvet: { primary: '#e8a2bf', secondary: '#c5b2ed', softBg: 'rgba(232, 162, 191, 0.16)' },
    lavender: { primary: '#c7b8f5', secondary: '#9ec0ed', softBg: 'rgba(199, 184, 245, 0.16)' },
    cashmere: { primary: '#e3b7a0', secondary: '#d4b2d6', softBg: 'rgba(227, 183, 160, 0.16)' },
  };

  const activeSet = darkMode ? darkPalette : lightPalette;
  const c = activeSet[theme] || activeSet.winter;
  const p = active ? 'currentColor' : c.primary;
  const s = active ? 'currentColor' : c.secondary;

  const renderGlyph = () => {
    if (theme === 'spiderman') {
      switch (canonical) {
        case 'alerts':
          return (
            <>
              <circle cx="12" cy="12" r="3" fill={p} />
              <path d="M6.5 7.5C4.5 9.8 4.5 14.2 6.5 16.5M17.5 7.5C19.5 9.8 19.5 14.2 17.5 16.5" stroke={s} strokeWidth="1.8" strokeLinecap="round" />
              <path d="M3.8 5C1 8.6 1 15.4 3.8 19M20.2 5C23 8.6 23 15.4 20.2 19" stroke={p} strokeWidth="1.5" strokeLinecap="round" opacity="0.8" />
            </>
          );
        case 'kanban':
          return (
            <>
              <rect x="3.5" y="4.5" width="4.5" height="15" rx="1.5" stroke={p} strokeWidth="1.7" />
              <rect x="9.8" y="4.5" width="4.5" height="11" rx="1.5" stroke={s} strokeWidth="1.7" />
              <rect x="16" y="4.5" width="4.5" height="13" rx="1.5" stroke={p} strokeWidth="1.7" />
              <path d="M3 15L21 8" stroke={s} strokeWidth="1.2" strokeDasharray="2 2" />
            </>
          );
        case 'analyze':
          return (
            <>
              <path d="M3.5 12C4.8 7.8 9.2 8.2 11 12.6C9.4 16 4.8 15.6 3.5 12Z" fill={p} fillOpacity="0.22" stroke={p} strokeWidth="1.8" />
              <path d="M20.5 12C19.2 7.8 14.8 8.2 13 12.6C14.6 16 19.2 15.6 20.5 12Z" fill={s} fillOpacity="0.22" stroke={s} strokeWidth="1.8" />
            </>
          );
        case 'companies':
          return (
            <>
              <path d="M12 2.5V6M8.5 9V6H15.5V9M6 20.5V9H18V20.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
              <path d="M10 13H14M10 16.5H14" stroke={s} strokeWidth="1.7" strokeLinecap="round" />
            </>
          );
        case 'cro':
          return (
            <>
              <circle cx="12" cy="12" r="8.5" stroke={p} strokeWidth="1.7" />
              <path d="M12 3.5V20.5M3.5 12H20.5M6 6L18 18M18 6L6 18" stroke={s} strokeWidth="1.3" opacity="0.85" />
            </>
          );
        case 'reviews':
          return (
            <>
              <path d="M12 3L19 6.2V12.2C19 16.6 16 19.8 12 21C8 19.8 5 16.6 5 12.2V6.2L12 3Z" stroke={p} strokeWidth="1.7" />
              <circle cx="12" cy="11.5" r="2.2" fill={s} />
              <path d="M9 9.5L11 11M15 9.5L13 11M9 14L11 12.5M15 14L13 12.5" stroke={s} strokeWidth="1.4" strokeLinecap="round" />
            </>
          );
        case 'calendar':
          return (
            <>
              <rect x="3.5" y="5" width="17" height="15.5" rx="3" stroke={p} strokeWidth="1.7" />
              <path d="M3.5 9.5H20.5M8 3.2V6.5M16 3.2V6.5" stroke={s} strokeWidth="1.7" strokeLinecap="round" />
              <path d="M14.5 9.5L20.5 15.5M17.5 9.5L20.5 12.5" stroke={s} strokeWidth="1.3" />
            </>
          );
        case 'prep':
          return (
            <>
              <polygon points="12,3 19.5,7.5 19.5,16.5 12,21 4.5,16.5 4.5,7.5" stroke={p} strokeWidth="1.7" fill="none" />
              <circle cx="12" cy="12" r="2.6" fill={s} />
              <path d="M12 3V9.4M19.5 7.5L14.2 10.7M4.5 7.5L9.8 10.7" stroke={s} strokeWidth="1.4" />
            </>
          );
        case 'apps':
          return (
            <>
              <circle cx="6.5" cy="12" r="3" stroke={p} strokeWidth="1.8" />
              <circle cx="17.5" cy="12" r="3" stroke={s} strokeWidth="1.8" />
              <path d="M9.5 11H14.5M9.5 13H14.5" stroke={p} strokeWidth="1.6" strokeLinecap="round" />
            </>
          );
        default:
          return (
            <>
              <circle cx="12" cy="9" r="3.2" stroke={p} strokeWidth="1.7" />
              <path d="M6 19.2C6.8 16.2 9.1 14.8 12 14.8C14.9 14.8 17.2 16.2 18 19.2" stroke={s} strokeWidth="1.7" strokeLinecap="round" />
            </>
          );
      }
    }

    if (theme === 'winter') {
      switch (canonical) {
        case 'alerts':
          return (
            <>
              <path d="M12 3.5V5M7 10C7 7.2 9.2 5 12 5C14.8 5 17 7.2 17 10V14.5L18.8 16.5H5.2L7 14.5V10Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <circle cx="12" cy="19" r="1.6" fill={s} />
            </>
          );
        case 'kanban':
          return (
            <>
              <rect x="3.5" y="4.5" width="4.5" height="15" rx="1.5" stroke={p} strokeWidth="1.7" />
              <rect x="9.8" y="4.5" width="4.5" height="10.5" rx="1.5" stroke={s} strokeWidth="1.7" />
              <rect x="16" y="4.5" width="4.5" height="13" rx="1.5" stroke={p} strokeWidth="1.7" />
            </>
          );
        case 'analyze':
          return (
            <>
              <polygon points="12,3 19,12 12,21 5,12" stroke={p} strokeWidth="1.7" fill="none" />
              <circle cx="12" cy="12" r="2.2" fill={s} />
            </>
          );
        case 'companies':
          return (
            <>
              <path d="M4.5 20.5V8.5L10.5 5.5V20.5M10.5 10.5H19.5V20.5" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <circle cx="15" cy="14.5" r="1.4" fill={s} />
            </>
          );
        case 'cro':
          return (
            <>
              <circle cx="12" cy="12" r="8.5" stroke={p} strokeWidth="1.7" />
              <path d="M12 6.5L13.6 10.4L17.5 12L13.6 13.6L12 17.5L10.4 13.6L6.5 12L10.4 10.4L12 6.5Z" fill={s} />
            </>
          );
        case 'reviews':
          return (
            <>
              <path d="M7.5 4.5H16.5L20 9.5L12 19.5L4 9.5L7.5 4.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <path d="M4 9.5H20" stroke={s} strokeWidth="1.5" />
            </>
          );
        case 'calendar':
          return (
            <>
              <rect x="3.5" y="5" width="17" height="15.5" rx="3" stroke={p} strokeWidth="1.7" />
              <path d="M3.5 9.5H20.5M8 3.2V6.5M16 3.2V6.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" />
              <path d="M12 12V18M9.4 13.5L14.6 16.5M14.6 13.5L9.4 16.5" stroke={s} strokeWidth="1.5" strokeLinecap="round" />
            </>
          );
        case 'prep':
          return (
            <>
              <path d="M12 3.5L13.8 9.2L19.5 11L13.8 12.8L12 18.5L10.2 12.8L4.5 11L10.2 9.2L12 3.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
              <circle cx="18" cy="17" r="1.5" fill={s} />
            </>
          );
        case 'apps':
          return (
            <>
              <polygon points="9,4 14,7 14,13 9,16 4,13 4,7" stroke={p} strokeWidth="1.6" fill="none" />
              <polygon points="15,8 20,11 20,17 15,20 10,17 10,11" stroke={s} strokeWidth="1.6" fill="none" />
            </>
          );
        default:
          return (
            <>
              <path d="M5 19.5V10.5C5 6.6 8.1 3.5 12 3.5C15.9 3.5 19 6.6 19 10.5V19.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" />
              <circle cx="12" cy="10" r="2.8" stroke={s} strokeWidth="1.6" />
              <path d="M8.2 18C9 15.8 10.4 14.8 12 14.8C13.6 14.8 15 15.8 15.8 18" stroke={s} strokeWidth="1.6" strokeLinecap="round" />
            </>
          );
      }
    }

    switch (canonical) {
      case 'alerts':
        return (
          <>
            <path d="M12 3.5L13.5 8.5L18.5 10L13.5 11.5L12 16.5L10.5 11.5L5.5 10L10.5 8.5L12 3.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <circle cx="17.5" cy="16.5" r="1.8" fill={s} />
          </>
        );
      case 'kanban':
        return (
          <>
            <rect x="3.5" y="4.5" width="4.5" height="15" rx="1.5" stroke={p} strokeWidth="1.7" />
            <rect x="9.8" y="4.5" width="4.5" height="11" rx="1.5" stroke={s} strokeWidth="1.7" />
            <rect x="16" y="4.5" width="4.5" height="13.5" rx="1.5" stroke={p} strokeWidth="1.7" />
          </>
        );
      case 'analyze':
        return (
          <>
            <path d="M16.5 4.5L19.5 7.5L9 18H6V15L16.5 4.5Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <path d="M14 7L17 10" stroke={s} strokeWidth="1.6" />
          </>
        );
      case 'companies':
        return (
          <>
            <path d="M4.5 20V9L12 4.5L19.5 9V20" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <path d="M9.5 20V13.5H14.5V20" stroke={s} strokeWidth="1.7" strokeLinejoin="round" />
          </>
        );
      case 'cro':
        return (
          <>
            <circle cx="12" cy="12" r="8.5" stroke={p} strokeWidth="1.7" />
            <ellipse cx="12" cy="12" rx="3.8" ry="8.5" stroke={s} strokeWidth="1.5" />
            <path d="M3.8 12H20.2" stroke={p} strokeWidth="1.5" />
          </>
        );
      case 'reviews':
        return (
          <>
            <circle cx="12" cy="12" r="8" stroke={p} strokeWidth="1.7" />
            <path d="M12 7.5L13.3 10.7L16.5 12L13.3 13.3L12 16.5L10.7 13.3L7.5 12L10.7 10.7L12 7.5Z" fill={s} />
          </>
        );
      case 'calendar':
        return (
          <>
            <rect x="3.5" y="5" width="17" height="15.5" rx="3" stroke={p} strokeWidth="1.7" />
            <path d="M3.5 9.5H20.5M8 3.2V6.5M16 3.2V6.5" stroke={p} strokeWidth="1.7" strokeLinecap="round" />
            <circle cx="12" cy="14.8" r="2" fill={s} />
          </>
        );
      case 'prep':
        return (
          <>
            <path d="M5 17C7 11 11 7 19 5C17 13 13 17 5 17Z" stroke={p} strokeWidth="1.7" strokeLinejoin="round" />
            <circle cx="16.5" cy="16.5" r="2" fill={s} />
          </>
        );
      case 'apps':
        return (
          <>
            <rect x="4" y="6.5" width="9" height="9" rx="4.5" stroke={p} strokeWidth="1.7" />
            <rect x="11" y="8.5" width="9" height="9" rx="4.5" stroke={s} strokeWidth="1.7" />
          </>
        );
      default:
        return (
          <>
            <circle cx="12" cy="12" r="8.2" stroke={p} strokeWidth="1.7" strokeDasharray="2.5 2" />
            <circle cx="12" cy="9.8" r="2.5" stroke={s} strokeWidth="1.6" />
            <path d="M8 17C8.8 14.8 10.2 13.8 12 13.8C13.8 13.8 15.2 14.8 16 17" stroke={s} strokeWidth="1.6" strokeLinecap="round" />
          </>
        );
    }
  };

  return (
    <span
      style={{ backgroundColor: active ? 'rgba(128,128,128,0.16)' : c.softBg }}
      className="w-6 h-6 rounded-lg inline-flex items-center justify-center shrink-0 transition-transform duration-200"
    >
      <svg
        width="15"
        height="15"
        viewBox="0 0 24 24"
        style={{ width: 15, height: 15, display: 'block' }}
        fill="none"
        aria-hidden="true"
      >
        {renderGlyph()}
      </svg>
    </span>
  );
}

export default function CareerAgentDashboard() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<TabKey | 'cro_directory'>('notifications');

  type StudioThemeId =
    | 'couture_ivory'
    | 'champagne_silk'
    | 'botanical_linen'
    | 'winter'
    | 'christmas_classic'
    | 'spiderman'
    | 'velvet'
    | 'lavender'
    | 'cashmere';
  const [studioThemeMode, setStudioThemeMode] = useState<'auto' | StudioThemeId>('couture_ivory');
  const [resolvedStudioTheme, setResolvedStudioTheme] = useState<StudioThemeId>('couture_ivory');
  const [surfaceFinish, setSurfaceFinish] = useState<'solid' | 'gradient'>('solid');
  const [themeStoreOpen, setThemeStoreOpen] = useState<boolean>(false);
  const [christmasBgEnabled, setChristmasBgEnabled] = useState<boolean>(false);

  useEffect(() => {
    try {
      const savedTreeBg = window.localStorage.getItem('zehra_christmas_bg_v1');
      const enabled = savedTreeBg !== 'false';
      setChristmasBgEnabled(enabled);
      document.documentElement.setAttribute('data-christmas-bg', enabled ? 'on' : 'off');
    } catch {
      document.documentElement.setAttribute('data-christmas-bg', 'off');
    }
  }, []);

  const toggleChristmasBg = () => {
    setChristmasBgEnabled((prev) => {
      const next = !prev;
      try {
        window.localStorage.setItem('zehra_christmas_bg_v1', String(next));
        document.documentElement.setAttribute('data-christmas-bg', next ? 'on' : 'off');
      } catch {
        // Ignore storage error
      }
      showPopup(
        'info',
        next ? 'Christmas tree background enabled 🎄' : 'Christmas tree background hidden',
        'Zehra Studio Backdrop'
      );
      return next;
    });
  };


  const getSeasonThemeForMonth = (monthIndex0: number): StudioThemeId => {
    if (monthIndex0 === 11 || monthIndex0 === 0 || monthIndex0 === 1) return 'winter';
    if (monthIndex0 >= 2 && monthIndex0 <= 4) return 'botanical_linen';
    if (monthIndex0 >= 5 && monthIndex0 <= 7) return 'couture_ivory';
    return 'champagne_silk';
  };

  useEffect(() => {
    const now = new Date();
    const seasonalDefault = getSeasonThemeForMonth(now.getMonth());
    try {
      const savedMode = window.localStorage.getItem('zehra_studio_theme_store_v3') as
        | 'auto'
        | StudioThemeId
        | null;
      const modeToApply = !savedMode || (savedMode as string) === 'moonlit_christmas' || (savedMode as string) === 'christmas_classic' ? 'couture_ivory' : savedMode;
      setStudioThemeMode(modeToApply);
      const effective: StudioThemeId = modeToApply === 'auto' ? seasonalDefault : modeToApply;
      setResolvedStudioTheme(effective);
      document.documentElement.setAttribute('data-studio-theme', effective);

      const savedFinish =
        (window.localStorage.getItem('zehra_studio_surface_finish_v1') as 'solid' | 'gradient' | null) ||
        'solid';
      setSurfaceFinish(savedFinish);
      document.documentElement.setAttribute('data-surface-finish', savedFinish);
    } catch {
      setResolvedStudioTheme('couture_ivory');
      document.documentElement.setAttribute('data-studio-theme', 'couture_ivory');
      document.documentElement.setAttribute('data-surface-finish', 'solid');
    }
  }, []);

  const toggleSurfaceFinish = (targetFinish?: 'solid' | 'gradient') => {
    const next = targetFinish || (surfaceFinish === 'solid' ? 'gradient' : 'solid');
    setSurfaceFinish(next);
    try {
      window.localStorage.setItem('zehra_studio_surface_finish_v1', next);
      document.documentElement.setAttribute('data-surface-finish', next);
    } catch {
      // Ignore storage error
    }
    showPopup(
      'info',
      next === 'solid'
        ? 'Solid Matte Couture finish active (zero gradients) ✨'
        : 'Soft Silk tonal finish active ✨',
      'Surface Style'
    );
  };

  const applyStudioTheme = (nextMode: 'auto' | StudioThemeId) => {
    setStudioThemeMode(nextMode);
    const now = new Date();
    const effective: StudioThemeId =
      nextMode === 'auto' ? getSeasonThemeForMonth(now.getMonth()) : nextMode;
    setResolvedStudioTheme(effective);
    try {
      window.localStorage.setItem('zehra_studio_theme_store_v3', nextMode);
      document.documentElement.setAttribute('data-studio-theme', effective);
    } catch {
      // Ignore storage error
    }
    const labels: Record<string, string> = {
      couture_ivory: 'Atelier Ivory & Onyx (Quiet Luxury) Applied ✨',
      champagne_silk: 'Champagne & Rosewood Editorial Applied ✨',
      botanical_linen: 'Alabaster & Sage-Slate Minimalism Applied ✨',
      auto: `Auto-Season Sync Enabled (${effective.replace('_', ' ').toUpperCase()}) ✨`,
      winter: 'Christmas Theme 1: December Frost & Silver Applied ❄️',
      christmas_classic: 'Christmas Theme 2: Classic Pine & Gold Garland Applied 🎄',
      spiderman: 'Spider-Verse Noir & Crimson Edition Applied 🕷️',
      velvet: 'Velvet Rose & Cashmere Edition Applied',
      lavender: 'French Lavender & Mist Edition Applied',
      cashmere: 'Warm Cashmere & Rosewood Edition Applied',
    };
    showPopup('success', labels[nextMode] || 'Theme updated!', 'Zehra Theme Store');
  };

  const ZEHRA_THEME_STORE_ITEMS: Array<{
    id: StudioThemeId;
    name: string;
    badge: string;
    subtitle: string;
    vectorSrc: string;
    swatches: string[];
  }> = [
    {
      id: 'couture_ivory',
      name: 'Atelier Ivory & Onyx',
      badge: 'Quiet Luxury • Solid Matte',
      subtitle: 'Gallery alabaster, pure matte porcelain cards, hairline champagne borders & solid espresso-onyx buttons.',
      vectorSrc: '/images/zehra-crest.svg',
      swatches: ['#f6f3ee', '#ffffff', '#8c6d46', '#231f1e'],
    },
    {
      id: 'champagne_silk',
      name: 'Champagne & Rosewood',
      badge: 'Editorial Couture • Solid',
      subtitle: 'Warm pearl-cream canvas with solid muted rosewood actions and antique bronze typography accents.',
      vectorSrc: '/images/theme-spring.svg',
      swatches: ['#f7f2ee', '#fffdfb', '#7c4d58', '#9a7b4f'],
    },
    {
      id: 'botanical_linen',
      name: 'Alabaster & Sage-Slate',
      badge: 'Architectural • Solid',
      subtitle: 'Crisp architectural linen paired with solid deep slate-olive buttons and warm sand borders.',
      vectorSrc: '/images/theme-autumn.svg',
      swatches: ['#f3f4f0', '#ffffff', '#3d524b', '#8c7a62'],
    },
    {
      id: 'spiderman',
      name: 'Spider-Verse Noir & Crimson',
      badge: "Zehra's Signature 🕷️",
      subtitle: 'Animated swinging Spider-Man & top-right web filigree with crisp crimson and midnight sapphire.',
      vectorSrc: '/images/theme-spiderman.svg',
      swatches: ['#eef1f7', '#bd4862', '#4466a6', '#13192b'],
    },
    {
      id: 'winter',
      name: 'December Frost & Silver',
      badge: 'Christmas Theme 1 ❄️',
      subtitle: 'Glacial pearl surfaces, periwinkle-slate accents, multi-depth falling snow & gliding Santa sleigh.',
      vectorSrc: '/images/theme-christmas-tree.svg',
      swatches: ['#eef2f8', '#647fb5', '#8b74b8', '#b86c88'],
    },
    {
      id: 'christmas_classic',
      name: 'Classic Pine & Gold Garland',
      badge: 'Christmas Theme 2 🎄',
      subtitle: 'Realistic evergreen & gold-bauble top garland, realistic Christmas tree, falling snow & Santa sleigh.',
      vectorSrc: '/images/realistic-christmas-tree.svg',
      swatches: ['#f3f1ec', '#2c5243', '#c99e57', '#8b1e24'],
    },
    {
      id: 'velvet',
      name: 'Velvet Rose & Cashmere',
      badge: 'Classic Atelier',
      subtitle: 'Muted dusty rose-mauve and soft plum on warm alabaster surfaces.',
      vectorSrc: '/images/theme-spring.svg',
      swatches: ['#f4eef3', '#b36886', '#8370ad', '#eae0e8'],
    },
  ];

  // Subtle ambient frost motes (delicate dots, zero emojis)
  const ZEHRA_SNOWFLAKES: Array<{
    left: string;
    size: number;
    dur: string;
    delay: string;
    layer: 'near' | 'mid' | 'far';
    opacity: number;
    sway: 'left' | 'right';
  }> = [
    // Near Soft-Focus Bokeh Flakes (8)
    { left: '6%', size: 12, dur: '11s', delay: '0s', layer: 'near', opacity: 0.78, sway: 'right' },
    { left: '19%', size: 14, dur: '13s', delay: '3.2s', layer: 'near', opacity: 0.72, sway: 'left' },
    { left: '34%', size: 11, dur: '10.5s', delay: '6.1s', layer: 'near', opacity: 0.8, sway: 'right' },
    { left: '49%', size: 15, dur: '14s', delay: '1.8s', layer: 'near', opacity: 0.68, sway: 'left' },
    { left: '63%', size: 12, dur: '12s', delay: '4.7s', layer: 'near', opacity: 0.76, sway: 'right' },
    { left: '77%', size: 13, dur: '13.5s', delay: '2.4s', layer: 'near', opacity: 0.74, sway: 'left' },
    { left: '88%', size: 11, dur: '11.5s', delay: '5.5s', layer: 'near', opacity: 0.78, sway: 'right' },
    { left: '95%', size: 14, dur: '12.8s', delay: '0.9s', layer: 'near', opacity: 0.7, sway: 'left' },

    // Midground Crisp Snowflakes (20)
    { left: '3%', size: 6, dur: '13s', delay: '0.5s', layer: 'mid', opacity: 0.9, sway: 'right' },
    { left: '9%', size: 5, dur: '15s', delay: '2.1s', layer: 'mid', opacity: 0.85, sway: 'left' },
    { left: '14%', size: 7, dur: '12.5s', delay: '4.4s', layer: 'mid', opacity: 0.92, sway: 'right' },
    { left: '21%', size: 5.5, dur: '16s', delay: '1.1s', layer: 'mid', opacity: 0.86, sway: 'left' },
    { left: '26%', size: 6.5, dur: '13.8s', delay: '5.8s', layer: 'mid', opacity: 0.9, sway: 'right' },
    { left: '31%', size: 5, dur: '15.2s', delay: '3.0s', layer: 'mid', opacity: 0.84, sway: 'left' },
    { left: '37%', size: 7, dur: '12.2s', delay: '6.6s', layer: 'mid', opacity: 0.92, sway: 'right' },
    { left: '42%', size: 5.5, dur: '14.6s', delay: '0.8s', layer: 'mid', opacity: 0.88, sway: 'left' },
    { left: '47%', size: 6, dur: '13.4s', delay: '4.1s', layer: 'mid', opacity: 0.9, sway: 'right' },
    { left: '53%', size: 7, dur: '15.8s', delay: '2.3s', layer: 'mid', opacity: 0.92, sway: 'left' },
    { left: '58%', size: 5, dur: '12.9s', delay: '5.1s', layer: 'mid', opacity: 0.85, sway: 'right' },
    { left: '64%', size: 6.5, dur: '14.4s', delay: '1.6s', layer: 'mid', opacity: 0.9, sway: 'left' },
    { left: '69%', size: 5.5, dur: '16.2s', delay: '3.7s', layer: 'mid', opacity: 0.86, sway: 'right' },
    { left: '74%', size: 7, dur: '13.1s', delay: '6.2s', layer: 'mid', opacity: 0.92, sway: 'left' },
    { left: '79%', size: 5, dur: '15.4s', delay: '0.4s', layer: 'mid', opacity: 0.85, sway: 'right' },
    { left: '84%', size: 6.5, dur: '12.6s', delay: '4.9s', layer: 'mid', opacity: 0.9, sway: 'left' },
    { left: '89%', size: 5.5, dur: '14.8s', delay: '2.7s', layer: 'mid', opacity: 0.88, sway: 'right' },
    { left: '93%', size: 6.5, dur: '13.6s', delay: '5.4s', layer: 'mid', opacity: 0.9, sway: 'left' },
    { left: '97%', size: 5, dur: '15.1s', delay: '1.9s', layer: 'mid', opacity: 0.84, sway: 'right' },
    { left: '16%', size: 6, dur: '14.1s', delay: '6.9s', layer: 'mid', opacity: 0.88, sway: 'left' },

    // Background Fine Snow Dust (20)
    { left: '2%', size: 3, dur: '18s', delay: '0.2s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '7%', size: 3.5, dur: '20s', delay: '3.5s', layer: 'far', opacity: 0.78, sway: 'right' },
    { left: '12%', size: 2.5, dur: '19s', delay: '6.8s', layer: 'far', opacity: 0.68, sway: 'left' },
    { left: '17%', size: 3.5, dur: '21s', delay: '1.4s', layer: 'far', opacity: 0.76, sway: 'right' },
    { left: '24%', size: 3, dur: '18.5s', delay: '4.6s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '29%', size: 2.5, dur: '22s', delay: '2.8s', layer: 'far', opacity: 0.66, sway: 'right' },
    { left: '35%', size: 3.5, dur: '19.5s', delay: '5.9s', layer: 'far', opacity: 0.78, sway: 'left' },
    { left: '40%', size: 3, dur: '20.5s', delay: '0.9s', layer: 'far', opacity: 0.72, sway: 'right' },
    { left: '45%', size: 2.5, dur: '18.2s', delay: '4.0s', layer: 'far', opacity: 0.68, sway: 'left' },
    { left: '51%', size: 3.5, dur: '21.5s', delay: '7.1s', layer: 'far', opacity: 0.76, sway: 'right' },
    { left: '56%', size: 3, dur: '19.2s', delay: '2.2s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '61%', size: 2.5, dur: '20.8s', delay: '5.3s', layer: 'far', opacity: 0.68, sway: 'right' },
    { left: '66%', size: 3.5, dur: '18.8s', delay: '1.3s', layer: 'far', opacity: 0.78, sway: 'left' },
    { left: '71%', size: 3, dur: '21.2s', delay: '4.5s', layer: 'far', opacity: 0.72, sway: 'right' },
    { left: '76%', size: 2.5, dur: '19.8s', delay: '6.4s', layer: 'far', opacity: 0.66, sway: 'left' },
    { left: '81%', size: 3.5, dur: '20.2s', delay: '3.1s', layer: 'far', opacity: 0.76, sway: 'right' },
    { left: '86%', size: 3, dur: '18.6s', delay: '5.7s', layer: 'far', opacity: 0.72, sway: 'left' },
    { left: '91%', size: 2.5, dur: '21.8s', delay: '1.7s', layer: 'far', opacity: 0.68, sway: 'right' },
    { left: '94%', size: 3.5, dur: '19.4s', delay: '4.2s', layer: 'far', opacity: 0.78, sway: 'left' },
    { left: '99%', size: 3, dur: '20.6s', delay: '2.6s', layer: 'far', opacity: 0.72, sway: 'right' },
  ];

  const ZEHRA_DAILY_THOUGHTS: string[] = [
    'Begin this month with quiet confidence — your Clinical SAS foundation is strong and unmistakable ✨',
    'Clarity in code and grace in communication set you apart in every biometrics room 🌸',
    'Small, consistent steps today create extraordinary career milestones tomorrow 💜',
    'Your precision with SDTM, ADaM & SAS Macros brings real value to clinical research ✨',
    'Trust the preparation you have already poured into your craft — you are ready 🌷',
    'Every thoughtful outreach message opens a door to a team that needs your talent 💫',
    'Calm focus turns complex clinical datasets into clear, regulatory-ready stories ✨',
    'You belong in rooms where analytical excellence and warmth are celebrated 🌸',
    'Progress does not need to be loud to be powerful — keep moving forward gracefully 💜',
    'Your dedication to clean, reproducible SAS programming speaks louder than any resume line ✨',
    'Step into every conversation knowing your skills solve real clinical trial challenges 🌷',
    'Patience and persistence are your quiet superpowers — the right role is aligning 💫',
    'Celebrate how far you have come in mastering clinical programming and global standards ✨',
    'Today is a wonderful day to show up with poise, curiosity, and self-belief 🌸',
    'Great biometrics teams look for reliability, attention to detail, and heart — you have all three 💜',
    'Give yourself credit for every concept mastered, every macro debugged, and every application sent ✨',
    'Confidence grows each time you articulate your Clinical SAS work clearly and calmly 🌷',
    'Your career path is uniquely yours — let elegance and focus guide your next step 💫',
    'Even a single focused hour today compounds into lasting professional momentum ✨',
    'Stay open to global possibilities — your skills travel across borders effortlessly 🌸',
    'Kindness toward yourself keeps your mind sharp, creative, and resilient 💜',
    'You bring structure to complexity and clarity to clinical data — own that strength ✨',
    'Every interview is simply a two-way conversation about how you can help a team succeed 🌷',
    'Let go of hurry; steady, intentional action always finds its reward 💫',
    'Your analytical mind and calm presence are a rare and valuable combination ✨',
    'Today holds fresh opportunities — meet them with an open mind and a warm smile 🌸',
    'Behind every validated TLF is discipline and care — qualities every sponsor admires 💜',
    'You are building a career of substance, elegance, and lasting impact ✨',
    'Breathe deeply, trust your preparation, and let your natural competence shine 🌷',
    'End the month proud of your resilience, growth, and unwavering dedication 💫',
    'New chapters reward those who prepare with heart and step forward with courage ✨',
  ];

  const [calNotesByDate, setCalNotesByDate] = useState<Record<string, string>>({});
  const [calNoteDraft, setCalNoteDraft] = useState<string>('');
  const [calViewDate, setCalViewDate] = useState<Date>(() => new Date(2026, 11, 1));
  const [todayIso, setTodayIso] = useState<string>('2026-12-14');
  const [zehraGreeting, setZehraGreeting] = useState<string>('Welcome back');
  const [calSelectedIso, setCalSelectedIso] = useState<string>('2026-12-14');

  useEffect(() => {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, '0');
    const d = String(now.getDate()).padStart(2, '0');
    const liveIso = `${y}-${m}-${d}`;

    setTodayIso(liveIso);
    setCalSelectedIso(liveIso);
    setCalViewDate(new Date(y, now.getMonth(), 1));

    const hr = now.getHours();
    setZehraGreeting(hr < 12 ? 'Good morning' : hr < 17 ? 'Good afternoon' : 'Good evening');

    try {
      const savedNotes = window.localStorage.getItem('zehra_calendar_notes_v1');
      if (savedNotes) {
        const parsed = JSON.parse(savedNotes);
        if (parsed && typeof parsed === 'object') {
          setCalNotesByDate(parsed);
          setCalNoteDraft(parsed[liveIso] || '');
        }
      }
    } catch {
      // Ignore storage read issue
    }
  }, []);

  const handleSaveCalDayNote = (isoDate: string, textValue: string) => {
    setCalNoteDraft(textValue);
    setCalNotesByDate((prev) => {
      const next = { ...prev };
      if (textValue.trim()) {
        next[isoDate] = textValue;
      } else {
        delete next[isoDate];
      }
      try {
        window.localStorage.setItem('zehra_calendar_notes_v1', JSON.stringify(next));
      } catch {
        // Ignore storage write issue
      }
      return next;
    });
  };
  const [atelierSelectedDate, setAtelierSelectedDate] = useState<string>('');
  const [atelierStatusFilter, setAtelierStatusFilter] = useState<'all' | 'upcoming' | 'completed'>('all');
  const [atelierMonthOffset, setAtelierMonthOffset] = useState<number>(0);
  const [atelierAffirmationIdx, setAtelierAffirmationIdx] = useState<number>(0);
  const [atelierPrepChecks, setAtelierPrepChecks] = useState<Record<string, boolean>>({
    cdisc: true,
    resume: true,
    lighting: false,
    questions: false,
  });

  const ATELIER_AFFIRMATIONS = [
    'Your Clinical SAS, CDISC SDTM/ADaM & TLF validation mastery speaks for itself ✨',
    'Poised, prepared, and analytical — every conversation is a step toward your ideal biometrics team 🌸',
    'Walk through your PROC SQL & SAS Macro problem-solving with calm confidence 💜',
    'Great biostatistics teams value clarity, precision, and warmth — you bring all three ✨',
  ];

  // Automatically clear any collapsed text caret placed outside editable inputs/textareas
  useEffect(() => {
    const clearStrayCaret = () => {
      const active = document.activeElement as HTMLElement | null;
      if (
        active &&
        (active.tagName === 'INPUT' ||
          active.tagName === 'TEXTAREA' ||
          active.isContentEditable)
      ) {
        return;
      }
      const sel = window.getSelection();
      if (!sel || sel.rangeCount === 0) return;

      const anchorNode = sel.anchorNode;
      const anchorEl =
        anchorNode?.nodeType === Node.ELEMENT_NODE
          ? (anchorNode as HTMLElement)
          : anchorNode?.parentElement;

      if (anchorEl && anchorEl.closest('input, textarea, [contenteditable="true"]') !== null) {
        return;
      }

      if (sel.isCollapsed) {
        sel.removeAllRanges();
      }
    };

    const blockF7CaretToggle = (e: KeyboardEvent) => {
      if (e.key === 'F7') {
        e.preventDefault();
        clearStrayCaret();
      }
    };

    document.addEventListener('selectionchange', clearStrayCaret);
    document.addEventListener('mouseup', clearStrayCaret);
    document.addEventListener('keyup', clearStrayCaret);
    window.addEventListener('keydown', blockF7CaretToggle);

    return () => {
      document.removeEventListener('selectionchange', clearStrayCaret);
      document.removeEventListener('mouseup', clearStrayCaret);
      document.removeEventListener('keyup', clearStrayCaret);
      window.removeEventListener('keydown', blockF7CaretToggle);
    };
  }, []);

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
  const [zehraTheme, setZehraTheme] = useState<'light' | 'dark'>('light');
  const [zehraTipIndex, setZehraTipIndex] = useState<number>(0);
  const [showRawCompanyText, setShowRawCompanyText] = useState<boolean>(false);

  const ZEHRA_CAREER_SPARKLES = [
    'CDISC SDTM & ADaM programming puts you in high demand across global CROs ✨',
    'Base SAS + PROC SQL + SAS Macros + TLF validation = complete clinical trial impact 🌸',
    'Global remote & relocation biometrics teams value clean, reproducible SAS code 💜',
    'A warm referral note to a Statistical Programming Manager boosts response rates 3x ✨',
    'Every tailored application brings your next Clinical SAS role closer 🚀',
  ];

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem('zehra_studio_theme');
      if (saved === 'dark' || saved === 'light') {
        setZehraTheme(saved);
        document.documentElement.setAttribute('data-theme', saved);
      } else {
        document.documentElement.setAttribute('data-theme', 'light');
      }
    } catch {
      document.documentElement.setAttribute('data-theme', 'light');
    }
  }, []);

  const toggleZehraTheme = () => {
    const next = zehraTheme === 'light' ? 'dark' : 'light';
    setZehraTheme(next);
    try {
      window.localStorage.setItem('zehra_studio_theme', next);
      document.documentElement.setAttribute('data-theme', next);
    } catch {
      // Ignore storage error
    }
    showPopup(
      'info',
      next === 'dark'
        ? 'Switched to Midnight Velvet Dark Mode 🌙'
        : 'Switched to Rose Quartz Light Mode ☀️',
      'Zehra Studio Theme'
    );
  };
  const [generatingCompanyAboutId, setGeneratingCompanyAboutId] = useState<string | null>(null);

  const fetchCompanyAboutSummary = async (
    companyName: string,
    domain: string = '',
    careersUrl: string = '',
    notes: string = ''
  ): Promise<string> => {
    const matched = findMatchingWorldwideCro(companyName);
    const localFallback = matched
      ? `${matched.name} is a ${matched.category} specializing in ${matched.focus}. Active hiring regions include ${matched.locations.slice(0, 4).join(', ')}.`
      : `${companyName} is a life sciences and clinical research organization supporting clinical trials, statistical programming (Base SAS, SAS Enterprise Guide, CDISC SDTM/ADaM), and regulatory analytics.`;

    try {
      const res = await fetch(`${API_URL}/api/company/about`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          company_name: companyName,
          domain: domain || matched?.category || '',
          careers_url: careersUrl || matched?.careersUrl || '',
          notes,
        }),
      });
      if (!res.ok) return localFallback;
      const data = await res.json();
      return data.about || data.summary || data.description || localFallback;
    } catch {
      return localFallback;
    }
  };

  const handleGenerateCompanyAbout = async (compItem: any) => {
    const compName = compItem.name || compItem.company_name || '';
    if (!compName) return;
    setGeneratingCompanyAboutId(compItem.id || compName);
    try {
      const aboutText = await fetchCompanyAboutSummary(
        compName,
        compItem.domain || compItem.sector || '',
        compItem.careers_url || '',
        compItem.notes || ''
      );

      if (compItem.id) {
        // Try updating whichever summary column exists in your Supabase table
        for (const col of ['summary', 'about', 'description', 'overview']) {
          const { error } = await supabase
            .from('companies')
            .update({ [col]: aboutText })
            .eq('id', compItem.id);
          if (!error) break;
        }
      }

      if (typeof loadAllData === 'function' && user?.id) {
        await loadAllData(user.id);
      }
      showPopup('success', `Generated "About ${compName}" overview!`, 'About Updated');
    } catch (err: any) {
      showPopup('error', err?.message || 'Could not generate company overview.');
    } finally {
      setGeneratingCompanyAboutId(null);
    }
  };
  const [alertCompanyFilter, setAlertCompanyFilter] = useState<string>('ALL');
  const [alertLocationFilter, setAlertLocationFilter] = useState<string>('ALL');
  const [alertSearchFilter, setAlertSearchFilter] = useState<string>('');
  const [profileDropdownCompany, setProfileDropdownCompany] = useState<string>('');
  const [quickScanning, setQuickScanning] = useState<boolean>(false);
  const [expandedOutreachCards, setExpandedOutreachCards] = useState<Record<string, boolean>>({});

  const addCompanyToTargetList = (companyName: string) => {
    const cleanName = companyName.trim();
    if (!cleanName) return;
    const currentList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    if (currentList.some((c) => c.toLowerCase() === cleanName.toLowerCase())) {
      showPopup('warning', `${cleanName} is already in your Target Companies.`, 'No Changes');
      return;
    }
    const nextList = [...currentList, cleanName];
    setTargetCompaniesInput(nextList.join(', '));
    showPopup('success', `Added ${cleanName} — click Save Profile to lock in.`, 'Company Selected');
  };

  const removeCompanyFromTargetList = (companyName: string) => {
    const currentList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const nextList = currentList.filter((c) => c.toLowerCase() !== companyName.toLowerCase());
    setTargetCompaniesInput(nextList.join(', '));
    showPopup('info', `Removed ${companyName} from draft list.`, 'Company Removed');
  };

  const applyCompanyPresetGroup = (presetType: 'tier1' | 'chennai' | 'all') => {
    const currentList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const existingLower = new Set(currentList.map((c) => c.toLowerCase()));
    let candidates: string[] = [];
    if (presetType === 'tier1') {
      candidates = CRO_DIRECTORY_LIST.filter((c) => c.category.includes('Tier-1')).map((c) => c.name);
    } else if (presetType === 'chennai') {
      candidates = CRO_DIRECTORY_LIST.filter((c) => c.locations.includes('Chennai')).map((c) => c.name);
    } else {
      candidates = CRO_DIRECTORY_LIST.map((c) => c.name);
    }
    const toAdd = candidates.filter((name) => !existingLower.has(name.toLowerCase()));
    if (toAdd.length === 0) {
      showPopup('warning', 'All companies from that preset are already added.', 'No Changes');
      return;
    }
    setTargetCompaniesInput([...currentList, ...toAdd].join(', '));
    showPopup('success', `Added ${toAdd.length} companies! Click Save Profile to update alerts.`, 'Preset Applied');
  };

  const handleQuickGlobalScan = async () => {
    if (quickScanning) return;
    setQuickScanning(true);
    showPopup('info', 'Scanning global & Indian CRO boards for Clinical SAS roles...', 'Scan Started');
    try {
      const res = await fetch(`${API_URL}/api/jobs/discover`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: user?.id }),
      });
      if (!res.ok) throw new Error('Scan request returned an error');
      const data = await res.json();
      const addedCount = data?.new_alerts ?? data?.inserted ?? 0;
      showPopup(
        'success',
        addedCount > 0
          ? `Found ${addedCount} new Clinical SAS role(s)! Refreshing feed...`
          : 'Scan complete — your alert feed is up to date.',
        'Scan Complete'
      );
      if (typeof loadAllData === 'function' && user?.id) {
        await loadAllData(user.id);
      }
    } catch {
      showPopup('error', 'Could not reach backend scanner. Check that port 8000 is running.');
    } finally {
      setQuickScanning(false);
    }
  };
  const [selectedCroLocation, setSelectedCroLocation] = useState<string>('All Locations');
  const [croSearchQuery, setCroSearchQuery] = useState<string>('');

  const CRO_LOCATION_OPTIONS = [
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
  ];

  const CRO_DIRECTORY_LIST = WORLDWIDE_CRO_DIRECTORY;

  const handleToggleCroTarget = async (croName: string) => {
    const existingList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const alreadyExists = existingList.some((c) => c.toLowerCase() === croName.toLowerCase());
    if (alreadyExists) {
      showPopup('warning', `${croName} is already in your Target Companies list.`, 'No Changes');
      return;
    }
    const updatedList = [...existingList, croName];
    const updatedInput = updatedList.join(', ');
    setTargetCompaniesInput(updatedInput);

    if (user?.id) {
      try {
        await supabase
          .from('profiles')
          .update({ target_companies: updatedList })
          .eq('id', user.id);
      } catch {
        // Local state updated even if offline
      }
    }
    showPopup('success', `Added ${croName} to your automated SAS job alert targets!`, 'CRO Added');
  };

  const handleAddAllFilteredCros = async (filteredList: Array<{ name: string }>) => {
    const existingList = (targetCompaniesInput || '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const existingLower = new Set(existingList.map((c) => c.toLowerCase()));
    const newNames = filteredList
      .map((c) => c.name)
      .filter((name) => !existingLower.has(name.toLowerCase()));

    if (newNames.length === 0) {
      showPopup('warning', `All CROs for ${selectedCroLocation} are already in your Target Companies.`, 'No Changes');
      return;
    }
    const updatedList = [...existingList, ...newNames];
    setTargetCompaniesInput(updatedList.join(', '));

    if (user?.id) {
      try {
        await supabase
          .from('profiles')
          .update({ target_companies: updatedList })
          .eq('id', user.id);
      } catch {
        // Local state updated
      }
    }
    showPopup(
      'success',
      `Added ${newNames.length} CRO${newNames.length > 1 ? 's' : ''} (${selectedCroLocation}) to your alert targets!`,
      'Bulk CROs Added'
    );
  };
  const [mobileMoreOpen, setMobileMoreOpen] = useState(false);
  const [banner, _setBanner] = useState<{ type: 'success' | 'error' | 'info' | 'warning'; text: string } | null>(null);
  const lastSavedProfileRef = useRef<string>('');
  const [popups, setPopups] = useState<
    Array<{
      id: number;
      type: 'success' | 'error' | 'info' | 'warning';
      title: string;
      text: string;
      remainingMs: number;
      totalMs: number;
      paused: boolean;
      closing: boolean;
    }>
  >([]);

  useEffect(() => {
    if (popups.length === 0) return;
    const interval = setInterval(() => {
      setPopups((prev) =>
        prev
          .map((p) => {
            if (p.paused) return p;
            const nextMs = p.remainingMs - 100;
            return {
              ...p,
              remainingMs: nextMs,
              closing: nextMs <= 300,
            };
          })
          .filter((p) => p.remainingMs > 0)
      );
    }, 100);
    return () => clearInterval(interval);
  }, [popups.length]);

  const showPopup = (
    type: 'success' | 'error' | 'info' | 'warning',
    text: string,
    customTitle?: string
  ) => {
    const id = Date.now() + Math.floor(Math.random() * 100000);
    const title =
      customTitle ||
      (type === 'success'
        ? 'Saved Successfully'
        : type === 'warning'
        ? 'No Changes'
        : type === 'error'
        ? 'Action Error'
        : 'Action Completed');

    setPopups((prev) => [
      ...prev.slice(-2),
      {
        id,
        type,
        title,
        text,
        remainingMs: type === 'error' || type === 'warning' ? 12000 : 8000,
        totalMs: type === 'error' || type === 'warning' ? 12000 : 8000,
        paused: false,
        closing: false,
      },
    ]);
  };

  const setBanner = (
    val: { type: 'success' | 'error' | 'info' | 'warning'; text: string } | null
  ) => {
    _setBanner(val);
    if (val && val.text) {
      showPopup(val.type, val.text);
    }
  };

  // Core Data States
  const [profile, setProfile] = useState<Profile | null>(null);
  const [resumes, setResumes] = useState<ResumeItem[]>([]);
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [companies, setCompanies] = useState<CompanyItem[]>([]);
  const [contacts, setContacts] = useState<ReferralContact[]>([]);
  const [interviews, setInterviews] = useState<InterviewItem[]>([]);

  // Quick-Apply & Custom PDF Drawer State
  const [quickApplyApp, setQuickApplyApp] = useState<ApplicationItem | null>(null);
  const customPdfInputRef = useRef<HTMLInputElement | null>(null);
  const [uploadingCustomForAppId, setUploadingCustomForAppId] = useState<string | null>(null);

  // Analyze & Tailor Form
  const [jobTitle, setJobTitle] = useState('');
  const [jobCompany, setJobCompany] = useState('');
  const [jobLocation, setJobLocation] = useState('');
  const [jobUrl, setJobUrl] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [latestAnalysis, setLatestAnalysis] = useState<any>(null);

  // Company Board & Referrals Form
  const [newCompanyName, setNewCompanyName] = useState('');
  const [newCompanyIndustry, setNewCompanyIndustry] = useState('');
  const [newCompanyCareers, setNewCompanyCareers] = useState('');
  const [newCompanyNotes, setNewCompanyNotes] = useState('');
  const [refCompany, setRefCompany] = useState('');
  const [refRole, setRefRole] = useState('');
  const [refResult, setRefResult] = useState<any>(null);
  const [generatingRef, setGeneratingRef] = useState(false);

  // Reviews & Salary Tab
  const [insightCompany, setInsightCompany] = useState('');
  const [insightRole, setInsightRole] = useState('');
  const [insightLocation, setInsightLocation] = useState('India');
  const [insightData, setInsightData] = useState<any>(null);
  const [loadingInsights, setLoadingInsights] = useState(false);

// Interview Calendar Form & View
  const [calMonth, setCalMonth] = useState<Date | null>(null);

  useEffect(() => {
    const now = new Date();
    setCalMonth(new Date(now.getFullYear(), now.getMonth(), 1));
  }, []);

  const [intCompany, setIntCompany] = useState('');
  const [intRole, setIntRole] = useState('');
  const [intRound, setIntRound] = useState('Technical Round 1');
  const [intDateTime, setIntDateTime] = useState('');
  const [intDuration, setIntDuration] = useState(45);
  const [intLink, setIntLink] = useState('');
  const [intInterviewers, setIntInterviewers] = useState('');
  const [intNotes, setIntNotes] = useState('');
  const [savingInterview, setSavingInterview] = useState(false);

  // Multi-AI Interview Prep Studio
  const [prepAppId, setPrepAppId] = useState('');
  const [prepCompany, setPrepCompany] = useState('');
  const [prepRole, setPrepRole] = useState('');
  const [prepDescription, setPrepDescription] = useState('');
  const [prepData, setPrepData] = useState<any>(null);
  const [loadingPrep, setLoadingPrep] = useState(false);

  // Profile & Settings Form
  const [fullName, setFullName] = useState('');
  const [targetCompaniesInput, setTargetCompaniesInput] = useState('');
  const [phone, setPhone] = useState('');
  const [linkedinUrl, setLinkedinUrl] = useState('');
  const [currentLocation, setCurrentLocation] = useState('');
  const [noticePeriod, setNoticePeriod] = useState('');
  const [expectedSalary, setExpectedSalary] = useState('');
  const [minNotifyScore, setMinNotifyScore] = useState(70);
  const [savingProfile, setSavingProfile] = useState(false);
  const [uploadingResume, setUploadingResume] = useState(false);
  const [discoverCompanies, setDiscoverCompanies] = useState('');
  const [portalSearchRole, setPortalSearchRole] = useState('Clinical SAS Programmer');
  const [portalSearchCity, setPortalSearchCity] = useState('Chennai');
  const [discoveringJobs, setDiscoveringJobs] = useState(false);
  const [runningAutoQueue, setRunningAutoQueue] = useState(false);
  const [atsScanResult, setAtsScanResult] = useState<any>(null);
  const [alertFilterMode, setAlertFilterMode] = useState<'all' | 'pending' | 'fresh' | 'past' | 'high'>('all');
  const [alertSourceFilter, setAlertSourceFilter] = useState<string>('all');
  const [alertSearchQuery, setAlertSearchQuery] = useState<string>('');
  const [alertLayout, setAlertLayout] = useState<'cards' | 'compact'>('cards');

  const unreadCount = useMemo(
    () => notifications.filter((n) => !n.is_read || n.decision === 'pending').length,
    [notifications]
  );

  // Initial Auth + Data Load + Realtime Subscription
  useEffect(() => {
    let channel: any;
    let cancelled = false;

    const init = async () => {
      const { data } = await supabase.auth.getSession();
      const session = data.session;
      if (!session) {
        router.push('/login');
        return;
      }

      setUser(session.user);
      setToken(session.access_token);
      await loadAllData(session.user.id);
      setLoading(false);
      if (cancelled) return;

      // Live push alerts when discover_jobs.py or backend inserts a notification
      channel = supabase
        .channel(`notifications_${session.user.id}_${Date.now()}`)
        .on(
          'postgres_changes',
          {
            event: 'INSERT',
            schema: 'public',
            table: 'notifications',
            filter: `user_id=eq.${session.user.id}`,
          },
          (payload) => {
            const incoming = payload.new as NotificationItem;
            setNotifications((prev) => [incoming, ...prev]);
            setBanner({
              type: 'info',
              text: `New ${incoming.match_score ?? ''}% match at ${incoming.company_name}: ${incoming.job_title}`,
            });
          }
        )
        .subscribe();
    };

    init();
    return () => {
      cancelled = true;
      if (channel) supabase.removeChannel(channel);
    };
  }, [router]);

  const loadAllData = async (uid: string) => {
    const [profRes, resRes, appRes, notifRes, compRes, contRes, intRes] = await Promise.all([
      supabase.from('profiles').select('*').eq('id', uid).maybeSingle(),
      supabase.from('resumes').select('*').eq('user_id', uid).order('created_at', { ascending: false }),
      supabase
        .from('applications')
        .select('*, jobs(*)')
        .eq('user_id', uid)
        .order('created_at', { ascending: false }),
      supabase
        .from('notifications')
        .select('*')
        .eq('user_id', uid)
        .order('created_at', { ascending: false }),
      supabase.from('companies').select('*').eq('user_id', uid).order('created_at', { ascending: false }),
      supabase
        .from('referral_contacts')
        .select('*')
        .eq('user_id', uid)
        .order('created_at', { ascending: false }),
      supabase.from('interviews').select('*').eq('user_id', uid).order('scheduled_at', { ascending: true }),
    ]);

    if (!profRes.data && !lastSavedProfileRef.current) { lastSavedProfileRef.current = JSON.stringify({ full_name: '', phone: '', linkedin_url: '', current_location: '', notice_period: '', expected_salary: '', min_notify_score: 70, target_companies: '' }); }
      if (profRes.data) {
      const p = profRes.data as Profile;
      setProfile(p);
      setFullName(p.full_name || '');
        lastSavedProfileRef.current = JSON.stringify({ full_name: (p.full_name || '').trim(), phone: (p.phone || '').trim(), linkedin_url: (p.linkedin_url || '').trim(), current_location: (p.current_location || '').trim(), notice_period: (p.notice_period || '').trim(), expected_salary: (p.expected_salary || '').trim(), min_notify_score: Number(p.min_notify_score ?? 70), target_companies: (Array.isArray(p.target_companies) ? p.target_companies.map((s: any) => String(s).trim()).filter(Boolean).join(',') : '') });
      setTargetCompaniesInput((p.target_companies || []).join(', '));
      setPhone(p.phone || '');
      setLinkedinUrl(p.linkedin_url || '');
      setCurrentLocation(p.current_location || '');
      setNoticePeriod(p.notice_period || '');
      setExpectedSalary(p.expected_salary || '');
      setMinNotifyScore(p.min_notify_score ?? 70);
    }
    if (resRes.data) setResumes(resRes.data as ResumeItem[]);
    if (appRes.data) setApplications(appRes.data as ApplicationItem[]);
    if (notifRes.data) setNotifications(notifRes.data as NotificationItem[]);
    if (compRes.data) setCompanies(compRes.data as CompanyItem[]);
    if (contRes.data) setContacts(contRes.data as ReferralContact[]);
    if (intRes.data) setInterviews(intRes.data as InterviewItem[]);
  };

  const authHeaders = () => ({
    Authorization: `Bearer ${token}`,
    'Content-Type': 'application/json',
  });

  const copyText = async (text: string, label = 'Copied to clipboard') => {
    try {
      await navigator.clipboard.writeText(text);
      setBanner({ type: 'success', text: label });
    } catch {
      setBanner({ type: 'error', text: 'Clipboard blocked by browser—select and copy manually.' });
    }
  };

  // 1. Notification Decision: Apply Automatically vs. Apply Manually
  const handleDismissNotification = async (notif: NotificationItem) => {
    try {
      const { error } = await supabase
        .from('notifications')
        .update({ decision: 'dismissed', is_read: true })
        .eq('id', notif.id);
      if (error) {
        const fallback = await supabase
          .from('notifications')
          .update({ decision: 'skipped', is_read: true })
          .eq('id', notif.id);
        if (fallback.error) throw fallback.error;
      }
      setNotifications((prev) => prev.filter((item) => item.id !== notif.id));
      showPopup('info', `Dismissed ${notif.job_title} at ${notif.company_name}.`, 'Alert Dismissed');
    } catch (err: any) {
      showPopup('error', err?.message || 'Could not dismiss alert.');
    }
  };

  const [referralPersonInputs, setReferralPersonInputs] = useState<Record<string, { name: string; role: string; reply: string }>>({});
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
        headers: authHeaders(),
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
      const greeting = entry.name.trim() ? `Hi ${entry.name.trim()},` : 'Hi,';
      const localFull = `${greeting} I came across the ${notif.job_title} opening at ${notif.company_name} and would love to be considered. I have hands-on experience in Clinical SAS Programming (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, and CDISC SDTM/ADaM standards) and am open to both remote work and relocation. Would you be open to referring me? Thank you! — ${fullName || 'A Clinical SAS Programmer'}`;
      const localConnect = `${greeting} Clinical SAS Programmer (Base SAS, SAS EG, PROC SQL/Macros, CDISC SDTM/ADaM) interested in ${notif.job_title} at ${notif.company_name}. Open to remote/relocation—would love to connect! — ${(fullName || '').split(' ')[0]}`.slice(0, 280);
      setCustomReferralDrafts((prev) => ({
        ...prev,
        [notif.id]: {
          full: localFull,
          connect: localConnect,
          mode: prev[notif.id]?.mode || 'full',
          loading: false,
        },
      }));
      showPopup('success', `Tailored message prepared for ${entry.name || notif.company_name}!`, 'Message Ready');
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
        headers: authHeaders(),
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
      try {
        await supabase.from('referral_outreach').insert({
          user_id: user.id,
          notification_id: notif.id,
          company_name: notif.company_name,
          job_title: notif.job_title,
          person_name: personName,
          person_role: entry.role || 'Biometrics Team',
          custom_message: activeDraft,
          status,
          reply_snippet: entry.reply || null,
        });
        showPopup(
          'success',
          status === 'replied'
            ? `${personName} marked as Replied!`
            : `Outreach to ${personName} saved!`,
          status === 'replied' ? 'Referral Reply Logged!' : 'Outreach Tracked'
        );
      } catch (err: any) {
        showPopup('error', err?.message || 'Could not save referral status.');
      }
    }
  };

  const handleCopyReferralNote = (notif: NotificationItem) => {
    const sender = fullName || 'A Clinical SAS Programmer';
    const note = `Hi, I came across the ${notif.job_title} opening at ${notif.company_name} and would love to be considered. I have hands-on experience in Clinical SAS Programming (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, and CDISC SDTM/ADaM standards) and am open to both remote work and relocation. I would truly appreciate a referral if my background aligns. Thank you! — ${sender}`;
    navigator.clipboard.writeText(note);
    showPopup(
      'success',
      `Tailored referral outreach message for ${notif.company_name} copied to clipboard!`,
      'Copied Referral Note'
    );
  };

  const handleNotificationDecision = async (
    notif: NotificationItem,
    action: 'auto' | 'manual' | 'dismissed'
  ) => {
    try {
      const res = await fetch(`${API_URL}/api/notifications/${notif.id}/decide`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({ action }),
      });

      if (!res.ok) {
        // Direct Supabase fallback if backend route isn't added yet
        const fallbackStatus =
          action === 'auto' ? 'approved' : action === 'manual' ? 'manual_applying' : 'rejected';
        await supabase
          .from('notifications')
          .update({ is_read: true, decision: action })
          .eq('id', notif.id);
        if (notif.application_id) {
          await supabase
            .from('applications')
            .update({ status: fallbackStatus, apply_mode: action })
            .eq('id', notif.application_id);
        }
      }

      setNotifications((prev) =>
        prev.map((n) => (n.id === notif.id ? { ...n, is_read: true, decision: action } : n))
      );

      if (user) await loadAllData(user.id);

      if (action === 'auto') {
        setBanner({
          type: 'success',
          text: `Queued for Auto-Apply: ${notif.job_title} at ${notif.company_name}.`,
        });
      } else if (action === 'manual') {
        const matchedApp = applications.find((a) => a.id === notif.application_id);
        if (matchedApp) {
          setQuickApplyApp({ ...matchedApp, status: 'manual_applying', apply_mode: 'manual' });
        }
        setActiveTab('kanban');
        setBanner({
          type: 'info',
          text: `Moved to Manual Applying. Use the Quick-Apply Drawer to submit and track status.`,
        });
      }
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message || 'Could not process decision.' });
    }
  };

  // 2. Analyze & Tailor Job
  const handleAnalyzeJob = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!jobTitle.trim() || !jobCompany.trim() || !jobDescription.trim()) return;
    setAnalyzing(true);
    setBanner(null);

    try {
      const res = await fetch(`${API_URL}/api/jobs/analyze`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          title: jobTitle.trim(),
          company: jobCompany.trim(),
          location: jobLocation.trim() || 'Remote / Hybrid',
          job_url: jobUrl.trim(),
          description: jobDescription.trim(),
        }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Job analysis failed');

      setLatestAnalysis(data);

      // Ensure an in-app notification card is also created for immediate decision tracking
      if (user) {
        const appId = data.application_id || data.id || null;
        const score = data.match_score ?? data.analysis?.match_score ?? 80;
        const missing = data.missing_skills ?? data.analysis?.missing_skills ?? [];
        const edits =
          missing.length > 0
            ? missing.map((s: string) => `Highlight or add project evidence for: ${s}`)
            : ['Resume keywords align closely with this job description.'];

        await supabase.from('notifications').insert({
          user_id: user.id,
          application_id: appId,
          company_name: jobCompany.trim(),
          job_title: jobTitle.trim(),
          match_score: score,
          hire_chance: score >= 82 ? 'High' : score >= 68 ? 'Medium' : 'Low',
          chance_reason:
            score >= 82
              ? 'Strong alignment across core technical skills and domain keywords.'
              : 'Good baseline fit; emphasizing missing keywords will boost shortlisting odds.',
          resume_edits: edits,
          referral_leads: [
            {
              role: `Recruiter / Talent Acquisition at ${jobCompany.trim()}`,
              linkedin_search: `https://www.linkedin.com/search/results/people/?keywords=${encodeURIComponent(
                `${jobCompany.trim()} recruiter`
              )}`,
            },
            {
              role: `${jobTitle.trim()} peers at ${jobCompany.trim()}`,
              linkedin_search: `https://www.linkedin.com/search/results/people/?keywords=${encodeURIComponent(
                `${jobCompany.trim()} ${jobTitle.trim()}`
              )}`,
            },
          ],
        });

        await supabase.from('companies').upsert(
          {
            user_id: user.id,
            name: jobCompany.trim(),
            status: 'watching',
          },
          { onConflict: 'user_id,name' }
        );

        await loadAllData(user.id);
      }

      setBanner({
        type: 'success',
        text: 'AI match complete! Tailored PDF generated and added to your Notification Center & Board.',
      });
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message || 'Error analyzing job' });
    } finally {
      setAnalyzing(false);
    }
  };

  // 3. Kanban Status Change (Direct Supabase update)
  const handleStatusChange = async (appId: string, newStatus: string) => {
    const updatePayload: Record<string, any> = { status: newStatus };
    if (newStatus === 'applied') {
      updatePayload.applied_at = new Date().toISOString();
    }

    const { error } = await supabase.from('applications').update(updatePayload).eq('id', appId);
    if (error) {
      setBanner({ type: 'error', text: `Could not update status: ${error.message}` });
      return;
    }

    setApplications((prev) =>
      prev.map((a) => (a.id === appId ? { ...a, ...updatePayload } : a))
    );
    if (quickApplyApp?.id === appId) {
      setQuickApplyApp((prev) => (prev ? { ...prev, ...updatePayload } : null));
    }
  };

  // 4. Open Tailored PDF or Download Canva .DOCX
  const handleOpenTailoredPdf = async (app: ApplicationItem) => {
    if (!app.tailored_resume_path) {
      setBanner({ type: 'error', text: 'No tailored PDF path found for this card yet.' });
      return;
    }
    const { data, error } = await supabase.storage
      .from('resumes')
      .createSignedUrl(app.tailored_resume_path, 3600);
    if (error || !data?.signedUrl) {
      setBanner({ type: 'error', text: 'Could not generate PDF download link.' });
      return;
    }
    window.open(data.signedUrl, '_blank', 'noopener,noreferrer');
  };

  const handleDownloadCanvaDocx = async (appId: string) => {
    try {
      const res = await fetch(`${API_URL}/api/applications/${appId}/export-docx`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) throw new Error('Add the /export-docx route in backend/main.py to export DOCX.');
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `tailored_resume_${appId.slice(0, 8)}.docx`;
      a.click();
      URL.revokeObjectURL(url); window.open('https://www.canva.com/create/resumes/', '_blank', 'noopener,noreferrer');
      setBanner({
        type: 'success',
        text: 'Downloaded editable .DOCX — upload it to Canva, Google Docs, or Word to customize.',
      });
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    }
  };

  const handleCustomPdfUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !uploadingCustomForAppId) return;
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(
        `${API_URL}/api/applications/${uploadingCustomForAppId}/upload-custom-pdf`,
        {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` },
          body: formData,
        }
      );
      if (!res.ok) throw new Error('Custom PDF upload failed.');
      if (user) await loadAllData(user.id);
      setBanner({
        type: 'success',
        text: 'Custom edited PDF attached to this application!',
      });
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setUploadingCustomForAppId(null);
      e.target.value = '';
    }
  };

  // 5. Company Board & Referral Outreach
  const handleAddCompany = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user || !newCompanyName.trim()) return;
    const { error } = await supabase.from('companies').upsert(
      {
        user_id: user.id,
        name: newCompanyName.trim(),
        industry: newCompanyIndustry.trim() || null,
        careers_url: newCompanyCareers.trim() || null,
        notes: newCompanyNotes.trim() || null,
        status: 'watching',
      },
      { onConflict: 'user_id,name' }
    );
    if (error) {
      setBanner({ type: 'error', text: error.message });
      return;
    }
    setNewCompanyName('');
    setNewCompanyIndustry('');
    setNewCompanyCareers('');
    setNewCompanyNotes('');
    // Ensure the newly saved company always has an "About the company" overview
      try {
        const { data: latestRows } = await supabase
          .from('companies')
          .select('*')
          .eq('user_id', user.id)
          .order('created_at', { ascending: false })
          .limit(1);
        const latest = latestRows?.[0];
        if (latest && !(latest.summary || latest.about || latest.description || latest.overview)) {
          const generatedAbout = await fetchCompanyAboutSummary(
            latest.name || '',
            latest.domain || '',
            latest.careers_url || '',
            latest.notes || ''
          );
          for (const col of ['summary', 'about', 'description', 'overview']) {
            const { error } = await supabase
              .from('companies')
              .update({ [col]: generatedAbout })
              .eq('id', latest.id);
            if (!error) break;
          }
        }
      } catch {
        // Non-blocking backfill
      }
      await loadAllData(user.id);
    setBanner({ type: 'success', text: 'Company saved to your Company Intelligence Board.' });
  };

  const handleGenerateReferral = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!refCompany.trim() || !refRole.trim()) return;
    setGeneratingRef(true);
    try {
      const res = await fetch(`${API_URL}/api/referrals/generate`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({ company: refCompany.trim(), role: refRole.trim() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not generate referral outreach');
      setRefResult(data);

      if (user) {
        await supabase.from('referral_contacts').insert({
          user_id: user.id,
          company_name: refCompany.trim(),
          role_title: `${refRole.trim()} / Recruiter`,
          linkedin_url:
            data.recruiter_search_url ||
            `https://www.linkedin.com/search/results/people/?keywords=${encodeURIComponent(
              `${refCompany.trim()} recruiter`
            )}`,
          outreach_message: data.connection_note || data.direct_message || '',
          status: 'suggested',
        });
        await loadAllData(user.id);
      }
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setGeneratingRef(false);
    }
  };

  // 6. Company Reviews & Market Salary Insights
  const handleFetchCompanyInsights = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!insightCompany.trim()) return;
    setLoadingInsights(true);
    try {
      const res = await fetch(`${API_URL}/api/companies/insights`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          company: insightCompany.trim(),
          role: insightRole.trim() || 'Specialist / Engineer',
          location: insightLocation.trim() || 'India',
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not fetch company insights');
      setInsightData(data);
      if (user) await loadAllData(user.id);
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setLoadingInsights(false);
    }
  };

  // 7. Built-In Interview Calendar
  const handleScheduleInterview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user || !intCompany.trim() || !intDateTime) return;
    setSavingInterview(true);
    const { error } = await supabase.from('interviews').insert({
      user_id: user.id,
      company_name: intCompany.trim(),
      job_title: intRole.trim() || 'Role',
      round_name: intRound.trim() || 'Interview Round',
      scheduled_at: new Date(intDateTime).toISOString(),
      duration_minutes: Number(intDuration) || 45,
      meeting_link: intLink.trim() || null,
      interviewer_names: intInterviewers.trim() || null,
      prep_notes: intNotes.trim() || null,
      status: 'scheduled',
    });
    setSavingInterview(false);
    if (error) {
      setBanner({ type: 'error', text: error.message });
      return;
    }
    setIntCompany('');
    setIntRole('');
    setIntDateTime('');
    setIntLink('');
    setIntInterviewers('');
    setIntNotes('');
    await loadAllData(user.id);
    setBanner({ type: 'success', text: 'Interview scheduled on your in-app calendar!' });
  };

  const handleDownloadIcs = (item: InterviewItem) => {
    const start = new Date(item.scheduled_at);
    const end = new Date(start.getTime() + (item.duration_minutes || 45) * 60000);
    const fmt = (d: Date) => d.toISOString().replace(/[-:]/g, '').split('.')[0] + 'Z';
    const ics = [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'PRODID:-//CareerAgent//Calendar//EN',
      'BEGIN:VEVENT',
      `UID:${item.id}@careeragent`,
      `DTSTAMP:${fmt(new Date())}`,
      `DTSTART:${fmt(start)}`,
      `DTEND:${fmt(end)}`,
      `SUMMARY:${item.round_name} - ${item.company_name} (${item.job_title})`,
      `DESCRIPTION:Meeting Link: ${item.meeting_link || 'TBD'}\\nInterviewers: ${
        item.interviewer_names || 'TBD'
      }\\nNotes: ${item.prep_notes || ''}`,
      'END:VEVENT',
      'END:VCALENDAR',
    ].join('\r\n');

    const blob = new Blob([ics], { type: 'text/calendar;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${item.company_name.replace(/\s+/g, '_')}_interview.ics`;
    a.click();
    URL.revokeObjectURL(url); window.open('https://www.canva.com/create/resumes/', '_blank', 'noopener,noreferrer');
  };

  // 8. Multi-AI Interview Prep (Gemini + ChatGPT + Claude)
  const handleSelectPrepJob = (appId: string) => {
    setPrepAppId(appId);
    const found = applications.find((a) => a.id === appId);
    if (found?.jobs) {
      setPrepCompany(found.jobs.company);
      setPrepRole(found.jobs.title);
      setPrepDescription(found.jobs.description || '');
    }
  };

  const handleGenerateInterviewPrep = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prepCompany.trim() || !prepRole.trim()) return;
    setLoadingPrep(true);
    try {
      const res = await fetch(`${API_URL}/api/interviews/prep`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({
          company: prepCompany.trim(),
          role: prepRole.trim(),
          description: prepDescription.trim(),
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Could not generate interview prep');
      setPrepData(data);
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setLoadingPrep(false);
    }
  };

  const externalAiUrls = useMemo(() => {
    const prompt = `Act as a senior hiring manager at ${prepCompany || 'the target company'} interviewing me for ${
      prepRole || 'this role'
    }. Ask me one realistic technical or scenario question at a time, critique my answer, and help me bridge skill gaps.\n\nJob Details:\n${prepDescription.slice(
      0,
      1200
    )}`;
    const q = encodeURIComponent(prompt);
    return {
      chatgpt: prepData?.ai_launchers?.chatgpt_url || `https://chatgpt.com/?q=${q}`,
      claude: prepData?.ai_launchers?.claude_url || `https://claude.ai/new?q=${q}`,
    };
  }, [prepCompany, prepRole, prepDescription, prepData]);

  // 9. Resume Upload & Profile Save
  const handleResumeUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadingResume(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(`${API_URL}/api/resumes/upload`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Resume upload failed');
      if (user) await loadAllData(user.id);
      setBanner({ type: 'success', text: `Uploaded "${file.name}" as your primary resume.` });
    } catch (err: any) {
      setBanner({ type: 'error', text: err.message });
    } finally {
      setUploadingResume(false);
      e.target.value = '';
    }
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    const currentProfileFingerprint = JSON.stringify({ full_name: (fullName || '').trim(), phone: (phone || '').trim(), linkedin_url: (linkedinUrl || '').trim(), current_location: (currentLocation || '').trim(), notice_period: (noticePeriod || '').trim(), expected_salary: (expectedSalary || '').trim(), min_notify_score: Number(minNotifyScore ?? 70), target_companies: (targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean).join(',') });
    if (lastSavedProfileRef.current !== '' && lastSavedProfileRef.current === currentProfileFingerprint) {
      showPopup('warning', 'No changes were made since your last save.', 'No Changes');
      return;
    }
    if (!user) return;
    setSavingProfile(true);
    const companiesList = targetCompaniesInput
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);

    const { error } = await supabase
      .from('profiles')
      .update({
        full_name: fullName.trim() || null,
        target_companies: companiesList,
        phone: phone.trim() || null,
        linkedin_url: linkedinUrl.trim() || null,
        current_location: currentLocation.trim() || null,
        notice_period: noticePeriod.trim() || null,
        expected_salary: expectedSalary.trim() || null,
        min_notify_score: Number(minNotifyScore) || 70,
      })
      .eq('id', user.id);
      lastSavedProfileRef.current = currentProfileFingerprint;

    setSavingProfile(false);
    if (error) {
      setBanner({ type: 'error', text: error.message });
      return;
    }
    setBanner({ type: 'success', text: 'Profile & auto-apply settings saved.' });
  };


  // 10. Trigger Integrated Job Portal Scan & Auto-Apply Queue
  const handleRunJobDiscovery = async () => {
    setDiscoveringJobs(true);
    setAtsScanResult(null);
    setBanner(null);
    try {
      const res = await fetch(`${API_URL}/api/jobs/discover`, {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify({ companies: discoverCompanies || targetCompaniesInput }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Job portal scan failed');
      setAtsScanResult(data);
      if (user) await loadAllData(user.id);
      setBanner({
        type: 'success',
        text: `Scanned ${data.scanned} live ATS postings and added ${data.matched} new match(es) to Job Alerts!`,
      });
      // Keep user on Connected Apps briefly so they can see the scan breakdown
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

  // Calendar grid helpers
  const calendarDays = useMemo(() => {
    if (!calMonth) return [];
    if (!calMonth) return [];
    const year = calMonth.getFullYear();
    const month = calMonth.getMonth();
    const firstDay = new Date(year, month, 1).getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const cells: Array<number | null> = Array(firstDay).fill(null);
    for (let d = 1; d <= daysInMonth; d++) cells.push(d);
    return cells;
  }, [calMonth]);

  if (loading) {
    return (
      <div className="zs-main-workspace min-h-screen flex items-center justify-center bg-slate-50 text-slate-700">
        <p className="text-base font-medium">Loading Career Agent workspace...</p>
      </div>
    );
  }

  const navItems: Array<{ key: TabKey; label: string; shortLabel: string; badge?: number }> = [
    { key: 'notifications', label: 'Job Alerts', shortLabel: 'Alerts', badge: unreadCount },
    { key: 'kanban', label: 'Application Board', shortLabel: 'Board', badge: applications.length },
    { key: 'analyze', label: 'Analyze & Tailor', shortLabel: 'Analyze' },
    { key: 'companies', label: 'Company Board', shortLabel: 'Companies', badge: companies.length }, { key: 'cro_directory', label: 'CRO Directory', shortLabel: 'CROs', badge: CRO_DIRECTORY_LIST.length },
    { key: 'insights', label: 'Reviews & Salary', shortLabel: 'Salary' },
    { key: 'calendar', label: 'Interview Calendar', shortLabel: 'Calendar', badge: interviews.length },
    { key: 'prep', label: 'AI Interview Prep', shortLabel: 'Prep' },
    { key: 'integrations', label: 'Connected Apps', shortLabel: 'Apps', badge: 12 },
    { key: 'settings', label: 'Resume & Profile', shortLabel: 'Profile' },
  ];

  return (
    <div className="min-h-screen overflow-x-hidden bg-slate-50 text-slate-900 flex flex-col md:flex-row pb-20 md:pb-0">
      {/* Hidden input for uploading custom Canva/Word edited PDFs */}
      <input
        ref={customPdfInputRef}
        type="file"
        accept="application/pdf"
        className="hidden"
        onChange={handleCustomPdfUpload}
      />

      <a href="#main-content" className="zs-skip-link">Skip to main content</a>

      {/* Desktop Sidebar */}
      <aside
        aria-label="Primary Navigation"
        className="hidden md:flex md:w-64 md:flex-col md:fixed md:inset-y-0 bg-white border-r border-slate-200 px-4 py-5"
      >
        <div className="flex items-center gap-3 px-2 mb-6">
          <ZehraCrestLogo size={42} />
          <div className="min-w-0">
            <p className="font-bold text-slate-900 truncate">Zehra Studio</p>
            <p className="text-xs text-slate-500 truncate">{user?.email}</p>
          </div>
        </div>

        <nav className="flex-1 overflow-y-auto min-h-0 pr-1 space-y-1">
          {navItems.map((item) => {
            const active = activeTab === item.key;
            return (
              <button type="button"
                key={item.key}
                onClick={() => setActiveTab(item.key)}
                aria-current={active ? 'page' : undefined}
                className={`w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-sm font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                  active
                    ? 'bg-indigo-50 text-indigo-700 font-semibold'
                    : 'text-slate-700 hover:bg-slate-100'
                }`}
              >
            <span className="flex items-center gap-2.5 min-w-0 truncate"><SidebarTabVector tabId={String(item.key)} label={String(item.label)} theme={resolvedStudioTheme} active={activeTab === (item.key)} darkMode={zehraTheme === 'dark'} /><span className="truncate">{item.label}</span></span>
                {typeof item.badge === 'number' && item.badge > 0 && (
                  <span
                    className={`px-2 py-0.5 text-xs rounded-full ${
                      item.key === 'notifications' && unreadCount > 0
                        ? 'bg-rose-600 text-white'
                        : 'bg-slate-200 text-slate-700'
                    }`}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="mb-3 p-3 rounded-2xl border border-pink-200/60 bg-gradient-to-br from-pink-500/10 via-purple-500/10 to-amber-500/10 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-extrabold uppercase tracking-wider text-pink-600">
                ✨ Studio Momentum
              </span>
              <span className="font-zehra-mono text-[11px] font-bold text-purple-600">
                {applications.length} Active
              </span>
            </div>
            <div className="zs-editorial-divider" />
            <div className="flex items-center justify-between text-[11px] text-slate-600">
              <span>Target CROs</span>
              <strong className="font-zehra-mono">
                {(targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean).length}
              </strong>
            </div>
          </div>

          <button
            type="button"
            onClick={() => setThemeStoreOpen(true)}
            className="w-full mb-2 flex items-center justify-between px-3.5 py-2.5 rounded-2xl border border-slate-200 bg-white/80 text-xs font-bold hover:scale-[1.01] transition-all shadow-2xs"
          >
            <span className="flex items-center gap-2">
              <span>{resolvedStudioTheme === 'spiderman' ? '🕷️' : resolvedStudioTheme === 'winter' ? '🎄' : '🎨'}</span>
              <span>Theme Store</span>
            </span>
            <span className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 text-[10px] font-extrabold capitalize">
              {studioThemeMode === 'auto' ? `Auto • ${resolvedStudioTheme}` : resolvedStudioTheme}
            </span>
          </button>

          <button
            type="button"
            onClick={toggleZehraTheme}
            className="w-full mb-2.5 flex items-center justify-between px-3.5 py-2.5 rounded-2xl border border-pink-200/70 bg-gradient-to-r from-pink-500/10 via-purple-500/10 to-amber-500/10 text-xs font-bold hover:scale-[1.01] transition-all"
          >
            <span className="flex items-center gap-2">
              <span>{zehraTheme === 'light' ? '🌙' : '☀️'}</span>
              <span>{zehraTheme === 'light' ? 'Midnight Dark' : 'Rose Light'}</span>
            </span>
            <span className="px-2 py-0.5 rounded-full bg-pink-500/15 text-pink-600 text-[10px] font-extrabold">
              {zehraTheme === 'light' ? 'OFF' : 'ON'}
            </span>
          </button>
          <button type="button"
          onClick={async () => {
            await supabase.auth.signOut();
            router.push('/login');
          }}
          className="mt-4 w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
        >
          Sign Out
        </button>
      </aside>

      {/* Mobile Top Header */}
      <header className="md:hidden sticky top-0 z-30 bg-white border-b border-slate-200 px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="h-8 w-8 rounded-lg zs-pastel-btn text-white shadow-sm flex items-center justify-center font-bold text-sm">Z</div>
          <div className="min-w-0">
            <h1 className="text-base font-bold text-slate-900 truncate">Zehra Studio</h1>
            <p className="text-xs text-slate-500 truncate">{user?.email}</p>
          </div>
        </div>
        <button type="button"
          onClick={() => setActiveTab('notifications')}
          aria-label="Open Job Alerts"
          className="relative px-3 py-2 rounded-xl bg-slate-100 text-slate-800 text-sm font-semibold min-h-[44px]"
        >
          Alerts
          {unreadCount > 0 && (
            <span className="ml-1.5 px-1.5 py-0.5 text-xs rounded-full bg-rose-600 text-white">
              {unreadCount}
            </span>
          )}
        </button>
      </header>

      {/* Main Content Area */}
      <main id="main-content" tabIndex={-1} className="flex-1 md:pl-64 focus:outline-none">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
          {/* Status Banner */}
          

          {/* TAB 1: LIVE JOB ALERTS & DECISION CENTER */}
                              {/* ZEHRA STUDIO HEADER BANNER */}
          <div
            style={{
              background:
                surfaceFinish === 'solid'
                  ? 'var(--zs-surface)'
                  : resolvedStudioTheme === 'spiderman'
                  ? zehraTheme === 'dark'
                    ? 'linear-gradient(125deg, #161d36 0%, #2b1829 52%, #131c33 100%)'
                    : 'linear-gradient(125deg, #f3f6fc 0%, #fdf2f4 52%, #eef4ff 100%)'
                  : resolvedStudioTheme === 'winter'
                  ? zehraTheme === 'dark'
                    ? 'linear-gradient(125deg, #102033 0%, #172b3a 52%, #1f1b2e 100%)'
                    : 'linear-gradient(125deg, #eef6fc 0%, #f2faf7 52%, #fdf4f6 100%)'
                  : zehraTheme === 'dark'
                  ? 'linear-gradient(125deg, #1a162b 0%, #221d36 52%, #162229 100%)'
                  : 'linear-gradient(125deg, #f5f1fa 0%, #eef6f8 52%, #f4f9f5 100%)',
            }}
            className="mb-5 rounded-3xl p-5 border border-pink-200/70 shadow-sm flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4"
          >
            <div className="space-y-1.5 min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full zs-pastel-btn text-white text-[11px] font-bold shadow-xs">
                  ✨ Zehra&apos;s Biometrics &amp; Clinical SAS Studio
                </span>
                <button
                  type="button"
                  onClick={() => setZehraTipIndex((prev) => (prev + 1) % ZEHRA_CAREER_SPARKLES.length)}
                  title="Click for next Clinical SAS career tip"
                  className="text-left text-xs font-medium px-3 py-1 rounded-full bg-white/80 border border-pink-200/80 text-purple-900 hover:bg-white transition-colors truncate max-w-full"
                >
                  💡 {ZEHRA_CAREER_SPARKLES[zehraTipIndex]}
                </button>
              </div>

              <div className="flex items-center gap-3.5 pt-1"><ZehraCrestLogo size={54} /><div><h1 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight">
                {`${zehraGreeting}, Zehra ✨`}
              </h1>
              <p className="text-xs md:text-sm opacity-80">
                Tracking <strong>{(targetCompaniesInput || '').split(',').map((s) => s.trim()).filter(Boolean).length}</strong> target CROs across India hubs, global remote &amp; international relocation.
              </p></div></div>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-2xl bg-white/80 border border-slate-200/80">
                {resolvedStudioTheme === 'spiderman' && (
                  <>
                    <img
                      src="/images/theme-spiderman.svg"
                      alt="Spider-Man"
                      width={34}
                      height={40}
                      style={{ width: 34, height: 40 }}
                      className="zs-spider-swing object-contain"
                    />
                    <span className="text-xs font-extrabold text-rose-600">
                      Spider-Verse Edition
                    </span>
                  </>
                )}
                {resolvedStudioTheme === 'christmas_classic' && (
                  <>
                    <img
                      src="/images/realistic-christmas-tree.svg"
                      alt="Classic Christmas"
                      width={32}
                      height={38}
                      style={{ width: 32, height: 38 }}
                      className="object-contain"
                    />
                    <span className="text-xs font-extrabold">
                      Classic Pine &amp; Gold
                    </span>
                  </>
                )}
                {false && resolvedStudioTheme === 'winter' && (
                  <>
                    <img
                      src="/images/theme-christmas-tree.svg"
                      alt="Christmas Tree"
                      width={32}
                      height={38}
                      style={{ width: 32, height: 38 }}
                      className="object-contain"
                    />
                    <span className="text-xs font-extrabold text-sky-700">
                      December Snow &amp; Santa
                    </span>
                  </>
                )}
                {resolvedStudioTheme !== 'spiderman' && resolvedStudioTheme !== 'winter' && (
                  <>
                    <span className="w-2.5 h-2.5 rounded-full zs-pastel-btn" />
                    <span className="text-xs font-bold capitalize text-slate-700">
                      {resolvedStudioTheme} Edition
                    </span>
                  </>
                )}
              </div>

              <button
                type="button"
                onClick={() => setThemeStoreOpen(true)}
                className="px-3.5 py-2.5 rounded-2xl bg-white/85 border border-slate-200 text-xs font-bold hover:scale-[1.02] transition-all shadow-2xs"
              >
                🎨 Theme Store
              </button>

              <button
                type="button"
                onClick={toggleZehraTheme}
                className="px-3.5 py-2.5 rounded-2xl bg-white/85 border border-pink-200 text-xs font-bold hover:scale-[1.02] transition-all shadow-2xs"
              >
                {zehraTheme === 'light' ? '🌙 Dark Theme' : '☀️ Light Theme'}
              </button>

              <button
                type="button"
                onClick={() => setActiveTab('cro_directory' as any)}
                className="px-3.5 py-2.5 rounded-2xl bg-white/85 border border-purple-200 text-xs font-bold hover:scale-[1.02] transition-all shadow-2xs"
              >
                🌍 60 Global CROs
              </button>

              <button
                type="button"
                disabled={quickScanning}
                onClick={async () => {
                  if (quickScanning) return;
                  setQuickScanning(true);
                  showPopup('info', 'Scanning global & Indian CRO boards for Zehra...', 'Scan Started ✨');
                  try {
                    const res = await fetch(`${API_URL}/api/jobs/discover`, {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({ user_id: user?.id }),
                    });
                    if (!res.ok) throw new Error('Scan error');
                    const data = await res.json();
                    const added = data?.new_alerts ?? data?.inserted ?? 0;
                    showPopup(
                      'success',
                      added > 0 ? `Found ${added} new Clinical SAS match(es) for Zehra!` : 'Feed is completely up to date ✨',
                      'Scan Complete'
                    );
                    if (typeof loadAllData === 'function' && user?.id) {
                      await loadAllData(user.id);
                    }
                  } catch {
                    showPopup('error', 'Backend scanner offline — start port 8000 to scan.');
                  } finally {
                    setQuickScanning(false);
                  }
                }}
                className="px-4 py-2.5 rounded-2xl zs-pastel-btn text-white text-xs font-bold shadow-md shadow-pink-500/25 hover:opacity-95 hover:scale-[1.02] disabled:opacity-60 transition-all"
              >
                {quickScanning ? 'Scanning...' : '✨ Scan SAS Roles'}
              </button>
            </div>
          </div>

{activeTab === 'notifications' && (() => {
            const seenAlertKeys = new Set<string>();
            const filteredNotifications = notifications.filter((n) => {
              if (n.decision === 'dismissed' || n.decision === 'skipped') return false;
              const dedupKey = `${(n.company_name || '').trim().toLowerCase()}::${(n.job_title || '').trim().toLowerCase()}`;
              if (seenAlertKeys.has(dedupKey)) return false;
              seenAlertKeys.add(dedupKey);
              if (alertCompanyFilter !== 'ALL') {
                const nc = (n.company_name || '').trim().toLowerCase();
                const fc = alertCompanyFilter.trim().toLowerCase();
                const fcBase = fc.split('(')[0].replace(/\bplc\b|\bdrug development\b|\blife sciences\b/g, '').trim();
                const matchesComp = nc === fc || (fcBase.length >= 3 && (nc.includes(fcBase) || fc.includes(nc)));
                if (!matchesComp) return false;
              }
              const locBlob = `${(n as any).location || ''} ${n.overall_summary || ''}`.toLowerCase();
              if (alertLocationFilter !== 'ALL' && !locBlob.includes(alertLocationFilter.toLowerCase())) return false;
              if (alertSearchFilter.trim()) {
                const q = alertSearchFilter.trim().toLowerCase();
                const hay = `${n.job_title || ''} ${n.company_name || ''} ${n.overall_summary || ''}`.toLowerCase();
                if (!hay.includes(q)) return false;
              }
              if (n.decision === 'dismissed' || n.decision === 'skipped') return false;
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
                    <button type="button"
                      onClick={handleRunJobDiscovery}
                      disabled={discoveringJobs}
                      className="px-4 py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm text-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 min-h-[44px]"
                    >
                      {discoveringJobs ? 'Scanning SAS & CRO Roles...' : 'Scan All SAS Keywords Now'}
                    </button>
                    <button type="button"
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
                              ? 'zs-pastel-btn text-white shadow-sm'
                              : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                          }`}
                        >
                          {pill.label}
                        </button>
                      ))}
                    </div>

                    {/* COMPANY & WORK-MODE DROPDOWN FILTER BAR */}
            <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm mb-3">
              <div className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end">
                <div className="md:col-span-5">
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                    Filter by Company (Dropdown)
                  </label>
                  <CompanySearchDropdown
                    value={alertCompanyFilter}
                    onChange={(val) => {
                      const nextVal = val || 'ALL';
                      setAlertCompanyFilter(nextVal);
                      if (nextVal !== 'ALL') {
                        const base = nextVal.toLowerCase().split('(')[0].replace(/plc|drug development|life sciences/g, '').trim();
                        const matchCnt = notifications.filter((n) => {
                          if (n.decision === 'dismissed' || n.decision === 'skipped') return false;
                          const nc = (n.company_name || '').toLowerCase();
                          return nc === nextVal.toLowerCase() || (base.length >= 3 && (nc.includes(base) || nextVal.toLowerCase().includes(nc)));
                        }).length;
                        showPopup('info', `Showing ${matchCnt} alert${matchCnt === 1 ? '' : 's'} for ${nextVal}.`, 'Company Filter Applied');
                      }
                    }}
                    allowAllOption={true}
                    allLabel={`All Companies (${notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length})`}
                    placeholder="Type or pick any worldwide CRO..."
                    extraOptions={notifications.map((n) => n.company_name).filter(Boolean)}
                    alertCountsByCompany={notifications
                      .filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped')
                      .reduce((acc: Record<string, number>, n) => {
                        const key = (n.company_name || '').trim();
                        if (key) acc[key] = (acc[key] || 0) + 1;
                        return acc;
                      }, {})}
                  />
                </div>

                <div className="md:col-span-5">
                  <label htmlFor="zs-field-1" className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                    Work Mode / Location Hub
                  </label>
                  <select id="zs-field-1"
                    value={alertLocationFilter}
                    onChange={(e) => setAlertLocationFilter(e.target.value)}
                    className="w-full h-11 px-3.5 rounded-xl border border-slate-200 bg-white text-sm font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
                  >
                    <option value="ALL">All Locations &amp; Remote</option>
                    <option value="India Hub">India Hubs</option>
                    <option value="Overseas Remote">Global / Overseas Remote</option>
                    <option value="Relocation">Overseas / Relocation</option>
                    <option value="Chennai">Chennai</option>
                    <option value="Bengaluru">Bengaluru</option>
                    <option value="Hyderabad">Hyderabad</option>
                    <option value="Thiruvananthapuram">Thiruvananthapuram</option>
                  </select>
                </div>

                <div className="md:col-span-2">
                  <button
                    type="button"
                    onClick={() => {
                      setAlertCompanyFilter('ALL');
                      setAlertLocationFilter('ALL');
                      setAlertSearchFilter('');
                    }}
                    className="w-full h-11 px-3.5 rounded-xl border border-slate-200 bg-white text-xs font-bold text-slate-700 hover:bg-slate-100 transition-colors"
                  >
                    Reset Filters
                  </button>
                </div>
              </div>

              {/* LIVE FILTER STATUS BAR — CLEARLY SHOWS APPLIED FILTERS & MATCH COUNT */}
              {(() => {
                const totalNonDismissed = notifications.filter((n) => n.decision !== 'dismissed' && n.decision !== 'skipped').length;
                const skillVal = typeof alertSearchQuery === 'string' ? alertSearchQuery.trim() : '';
                const hasAnyFilter = alertCompanyFilter !== 'ALL' || alertLocationFilter !== 'ALL' || skillVal.length > 0;
                return (
                  <div className={`mt-3 pt-2.5 border-t flex flex-wrap items-center justify-between gap-2 text-xs ${hasAnyFilter ? 'border-indigo-200 bg-indigo-50/70 -mx-4 -mb-4 px-4 py-2.5 rounded-b-2xl' : 'border-slate-100'}`}>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className={`font-bold px-2.5 py-0.5 rounded-full ${hasAnyFilter ? 'zs-pastel-btn text-white shadow-sm' : 'bg-slate-100 text-slate-700'}`}>
                        Showing {filteredNotifications.length} of {totalNonDismissed} alerts
                      </span>

                      {alertCompanyFilter !== 'ALL' && (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white border border-indigo-300 text-indigo-800 font-semibold">
                          Company: <strong>{alertCompanyFilter}</strong>
                          <button type="button" onClick={() => setAlertCompanyFilter('ALL')} className="text-indigo-500 hover:text-rose-600 font-bold">×</button>
                        </span>
                      )}

                      {alertLocationFilter !== 'ALL' && (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white border border-emerald-300 text-emerald-800 font-semibold">
                          Location: <strong>{alertLocationFilter}</strong>
                          <button type="button" onClick={() => setAlertLocationFilter('ALL')} className="text-emerald-600 hover:text-rose-600 font-bold">×</button>
                        </span>
                      )}

                      {skillVal && (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white border border-amber-300 text-amber-900 font-semibold">
                          Skill: <strong>{skillVal}</strong>
                          <button type="button" onClick={() => setAlertSearchQuery('')} className="text-amber-600 hover:text-rose-600 font-bold">×</button>
                        </span>
                      )}

                      {!hasAnyFilter && (
                        <span className="text-slate-500">No active filter — showing all alerts</span>
                      )}
                    </div>

                    {hasAnyFilter && filteredNotifications.length === 0 && (
                      <span className="text-rose-700 font-bold">
                        0 matching alerts for this filter — click Reset Filters to view all {totalNonDismissed}
                      </span>
                    )}
                  </div>
                );
              })()}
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
                    <div className="grid grid-cols-1 md:grid-cols-12 gap-3 w-full items-center">
                <div className="md:col-span-7 zs-dropdown-shell h-11 flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
                  <span className="pl-3.5 pr-2 text-slate-500 text-sm select-none shrink-0">🔍</span>
                  <input
                    type="text"
                    value={alertSearchQuery}
                    onChange={(e) => setAlertSearchQuery(e.target.value)}
                    placeholder="Filter alerts by SAS skill (SDTM, ADaM, Macros, EG)..."
                    className="w-full min-w-0 flex-1 h-full pr-2 text-sm text-slate-800 bg-transparent focus:outline-none"
                  />
                  {alertSearchQuery && (
                    <button
                      type="button"
                      onClick={() => setAlertSearchQuery('')}
                      title="Clear skill search"
                      className="px-3 h-full flex items-center text-slate-400 hover:text-rose-600 font-bold text-sm shrink-0"
                    >
                      ×
                    </button>
                  )}
                </div>
                <div className="md:col-span-5 w-full">
                  <select
                      value={alertSourceFilter}
                      onChange={(e) => setAlertSourceFilter(e.target.value)}
                      aria-label="Filter by job source portal"
                      className="w-full h-11 px-3.5 rounded-xl border border-slate-200 bg-white text-sm font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500"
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
                          <button type="button"
                            onClick={() => handleNotificationDecision(notif, 'auto')}
                            className="px-3 py-2 rounded-xl zs-pastel-btn text-white shadow-sm text-xs font-bold hover:bg-indigo-700"
                          >
                            Auto Apply
                          </button>
                          <button type="button"
                            onClick={() => handleNotificationDecision(notif, 'manual')}
                            className="px-3 py-2 rounded-xl bg-slate-900 text-white text-xs font-bold hover:bg-slate-800"
                          >
                            Manual Apply
                          </button>
                          <button
                            type="button"
                            onClick={() => handleDismissNotification(notif)}
                            className="px-2.5 py-2 rounded-xl border border-slate-300 text-slate-600 text-xs font-bold hover:bg-slate-100"
                          >
                            Dismiss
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
                                  <div key={idx} className="w-full rounded-xl border border-indigo-100 bg-indigo-50/50 p-3.5 space-y-3">
                                  <div className="flex flex-wrap items-center justify-between gap-2">
                                    <span className="text-xs font-extrabold text-indigo-900">
                                      Referral Contact #{idx + 1}: {lead.role || 'Biometrics / SAS Team'}
                                    </span>
                                    <a
                                      href={(lead as { url?: string }).url || `https://www.linkedin.com/search/results/people/?keywords=${encodeURIComponent(notif.company_name + ' Clinical SAS')}`}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      className="inline-flex items-center px-3 py-1.5 rounded-lg zs-pastel-btn text-white shadow-sm text-xs font-semibold hover:bg-indigo-700"
                                    >
                                      Find {(lead as { persona?: string }).persona || lead.role || 'People'} on LinkedIn ↗
                                    </a>
                                  </div>

                                  {idx === 0 && (() => {
                                    const draftState = customReferralDrafts[notif.id] || {
                                      full:
                                        (notif as any).raw_payload?.custom_referral_message ||
                                        `Hi, I came across the ${notif.job_title} role at ${notif.company_name} and would love to be considered. I have hands-on Clinical SAS Programming experience (Base SAS, SAS Enterprise Guide, PROC SQL, Macros, CDISC SDTM/ADaM) and am open to remote work and relocation. Would you be open to referring me? Thank you! — ${fullName || 'A Clinical SAS Programmer'}`,
                                      connect:
                                        (notif as any).raw_payload?.linkedin_connect_note ||
                                        `Hi! Clinical SAS Programmer (Base SAS, SAS EG, PROC SQL/Macros, CDISC SDTM/ADaM) interested in ${notif.job_title} at ${notif.company_name}. Open to remote/relocation—would love to connect! — ${(fullName || '').split(' ')[0]}`,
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
                                                  ? 'zs-pastel-btn text-white shadow-sm'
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
                                                  ? 'zs-pastel-btn text-white shadow-sm'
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
                                </div>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>

                        <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center gap-2">
                          <button type="button"
                            onClick={() => handleNotificationDecision(notif, 'auto')}
                            className="flex-1 min-w-[140px] px-4 py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm text-sm font-semibold hover:bg-indigo-700 min-h-[44px]"
                          >
                            Apply Automatically
                          </button>
                          <button type="button"
                            onClick={() => handleNotificationDecision(notif, 'manual')}
                            className="flex-1 min-w-[140px] px-4 py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold hover:bg-slate-800 min-h-[44px]"
                          >
                            Apply Manually
                          </button>
                          <button
                            type="button"
                            onClick={() => handleDismissNotification(notif)}
                            className="px-3.5 py-2.5 rounded-xl border border-slate-300 text-slate-600 text-sm font-semibold hover:bg-slate-100 min-h-[44px]"
                          >
                            Dismiss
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

          {/* TAB 2: KANBAN APPLICATION BOARD */}
          {activeTab === 'kanban' && (() => {
            const staleApplied = applications.filter((app) => {
              if (app.status !== 'applied') return false;
              const refDate = app.applied_at || app.updated_at || app.created_at;
              if (!refDate) return false;
              const ageDays = (Date.now() - new Date(refDate).getTime()) / (1000 * 60 * 60 * 24);
              return ageDays >= 7;
            });
            if (staleApplied.length === 0) return null;
            return (
              <div className="mb-4 rounded-2xl border border-amber-300 bg-amber-50 p-4 flex flex-col md:flex-row md:items-center md:justify-between gap-3">
                <div>
                  <p className="text-xs font-extrabold uppercase tracking-wide text-amber-800">
                    7-Day Recruiter Follow-Up Nudge ({staleApplied.length})
                  </p>
                  <p className="text-sm text-amber-950">
                    {staleApplied.map((a) => `${a.jobs?.title || 'Role'} (${a.jobs?.company || 'Company'})`).join(', ')} — applied 7+ days ago with no status update.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const first = staleApplied[0];
                    const msg = `Hi, I recently applied for the ${first.jobs?.title || 'Clinical SAS Programmer'} role at ${first.jobs?.company || 'your organization'} and wanted to reiterate my strong interest. With hands-on experience in Base SAS, SAS Enterprise Guide, PROC SQL/Macros, and CDISC SDTM/ADaM standards, I would welcome the opportunity to connect. Thank you!`;
                    navigator.clipboard.writeText(msg);
                    showPopup('success', '7-day follow-up message copied to clipboard!', 'Follow-Up Copied');
                  }}
                  className="px-4 py-2 rounded-xl bg-amber-700 text-white text-xs font-bold hover:bg-amber-800 shrink-0"
                >
                  Copy Follow-Up Note
                </button>
              </div>
            );
          })()}
          {activeTab === 'kanban' && (
            <section aria-labelledby="kanban-heading" className="space-y-4">
              <div>
                <h2 id="kanban-heading" className="text-xl font-bold text-slate-900">
                  End-to-End Application Board
                </h2>
                <p className="text-sm text-slate-600">
                  Track both Auto-Applied and Manual applications, export to Canva (.DOCX), upload custom PDFs, or launch Quick-Apply.
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
                {KANBAN_STAGES.map((stage) => {
                  const cards = applications.filter((a) => a.status === stage.key);
                  return (
                    <div
                      key={stage.key}
                      className="bg-slate-100/80 rounded-2xl border border-slate-200 p-3.5 flex flex-col gap-3 min-h-[260px]"
                    >
                      <div className="flex items-center justify-between">
                        <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${stage.badge}`}>
                          {stage.label}
                        </span>
                        <span className="text-xs font-bold text-slate-600">{cards.length}</span>
                      </div>

                      {cards.length === 0 ? (
                        <p className="text-xs text-slate-400 text-center my-auto py-8">
                          No jobs in this stage
                        </p>
                      ) : (
                        cards.map((app) => (
                          <div
                            key={app.id}
                            className="bg-white rounded-xl border border-slate-200 p-3.5 shadow-sm space-y-2.5"
                          >
                            <div className="flex items-start justify-between gap-2">
                              <div>
                                <h3 className="text-sm font-bold text-slate-900 leading-snug">
                                  {app.jobs?.title || 'Role'}
                                </h3>
                                <p className="text-xs font-medium text-slate-600">
                                  {app.jobs?.company || 'Company'}
                                </p>
                              </div>
                              {typeof app.match_score === 'number' && (
                                <span className="px-2 py-0.5 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 shrink-0">
                                  {app.match_score}%
                                </span>
                              )}
                            </div>

                            {app.apply_mode && (
                              <span className="inline-block px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-100 text-slate-700 uppercase">
                                Mode: {app.apply_mode}
                              </span>
                            )}

                            {/* Resume & Canva Tools */}
                            <div className="flex flex-wrap gap-2 text-xs font-semibold">
                              <button type="button"
                                onClick={() => handleOpenTailoredPdf(app)}
                                className="text-indigo-600 hover:underline"
                              >
                                Tailored PDF
                              </button>
                              <button type="button"
                                onClick={() => handleDownloadCanvaDocx(app.id)}
                                className="text-emerald-700 hover:underline"
                              >
                                Canva DOCX
                              </button>
                              <button type="button"
                                onClick={() => {
                                  setUploadingCustomForAppId(app.id);
                                  customPdfInputRef.current?.click();
                                }}
                                className="text-slate-700 hover:underline"
                              >
                                Replace PDF
                              </button>
                              {app.jobs?.job_url && (
                                <a
                                  href={app.jobs.job_url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  className="text-sky-700 hover:underline"
                                >
                                  Job Link ↗
                                </a>
                              )}
                            </div>

                            <div className="flex gap-2">
                              <button type="button"
                                onClick={() => setQuickApplyApp(app)}
                                className="flex-1 px-2.5 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-xs font-semibold text-slate-800"
                              >
                                Quick-Apply Helper
                              </button>
                              <button type="button"
                                onClick={() => {
                                  setIntCompany(app.jobs?.company || '');
                                  setIntRole(app.jobs?.title || '');
                                  setActiveTab('calendar');
                                }}
                                className="px-2.5 py-1.5 rounded-lg bg-blue-50 hover:bg-blue-100 text-xs font-semibold text-blue-700"
                              >
                                + Interview
                              </button>
                            </div>

                            <label className="block">
                              <span className="sr-only">Move application status</span>
                              <select
                                value={app.status}
                                onChange={(e) => handleStatusChange(app.id, e.target.value)}
                                className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-sm text-slate-800"
                              >
                                {KANBAN_STAGES.map((s) => (
                                  <option key={s.key} value={s.key}>
                                    Move to: {s.label}
                                  </option>
                                ))}
                              </select>
                            </label>
                          </div>
                        ))
                      )}
                    </div>
                  );
                })}
              </div>
            </section>
          )}

          {/* TAB 3: ANALYZE & TAILOR */}
          {activeTab === 'analyze' && (
            <section className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-w-0">
              <form
                onSubmit={handleAnalyzeJob}
                className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm"
              >
                <h2 className="text-lg font-bold text-slate-900">Analyze &amp; Tailor Resume</h2>
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">Job Title *</label>
                  <RoleSearchDropdown value={jobTitle} onChange={(val) => setJobTitle(val)} placeholder="e.g. Statistical Programmer I" />
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-semibold text-slate-700 mb-1">Company *</label>
                    <CompanySearchDropdown value={jobCompany} onChange={(val) => setJobCompany(val)} placeholder="e.g. IQVIA" />
                  </div>
                  <div>
                    <label className="block text-sm font-semibold text-slate-700 mb-1">Location</label>
                    <LocationSearchDropdown value={jobLocation} onChange={(val) => setJobLocation(val)} placeholder="e.g. Chennai / Bengaluru / Remote" />
                  </div>
                </div>
                <div>
                  <label htmlFor="zs-field-2" className="block text-sm font-semibold text-slate-700 mb-1">Job Posting URL</label>
                  <input id="zs-field-2"
                    value={jobUrl}
                    onChange={(e) => setJobUrl(e.target.value)}
                    placeholder="https://..."
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                  />
                </div>
                <div>
                  <label htmlFor="zs-field-3" className="block text-sm font-semibold text-slate-700 mb-1">
                    Job Description *
                  </label>
                  <textarea id="zs-field-3"
                    required
                    rows={6}
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Paste the full job description here..."
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                  />
                </div>
                <button
                  type="submit"
                  disabled={analyzing}
                  className="w-full min-h-[44px] py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 min-h-[48px]"
                >
                  {analyzing ? 'Scoring & Generating Tailored PDF...' : 'Run AI Match & Trigger Alert'}
                </button>
              </form>

              <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
                <h2 className="text-lg font-bold text-slate-900">AI Match &amp; Gap Report</h2>
                {!latestAnalysis ? (
                  <p className="text-sm text-slate-500">
                    Submit a job description on the left to generate a match score, skill gap breakdown, tailored summary, and instant notification card.
                  </p>
                ) : (
                  <div className="space-y-4">
                    <div className="flex items-center justify-between bg-indigo-50 p-4 rounded-xl">
                      <span className="font-semibold text-indigo-950">Profile Match Score</span>
                      <span className="text-2xl font-extrabold text-indigo-700">
                        {latestAnalysis.match_score ?? latestAnalysis.analysis?.match_score}%
                      </span>
                    </div>
                    <div>
                      <p className="text-xs font-bold uppercase text-slate-500 mb-1">Tailored Summary</p>
                      <p className="text-sm text-slate-800 bg-slate-50 p-3 rounded-xl">
                        {latestAnalysis.tailored_summary || latestAnalysis.analysis?.tailored_summary}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs font-bold uppercase text-slate-500 mb-1">Missing Keywords</p>
                      <div className="flex flex-wrap gap-1.5">
                        {(latestAnalysis.missing_skills || latestAnalysis.analysis?.missing_skills || []).map(
                          (skill: string, i: number) => (
                            <span
                              key={i}
                              className="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-900"
                            >
                              {skill}
                            </span>
                          )
                        )}
                      </div>
                    </div>
                    <button type="button"
                      onClick={() => setActiveTab('notifications')}
                      className="w-full py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold"
                    >
                      Open in Job Alerts to Choose Auto or Manual Apply →
                    </button>
                  </div>
                )}
              </div>
            </section>
          )}

          {/* TAB 4: COMPANY INTELLIGENCE BOARD & REFERRALS */}
          {activeTab === 'companies' && (
            <section className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-w-0">
                {/* Add Company to Board */}
                <form
                  onSubmit={handleAddCompany}
                  className="bg-white rounded-2xl border border-slate-200 p-6 space-y-3 shadow-sm"
                >
                  <h2 className="text-lg font-bold text-slate-900">Add Company to Intelligence Board</h2>
                  <CompanySearchDropdown
                    value={newCompanyName}
                    onChange={(val) => {
                      setNewCompanyName(val);
                      const matched = findMatchingWorldwideCro(val);
                      if (matched) {
                        setNewCompanyCareers(matched.careersUrl);
                        if (!newCompanyIndustry || CLINICAL_DOMAIN_OPTIONS.some((d) => d.name === newCompanyIndustry)) {
                          setNewCompanyIndustry(matched.category);
                        }
                      }
                    }}
                    onSelectCompany={(selectedName) => {
                      setNewCompanyName(selectedName);
                      const matched = findMatchingWorldwideCro(selectedName);
                      if (matched) {
                        setNewCompanyCareers(matched.careersUrl);
                        setNewCompanyIndustry(matched.category);
                        showPopup('info', `Auto-filled Careers URL & Domain for ${matched.name}.`, 'Company Matched');
                      }
                    }}
                    placeholder="Company Name (e.g. IQVIA, ICON plc, Parexel)"
                  />
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <DomainSearchDropdown
                    value={newCompanyIndustry}
                    onChange={(val) => setNewCompanyIndustry(val)}
                    placeholder="Domain (e.g. Tier-1 Global CRO)"
                  />
                    <div className="relative flex items-center w-full rounded-xl border border-slate-200 bg-white focus-within:ring-2 focus-within:ring-indigo-500/30 focus-within:border-indigo-500">
                    <span className="pl-3 pr-1.5 text-slate-400 text-xs select-none">🔗</span>
                    <input
                      type="url"
                      value={newCompanyCareers}
                      onChange={(e) => setNewCompanyCareers(e.target.value)}
                      placeholder="Careers Page URL (auto-filled from company)"
                      className="w-full min-w-0 flex-1 py-2.5 px-1 text-sm text-slate-800 bg-transparent focus:outline-none truncate"
                    />
                    {newCompanyCareers && (
                      <a
                        href={newCompanyCareers.startsWith('http') ? newCompanyCareers : `https://${newCompanyCareers}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        title="Open Careers Portal"
                        className="px-2.5 py-2 text-[11px] font-bold text-indigo-600 hover:text-indigo-800 shrink-0"
                      >
                        Open ↗
                      </a>
                    )}
                  </div>
                  </div>
                  <textarea
                    rows={2}
                    value={newCompanyNotes}
                    onChange={(e) => setNewCompanyNotes(e.target.value)}
                    placeholder="Notes, tech stack, recruiter names..."
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                  />
                  <button
                    type="submit"
                    className="w-full py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm font-semibold hover:bg-indigo-700 min-h-[44px]"
                  >
                    Save Company
                  </button>
                </form>

                {/* Find Referral Profiles & Draft Outreach */}
                <form
                  onSubmit={handleGenerateReferral}
                  className="bg-white rounded-2xl border border-slate-200 p-6 space-y-3 shadow-sm"
                >
                  <h2 className="text-lg font-bold text-slate-900">Find Referrals &amp; Draft Outreach</h2>
                  <CompanySearchDropdown value={refCompany} onChange={(val) => setRefCompany(val)} placeholder="Single Company Name (e.g. IQVIA)" />
                  <RoleSearchDropdown value={refRole} onChange={(val) => setRefRole(val)} placeholder="Target Role (e.g. Clinical SAS Programmer)" />
                  <button
                    type="submit"
                    disabled={generatingRef}
                    className="w-full py-2.5 rounded-xl bg-slate-900 text-white font-semibold hover:bg-slate-800 min-h-[44px]"
                  >
                    {generatingRef ? 'Generating Outreach...' : 'Generate Referral Note & LinkedIn Search'}
                  </button>
                  {refResult && (
                    <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 space-y-2 text-sm">
                      <p className="font-semibold text-slate-800">Connection Note:</p>
                      <p className="text-slate-700">{refResult.connection_note}</p>
                      <div className="flex flex-wrap gap-2 pt-1">
                        <button
                          type="button"
                          onClick={() => copyText(refResult.connection_note || '')}
                          className="px-3 py-1.5 rounded-lg bg-indigo-100 text-indigo-800 text-xs font-semibold"
                        >
                          Copy Note
                        </button>
                        {refResult.recruiter_search_url && (
                          <a
                            href={refResult.recruiter_search_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="px-3 py-1.5 rounded-lg bg-sky-100 text-sky-800 text-xs font-semibold"
                          >
                            Open Recruiter Profiles ↗
                          </a>
                        )}
                      </div>
                    </div>
                  )}
                </form>
              </div>

              {/* Tracked Companies Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {companies.map((comp) => {
                  const compContacts = contacts.filter(
                    (c) => c.company_name.toLowerCase() === comp.name.toLowerCase()
                  );
                  return (
                    <div
                      key={comp.id}
                      className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3"
                    >
                      <div className="flex items-start justify-between">
                        <div>
                          <h3 className="text-base font-bold text-slate-900">{comp.name}</h3>
                          <p className="text-xs text-slate-500">{comp.industry || 'Target Organization'}</p>
                        </div>
                        <button type="button"
                          onClick={() => {
                            setInsightCompany(comp.name);
                            setActiveTab('insights');
                          }}
                          className="px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 text-xs font-semibold"
                        >
                          Reviews &amp; Salary
                        </button>
                      </div>
                      {comp.rating_summary && (
                        <p className="text-xs text-slate-600 line-clamp-3">{comp.rating_summary}</p>
                      )}
                      {comp.notes && (
                        <p className="text-xs bg-slate-50 p-2.5 rounded-lg text-slate-700">{comp.notes}</p>
                      )}
                      <div className="pt-2 border-t border-slate-100 flex flex-wrap gap-2 text-xs font-semibold">
                        <a
                          href={`https://www.linkedin.com/search/results/people/?keywords=${encodeURIComponent(
                            `${comp.name} recruiter`
                          )}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-sky-700 hover:underline"
                        >
                          LinkedIn People ({compContacts.length} saved) ↗
                        </a>
                        {comp.careers_url && (
                          <a
                            href={comp.careers_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-indigo-600 hover:underline"
                          >
                            Careers Portal ↗
                          </a>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          )}

          {/* TAB 5: COMPANY REVIEWS & MARKET SALARY */}
          {activeTab === 'insights' && (
            <section className="space-y-6">
              <form
                onSubmit={handleFetchCompanyInsights}
                className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm grid grid-cols-1 md:grid-cols-4 gap-3 items-end"
              >
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">Company *</label>
                  <CompanySearchDropdown value={insightCompany} onChange={(val) => setInsightCompany(val)} placeholder="e.g. IQVIA" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">Target Role</label>
                  <RoleSearchDropdown value={insightRole} onChange={(val) => setInsightRole(val)} placeholder="e.g. Statistical Programmer" />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-slate-700 mb-1">Market / City</label>
                  <LocationSearchDropdown value={insightLocation} onChange={(val) => setInsightLocation(val)} placeholder="e.g. Chennai / Bengaluru" />
                </div>
                <button
                  type="submit"
                  disabled={loadingInsights}
                  className="py-2.5 px-4 rounded-xl zs-pastel-btn text-white shadow-sm font-semibold hover:bg-indigo-700 min-h-[46px]"
                >
                  {loadingInsights ? 'Analyzing Market...' : 'Check Reviews & Salary'}
                </button>
              </form>

              {insightData && (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="text-lg font-bold text-slate-900">
                        Culture &amp; Employee Review Summary
                      </h3>
                      <div className="flex gap-2">
                        <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                          Rating: {insightData.work_culture_rating}
                        </span>
                        <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800">
                          Difficulty: {insightData.interview_difficulty}
                        </span>
                      </div>
                    </div>
                    <p className="text-sm text-slate-700">{insightData.overview}</p>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div className="bg-emerald-50/70 p-4 rounded-xl">
                        <p className="text-xs font-bold uppercase text-emerald-800 mb-2">Common Pros</p>
                        <ul className="list-disc list-inside text-sm text-slate-800 space-y-1">
                          {(insightData.pros || []).map((p: string, i: number) => (
                            <li key={i}>{p}</li>
                          ))}
                        </ul>
                      </div>
                      <div className="bg-rose-50/70 p-4 rounded-xl">
                        <p className="text-xs font-bold uppercase text-rose-800 mb-2">Common Cons</p>
                        <ul className="list-disc list-inside text-sm text-slate-800 space-y-1">
                          {(insightData.cons || []).map((c: string, i: number) => (
                            <li key={i}>{c}</li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    {insightData.external_links && (
                      <div className="pt-3 border-t border-slate-100 flex flex-wrap gap-2">
                        <a
                          href={insightData.external_links.ambitionbox}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-xs font-bold text-slate-800"
                        >
                          Verify on AmbitionBox ↗
                        </a>
                        <a
                          href={insightData.external_links.glassdoor}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-xs font-bold text-slate-800"
                        >
                          Verify on Glassdoor ↗
                        </a>
                        <a
                          href={insightData.external_links.levels_fyi}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-xs font-bold text-slate-800"
                        >
                          Verify on Levels.fyi ↗
                        </a>
                      </div>
                    )}
                  </div>

                  <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
                    <h3 className="text-lg font-bold text-slate-900">Market Salary Benchmarks</h3>
                    <div className="space-y-3 text-sm">
                      <div className="p-3 rounded-xl bg-slate-50">
                        <p className="text-xs text-slate-500 font-semibold">Entry Level</p>
                        <p className="text-base font-bold text-slate-900">
                          {insightData.salary_estimate?.entry_level}
                        </p>
                      </div>
                      <div className="p-3 rounded-xl bg-indigo-50">
                        <p className="text-xs text-indigo-700 font-semibold">Mid Level</p>
                        <p className="text-base font-bold text-indigo-950">
                          {insightData.salary_estimate?.mid_level}
                        </p>
                      </div>
                      <div className="p-3 rounded-xl bg-slate-50">
                        <p className="text-xs text-slate-500 font-semibold">Senior Level</p>
                        <p className="text-base font-bold text-slate-900">
                          {insightData.salary_estimate?.senior_level}
                        </p>
                      </div>
                      <p className="text-xs text-slate-500">{insightData.salary_estimate?.notes}</p>
                    </div>
                  </div>
                </div>
              )}
            </section>
          )}

          {/* TAB 6: BUILT-IN INTERVIEW CALENDAR */}
          {activeTab === 'calendar' && (
            <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            

              {/* Schedule Form */}
              <form
                onSubmit={handleScheduleInterview}
                className="bg-white rounded-2xl border border-slate-200 p-6 space-y-3 shadow-sm"
              >
                <h2 className="text-lg font-bold text-slate-900">Schedule Interview Round</h2>
                <CompanySearchDropdown value={intCompany} onChange={(val) => setIntCompany(val)} placeholder="Company *" />
                <RoleSearchDropdown value={intRole} onChange={(val) => setIntRole(val)} placeholder="Job Title" />
                <RoleSearchDropdown value={intRound} onChange={(val) => setIntRound(val)} placeholder="Round (e.g. Technical SAS Round)" />
                <div className="grid grid-cols-2 gap-2">
                  <input
                    required
                    type="datetime-local"
                    value={intDateTime}
                    onChange={(e) => setIntDateTime(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm"
                  />
                  <input
                    type="number"
                    min={15}
                    max={240}
                    value={intDuration}
                    onChange={(e) => setIntDuration(Number(e.target.value))}
                    placeholder="Mins"
                    className="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-base"
                  />
                </div>
                <input
                  value={intLink}
                  onChange={(e) => setIntLink(e.target.value)}
                  placeholder="Meeting Link (Zoom / Teams / Meet)"
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                />
                <input
                  value={intInterviewers}
                  onChange={(e) => setIntInterviewers(e.target.value)}
                  placeholder="Interviewer Name(s)"
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                />
                <textarea
                  rows={2}
                  value={intNotes}
                  onChange={(e) => setIntNotes(e.target.value)}
                  placeholder="Topics to revise..."
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                />
                <button
                  type="submit"
                  disabled={savingInterview}
                  className="w-full py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm font-semibold hover:bg-indigo-700 min-h-[44px]"
                >
                  {savingInterview ? 'Saving...' : 'Add to Interview Calendar'}
                </button>
              </form>

              {/* Monthly Visual Grid + Upcoming Agenda */}
              <div className="lg:col-span-2 space-y-6">
                <div className="zs-cal-card rounded-3xl bg-white border border-pink-200/70 p-5 md:p-6 shadow-sm">
                {(() => {
                  const yearNum = calViewDate.getFullYear();
                  const monthNum = calViewDate.getMonth();
                  const monthHeading = calViewDate.toLocaleString('en-US', {
                    month: 'long',
                    year: 'numeric',
                  });
                  const firstWeekday = new Date(yearNum, monthNum, 1).getDay();
                  const daysInMonth = new Date(yearNum, monthNum + 1, 0).getDate();

                  // Using client-hydrated todayIso state

                  const safeInterviews: any[] = Array.isArray(interviews) ? interviews : [];
                  const interviewsByDate: Record<string, any[]> = {};
                  for (const iv of safeInterviews) {
                    const dKey = String(iv.interview_date || iv.date || '').slice(0, 10);
                    if (dKey) {
                      if (!interviewsByDate[dKey]) interviewsByDate[dKey] = [];
                      interviewsByDate[dKey].push(iv);
                    }
                  }

                  const selectedDayNum = Number(calSelectedIso.split('-')[2] || '1');
                  const dailyThought =
                    ZEHRA_DAILY_THOUGHTS[(Math.max(1, selectedDayNum) - 1) % ZEHRA_DAILY_THOUGHTS.length];
                  const selectedDateLabel = (() => {
                    try {
                      return new Date(`${calSelectedIso}T00:00:00`).toLocaleDateString('en-US', {
                        weekday: 'long',
                        month: 'long',
                        day: 'numeric',
                        year: 'numeric',
                      });
                    } catch {
                      return calSelectedIso;
                    }
                  })();
                  const selectedInterviews = interviewsByDate[calSelectedIso] || [];

                  const dayHeaderStyles = [
                    { label: 'Sun', cls: 'text-rose-500 bg-rose-500/10' },
                    { label: 'Mon', cls: 'text-purple-600 bg-purple-500/10' },
                    { label: 'Tue', cls: 'text-indigo-600 bg-indigo-500/10' },
                    { label: 'Wed', cls: 'text-pink-600 bg-pink-500/10' },
                    { label: 'Thu', cls: 'text-violet-600 bg-violet-500/10' },
                    { label: 'Fri', cls: 'text-fuchsia-600 bg-fuchsia-500/10' },
                    { label: 'Sat', cls: 'text-amber-600 bg-amber-500/10' },
                  ];

                  return (
                    <div className="space-y-4">
                      {/* Classy Editorial Header */}
                      <div className="flex flex-wrap items-center justify-between gap-3">
                        <div>
                          <span className="text-[10px] font-extrabold uppercase tracking-[0.2em] text-pink-500">
                            Zehra Studio • Monthly Journal
                          </span>
                          <h3 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight bg-gradient-to-r from-violet-600 via-sky-600 to-rose-500 bg-clip-text text-transparent">
                            {monthHeading}
                          </h3>
                        </div>

                        <div className="flex items-center gap-2">
                          <button
                            type="button"
                            onClick={() => {
                              const t = new Date();
                              setCalViewDate(new Date(t.getFullYear(), t.getMonth(), 1));
                              setCalSelectedIso(todayIso);
                              setCalNoteDraft(calNotesByDate[todayIso] || '');
                            }}
                            className="px-3.5 py-2 rounded-xl border border-pink-200 bg-pink-50/70 text-pink-700 text-xs font-bold hover:bg-pink-100 transition-colors"
                          >
                            Today ✨
                          </button>
                          <button
                            type="button"
                            onClick={() =>
                              setCalViewDate(new Date(yearNum, monthNum - 1, 1))
                            }
                            className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold hover:border-pink-300 transition-colors"
                          >
                            ‹ Prev
                          </button>
                          <button
                            type="button"
                            onClick={() =>
                              setCalViewDate(new Date(yearNum, monthNum + 1, 1))
                            }
                            className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold hover:border-pink-300 transition-colors"
                          >
                            Next ›
                          </button>
                        </div>
                      </div>

                      {/* Colorful Soft Pastel Weekday Pills */}
                      <div className="grid grid-cols-7 gap-2 text-center">
                        {dayHeaderStyles.map((d) => (
                          <div
                            key={d.label}
                            className={`py-1.5 rounded-xl text-[11px] font-extrabold uppercase tracking-wider ${d.cls}`}
                          >
                            {d.label}
                          </div>
                        ))}
                      </div>

                      {/* 7-Column Editorial Calendar Grid */}
                      <div className="grid grid-cols-7 gap-2">
                        {Array.from({ length: firstWeekday }).map((_, emptyIdx) => (
                          <div
                            key={`empty-${emptyIdx}`}
                            className="min-h-[82px] rounded-2xl border border-dashed border-pink-200/40 opacity-40"
                          />
                        ))}

                        {Array.from({ length: daysInMonth }).map((_, idx) => {
                          const dayNum = idx + 1;
                          const isoStr = `${yearNum}-${String(monthNum + 1).padStart(2, '0')}-${String(dayNum).padStart(2, '0')}`;
                          const isSelected = calSelectedIso === isoStr;
                          const isToday = todayIso === isoStr;
                          const dayInterviews = interviewsByDate[isoStr] || [];
                          const savedNote = (calNotesByDate[isoStr] || '').trim();

                          return (
                            <button
                              key={isoStr}
                              type="button"
                              onClick={() => {
                                setCalSelectedIso(isoStr);
                                setCalNoteDraft(calNotesByDate[isoStr] || '');
                              }}
                              className={`zs-cal-cell min-h-[82px] p-2.5 rounded-2xl border text-left flex flex-col justify-between transition-all ${
                                isSelected
                                  ? 'ring-2 ring-pink-500 border-pink-400 bg-gradient-to-br from-pink-500/12 via-purple-500/10 to-amber-500/10 shadow-sm'
                                  : isToday
                                  ? 'border-amber-400/80 ring-1 ring-amber-400/50'
                                  : ''
                              }`}
                            >
                              <div className="w-full flex items-center justify-between gap-1">
                                <span
                                  className={`font-zehra-mono text-xs font-extrabold px-2 py-0.5 rounded-full ${
                                    isSelected
                                      ? 'zs-pastel-btn text-white'
                                      : isToday
                                      ? 'bg-amber-400/25 text-amber-700'
                                      : 'text-slate-700'
                                  }`}
                                >
                                  {dayNum}
                                </span>

                                <div className="flex items-center gap-1">
                                  {savedNote && (
                                    <span
                                      title="Has personal note"
                                      className="text-[11px] text-amber-500 font-bold"
                                    >
                                      ✦
                                    </span>
                                  )}
                                  {isToday && (
                                    <span className="text-[9px] font-extrabold uppercase tracking-wider text-pink-600">
                                      Today
                                    </span>
                                  )}
                                </div>
                              </div>

                              <div className="w-full space-y-1 mt-1.5">
                                {dayInterviews.slice(0, 2).map((iv: any, ivIdx: number) => (
                                  <div
                                    key={ivIdx}
                                    className="px-1.5 py-0.5 rounded-md bg-gradient-to-r from-pink-500/15 to-purple-500/15 border border-pink-300/40 text-[10px] font-bold text-pink-800 truncate"
                                  >
                                    {iv.company_name || 'Interview'}
                                  </div>
                                ))}

                                {savedNote && dayInterviews.length === 0 && (
                                  <p className="text-[10px] text-slate-500 line-clamp-2 leading-tight">
                                    {savedNote}
                                  </p>
                                )}
                              </div>
                            </button>
                          );
                        })}
                      </div>

                      <div className="zs-editorial-divider my-2" />

                      {/* Classy Daily Positive Thought & Small Personal Note Bar */}
                      <div
                        style={{
                          background:
                            surfaceFinish === 'solid'
                              ? zehraTheme === 'dark'
                                ? '#201e1d'
                                : '#f9f6f0'
                              : zehraTheme === 'dark'
                              ? 'linear-gradient(120deg, rgba(236,72,153,0.12) 0%, rgba(139,92,246,0.14) 55%, rgba(245,158,11,0.10) 100%)'
                              : 'linear-gradient(120deg, #fff5fa 0%, #f8f3ff 55%, #fffbeb 100%)',
                        }}
                        className="rounded-2xl border border-pink-200/70 p-4 grid grid-cols-1 lg:grid-cols-12 gap-4 items-center"
                      >
                        <div className="lg:col-span-7 space-y-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="text-[10px] font-extrabold uppercase tracking-wider px-2.5 py-0.5 rounded-full zs-pastel-btn text-white">
                              ✨ Positive Thought • Day {selectedDayNum}
                            </span>
                            <span className="text-xs font-semibold text-slate-500">
                              {selectedDateLabel}
                            </span>
                          </div>
                          <p className="font-zehra-display text-base md:text-lg font-semibold italic leading-snug pt-0.5">
                            &ldquo;{dailyThought}&rdquo;
                          </p>
                          {selectedInterviews.length > 0 && (
                            <p className="text-xs font-bold text-pink-600 pt-0.5">
                              Scheduled: {selectedInterviews.map((s: any) => `${s.company_name} (${s.interview_time || s.time || 'TBD'})`).join(' • ')}
                            </p>
                          )}
                        </div>

                        <div className="lg:col-span-5 space-y-1.5">
                          <div className="flex items-center justify-between">
                            <label className="text-[11px] font-extrabold uppercase tracking-wider text-purple-600">
                              📝 Small Note for {selectedDateLabel.split(',')[0]}
                            </label>
                            {calNoteDraft.trim() && (
                              <span className="text-[10px] font-bold text-emerald-600">
                                Saved ✓
                              </span>
                            )}
                          </div>
                          <div className="flex items-center gap-2">
                            <input
                              type="text"
                              value={calNoteDraft}
                              onChange={(e) => handleSaveCalDayNote(calSelectedIso, e.target.value)}
                              placeholder="Add a small note, follow-up, or reminder..."
                              className="w-full px-3.5 rounded-xl border border-pink-200 bg-white text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-pink-500/30"
                            />
                            {calNoteDraft && (
                              <button
                                type="button"
                                onClick={() => handleSaveCalDayNote(calSelectedIso, '')}
                                title="Clear note"
                                className="h-11 px-3 rounded-xl border border-slate-200 bg-white text-xs font-bold text-slate-500 hover:text-rose-600 shrink-0"
                              >
                                ×
                              </button>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })()}
              </div>

                {/* Upcoming Agenda List */}
                <div className="space-y-3">
                  <h3 className="text-base font-bold text-slate-900">Upcoming Interviews</h3>
                  {interviews.length === 0 ? (
                    <p className="text-sm text-slate-500">No interviews scheduled yet.</p>
                  ) : (
                    interviews.filter((iv: any) => { const matchesDate = !atelierSelectedDate || String(iv.interview_date || iv.date || '').startsWith(atelierSelectedDate); const st = String(iv.status || 'scheduled').toLowerCase(); const matchesStatus = atelierStatusFilter === 'all' || (atelierStatusFilter === 'completed' ? st === 'completed' : st !== 'completed'); return matchesDate && matchesStatus;}).map((iv) => (
                      <div
                        key={iv.id}
                        className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3"
                      >
                        <div>
                          <p className="font-bold text-slate-900">
                            {iv.round_name} — {iv.company_name} ({iv.job_title})
                          </p>
                          <p className="text-xs text-slate-600">
                            {new Date(iv.scheduled_at).toLocaleString()} ({iv.duration_minutes} mins)
                          </p>
                          {iv.prep_notes && (
                            <p className="text-xs text-slate-500 mt-1">{iv.prep_notes}</p>
                          )}
                        </div>
                        <div className="flex flex-wrap gap-2">
                          {iv.meeting_link && (
                            <a
                              href={iv.meeting_link}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="px-3 py-2 rounded-xl bg-emerald-600 text-white text-xs font-semibold"
                            >
                              Join Meeting ↗
                            </a>
                          )}
                          <button type="button"
                            onClick={() => handleDownloadIcs(iv)}
                            className="px-3 py-2 rounded-xl bg-slate-100 text-slate-800 text-xs font-semibold"
                          >
                            Export .ICS
                          </button>
                          <button type="button"
                            onClick={() => {
                              setPrepCompany(iv.company_name);
                              setPrepRole(iv.job_title);
                              setActiveTab('prep');
                            }}
                            className="px-3 py-2 rounded-xl bg-indigo-50 text-indigo-700 text-xs font-semibold"
                          >
                            Prep Questions
                          </button>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </section>
          )}

          {/* TAB 7: MULTI-AI INTERVIEW PREP STUDIO */}
          {activeTab === 'prep' && (
            <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <form
                onSubmit={handleGenerateInterviewPrep}
                className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm"
              >
                <h2 className="text-lg font-bold text-slate-900">Multi-AI Interview Coach</h2>
                <div>
                  <label htmlFor="zs-field-4" className="block text-xs font-bold uppercase text-slate-500 mb-1">
                    Load From Tracked Application
                  </label>
                  <select id="zs-field-4"
                    value={prepAppId}
                    onChange={(e) => handleSelectPrepJob(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm bg-white"
                  >
                    <option value="">-- Select a job or type below --</option>
                    {applications.map((a) => (
                      <option key={a.id} value={a.id}>
                        {a.jobs?.company} — {a.jobs?.title}
                      </option>
                    ))}
                  </select>
                </div>

                <CompanySearchDropdown value={prepCompany} onChange={(val) => setPrepCompany(val)} placeholder="Company Name *" />
                <RoleSearchDropdown value={prepRole} onChange={(val) => setPrepRole(val)} placeholder="Role Title *" />
                <textarea
                  rows={4}
                  value={prepDescription}
                  onChange={(e) => setPrepDescription(e.target.value)}
                  placeholder="Paste job requirements or focus areas..."
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                />

                <button
                  type="submit"
                  disabled={loadingPrep}
                  className="w-full py-3 rounded-xl zs-pastel-btn text-white shadow-sm font-semibold hover:bg-indigo-700 min-h-[46px]"
                >
                  {loadingPrep ? 'Generating Questions...' : 'Generate Questions in App (Gemini)'}
                </button>

                {/* Launch Interactive Mock Interview in ChatGPT or Claude */}
                <div className="pt-3 border-t border-slate-100 space-y-2">
                  <p className="text-xs font-bold uppercase text-slate-500">
                    Practice Live Mock Interview With:
                  </p>
                  <div className="grid grid-cols-2 gap-2">
                    <a
                      href={externalAiUrls.chatgpt}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-center py-2.5 px-3 rounded-xl bg-emerald-600 text-white text-xs font-bold hover:bg-emerald-700"
                    >
                      Open in ChatGPT ↗
                    </a>
                    <a
                      href={externalAiUrls.claude}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-center py-2.5 px-3 rounded-xl bg-amber-600 text-white text-xs font-bold hover:bg-amber-700"
                    >
                      Open in Claude ↗
                    </a>
                  </div>
                </div>
              </form>

              <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-5">
                <h3 className="text-lg font-bold text-slate-900">Tailored Question Bank</h3>
                {!prepData ? (
                  <p className="text-sm text-slate-500">
                    Generate tailored technical &amp; behavioral questions in-app, or click ChatGPT / Claude on the left to start an interactive voice/text mock interview pre-loaded with your role context.
                  </p>
                ) : (
                  <div className="space-y-5">
                    <div>
                      <h4 className="text-sm font-bold uppercase text-indigo-700 mb-2">
                        Technical &amp; Domain Questions
                      </h4>
                      <div className="space-y-3">
                        {(prepData.technical_questions || []).map((q: any, i: number) => (
                          <div key={i} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200">
                            <p className="font-semibold text-sm text-slate-900">{q.question}</p>
                            <p className="text-xs text-slate-600 mt-1">
                              <strong>Key Points:</strong> {q.ideal_answer_points}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div>
                      <h4 className="text-sm font-bold uppercase text-emerald-700 mb-2">
                        Behavioral (STAR) Questions
                      </h4>
                      <div className="space-y-3">
                        {(prepData.behavioral_questions || []).map((q: any, i: number) => (
                          <div key={i} className="p-3.5 rounded-xl bg-slate-50 border border-slate-200">
                            <p className="font-semibold text-sm text-slate-900">{q.question}</p>
                            <p className="text-xs text-slate-600 mt-1">
                              <strong>STAR Tip:</strong> {q.star_tip}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </section>
          )}


          {/* TAB 9: CONNECTED APPS & INTEGRATIONS HUB */}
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
                    <button type="button"
                      onClick={handleRunJobDiscovery}
                      disabled={discoveringJobs}
                      className="px-4 py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm text-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 min-h-[44px]"
                    >
                      {discoveringJobs ? 'Scanning Job Boards...' : 'Scan Live ATS Boards'}
                    </button>
                    <button type="button"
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
                    <RoleSearchDropdown value={portalSearchRole} onChange={(val) => setPortalSearchRole(val)} placeholder="e.g. Clinical SAS Programmer" />
                  </div>
                  <div>
                    <label className="block text-xs font-bold uppercase text-slate-500 mb-1">
                      Preferred City / Location
                    </label>
                    <LocationSearchDropdown value={portalSearchCity} onChange={(val) => setPortalSearchCity(val)} placeholder="e.g. Chennai / Bengaluru" />
                  </div>
                  <div>
                    <label htmlFor="zs-field-5" className="block text-xs font-bold uppercase text-slate-500 mb-1">
                      Target Companies for ATS Scan
                    </label>
                    <input id="zs-field-5"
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
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-bold zs-pastel-btn text-white shadow-sm">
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
                  className="shrink-0 px-4 py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm text-xs font-bold hover:bg-indigo-700 min-h-[44px]"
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
                      href: `https://www.naukri.com/${portalSearchRole.toLowerCase().trim().replace(/\s+/g, '-')}-jobs-in-${portalSearchCity.toLowerCase().trim().replace(/\s+/g, '-')}`,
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
                      href: `https://www.shine.com/job-search/${portalSearchRole.toLowerCase().trim().replace(/\s+/g, '-')}-jobs-in-${portalSearchCity.toLowerCase().trim().replace(/\s+/g, '-')}`,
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
                      name: 'Workday, Greenhouse, Lever & Ashby',
                      status: 'Direct API Auto-Sync',
                      badge: 'bg-emerald-100 text-emerald-800',
                      desc: 'Scans live Workday, Greenhouse, Lever, Ashby, SmartRecruiters & public feeds for your role keyword.',
                      actionLabel: discoveringJobs ? 'Scanning Live ATS Boards...' : 'Scan Live ATS Boards Now',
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
                        <div className="space-y-2">
                          <button type="button"
                            onClick={item.onClick}
                            disabled={discoveringJobs}
                            className="w-full py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm text-xs font-bold hover:bg-indigo-700 disabled:opacity-50"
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

              {/* Detailed Breakdown of All Scanned ATS Postings */}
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
                                className="px-3 py-2 rounded-xl zs-pastel-btn text-white shadow-sm text-xs font-bold hover:bg-indigo-700"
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
                        <button type="button"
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
                    <button type="button"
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
                    <button type="button"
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
                    <button type="button"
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
                    <button type="button"
                      onClick={() => setActiveTab('insights')}
                      className="w-full py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm text-xs font-bold"
                    >
                      Open Reviews &amp; Salary
                    </button>
                  </div>
                </div>
              </div>
            </section>
          )}

          {/* TAB 8: RESUME & AUTO-APPLY PROFILE SETTINGS */}
                    {/* TAB: LOCATION-WISE CRO COMPANY DIRECTORY */}
          {activeTab === 'cro_directory' && (() => {
            const savedTargetsLower = new Set(
              (targetCompaniesInput || '')
                .split(',')
                .map((s) => s.trim().toLowerCase())
                .filter(Boolean)
            );

            const filteredCros = CRO_DIRECTORY_LIST.filter((cro) => {
              const matchesLocation =
                selectedCroLocation === 'All Locations' ||
                cro.locations.includes(selectedCroLocation);
              const q = croSearchQuery.trim().toLowerCase();
              const matchesSearch =
                !q ||
                cro.name.toLowerCase().includes(q) ||
                cro.category.toLowerCase().includes(q) ||
                cro.focus.toLowerCase().includes(q) ||
                cro.locations.some((loc) => loc.toLowerCase().includes(q));
              return matchesLocation && matchesSearch;
            });

            return (
              <div className="space-y-5">
                <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
                  <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                    <div>
                      <h2 className="text-lg font-bold text-slate-900">
                        Location-Wise CRO &amp; Biometrics Company Directory
                      </h2>
                      <p className="text-sm text-slate-600 mt-0.5">
                        Select a location to view Clinical Research Organizations hiring in that hub or offering global remote/relocation roles, and add them directly to your automated SAS job alerts.
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleAddAllFilteredCros(filteredCros)}
                      className="px-4 py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm text-xs font-bold hover:bg-indigo-700 shrink-0 shadow-sm"
                    >
                      + Add All {selectedCroLocation} CROs ({filteredCros.length})
                    </button>
                  </div>

                  {/* Location-Wise Filter Pills + Search */}
                  <div className="mt-4 pt-4 border-t border-slate-100 space-y-3">
                    <div className="flex flex-wrap items-center gap-2">
                      {CRO_LOCATION_OPTIONS.map((loc) => {
                        const count =
                          loc === 'All Locations'
                            ? CRO_DIRECTORY_LIST.length
                            : CRO_DIRECTORY_LIST.filter((c) => c.locations.includes(loc)).length;
                        const isSelected = selectedCroLocation === loc;
                        return (
                          <button
                            key={loc}
                            type="button"
                            onClick={() => setSelectedCroLocation(loc)}
                            className={`px-3.5 py-1.5 rounded-full text-xs font-semibold border transition-all ${
                              isSelected
                                ? 'zs-pastel-btn text-white shadow-sm border-indigo-600 shadow-sm'
                                : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-indigo-50 hover:border-indigo-200'
                            }`}
                          >
                            {loc} ({count})
                          </button>
                        );
                      })}
                    </div>

                    <div className="flex flex-col sm:flex-row sm:items-center gap-3">
                      <input
                        type="text"
                        value={croSearchQuery}
                        onChange={(e) => setCroSearchQuery(e.target.value)}
                        placeholder="Search CRO by name, city, SDTM/ADaM, FSP, or specialty..."
                        className="flex-1 px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                      />
                      <span className="text-xs font-semibold text-slate-500">
                        Showing {filteredCros.length} of {CRO_DIRECTORY_LIST.length} organizations
                      </span>
                    </div>
                  </div>
                </div>

                {/* Filtered CRO Cards Grid */}
                {filteredCros.length === 0 ? (
                  <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">
                    No CROs matched your current search text under <strong>{selectedCroLocation}</strong>. Clear the search box or switch locations above.
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {filteredCros.map((cro) => {
                      const isAdded = savedTargetsLower.has(cro.name.toLowerCase());
                      return (
                        <div
                          key={cro.name}
                          className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm hover:border-indigo-200 transition-colors flex flex-col justify-between gap-4"
                        >
                          <div>
                            <div className="flex items-start justify-between gap-2">
                              <div>
                                <h3 className="text-base font-bold text-slate-900">{cro.name}</h3>
                                <span className="inline-block mt-1 text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                                  {cro.category}
                                </span>
                              </div>
                              <a
                                href={cro.careersUrl}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 shrink-0"
                              >
                                Careers ↗
                              </a>
                            </div>

                            <p className="mt-3 text-xs text-slate-600 leading-relaxed">
                              <strong className="text-slate-800">Biometrics &amp; SAS Focus:</strong> {cro.focus}
                            </p>

                            <div className="mt-3">
                              <p className="text-[11px] font-bold uppercase tracking-wide text-slate-400 mb-1.5">
                                Active Hiring Locations
                              </p>
                              <div className="flex flex-wrap gap-1.5">
                                {cro.locations.map((loc) => {
                                  const highlight =
                                    selectedCroLocation !== 'All Locations' &&
                                    loc === selectedCroLocation;
                                  return (
                                    <span
                                      key={loc}
                                      className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-lg border ${
                                        highlight
                                          ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                                          : 'bg-slate-50 text-slate-600 border-slate-200'
                                      }`}
                                    >
                                      {loc}
                                    </span>
                                  );
                                })}
                              </div>
                            </div>
                          </div>

                          <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                            <button
                              type="button"
                              onClick={() => handleToggleCroTarget(cro.name)}
                              className={`flex-1 px-3.5 py-2 rounded-xl text-xs font-bold transition-colors ${
                                isAdded
                                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                  : 'bg-slate-900 text-white hover:bg-indigo-600'
                              }`}
                            >
                              {isAdded ? '✓ In Automated Alert Targets' : '+ Add to Alert Targets'}
                            </button>
                            <button
                              type="button"
                              onClick={() => {
                                setActiveTab('companies' as any);
                                showPopup('info', `Switched to Company Board — select ${cro.name} to generate a custom referral message!`, 'Referral Ready');
                              }}
                              className="px-3 py-2 rounded-xl border border-pink-200 bg-pink-50/70 text-pink-800 text-xs font-bold hover:bg-pink-100 shrink-0 transition-colors"
                            >
                              🤝 Referral
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })()}

{activeTab === 'settings' && (
            <section className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-w-0">
              <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
                <h2 className="text-lg font-bold text-slate-900">Base Resumes</h2>
                <label className="block border-2 border-dashed border-slate-300 hover:border-indigo-400 rounded-2xl p-6 text-center cursor-pointer transition">
                  <span className="text-sm font-semibold text-indigo-600">
                    {uploadingResume ? 'Uploading & Parsing...' : 'Click to upload PDF or DOCX resume'}
                  </span>
                  <input
                    type="file"
                    accept=".pdf,.docx"
                    className="hidden"
                    onChange={handleResumeUpload}
                  />
                </label>

                <div className="space-y-2">
                  {resumes.map((r) => (
                    <div
                      key={r.id}
                      className="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-200"
                    >
                      <span className="text-sm font-medium text-slate-800 truncate">{r.file_name}</span>
                      {r.is_primary && (
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                          Primary
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              <form
                onSubmit={handleSaveProfile}
                className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-3"
              >
                <h2 className="text-lg font-bold text-slate-900">
                  Candidate Profile &amp; Auto-Apply Defaults
                </h2>
                <input
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Full Name (printed on tailored PDFs)"
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                />
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <input
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="Phone Number (for Auto-Apply)"
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                  />
                  <LocationSearchDropdown value={currentLocation} onChange={(val) => setCurrentLocation(val)} placeholder="City / Location" />
                </div>
                <LocationSearchDropdown value={linkedinUrl} onChange={(val) => setLinkedinUrl(val)} placeholder="LinkedIn Profile URL" />
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <input
                    value={noticePeriod}
                    onChange={(e) => setNoticePeriod(e.target.value)}
                    placeholder="Notice Period (e.g. Immediate / 30 days)"
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                  />
                  <input
                    value={expectedSalary}
                    onChange={(e) => setExpectedSalary(e.target.value)}
                    placeholder="Expected CTC / Salary"
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold uppercase text-slate-500 mb-1">
                    Target Companies (comma-separated for automated alerts)
                  </label>
                  {/* SEARCHABLE WORLDWIDE CRO DROPDOWN + ONE-CLICK PRESETS + CLEAN DEDUPLICATED CHIPS */}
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
                  <div className="pt-1">
                    <button
                      type="button"
                      onClick={() => setShowRawCompanyText((prev) => !prev)}
                      className="text-[11px] font-semibold text-pink-600 hover:text-pink-800 underline underline-offset-2"
                    >
                      {showRawCompanyText ? 'Hide raw comma-separated list' : 'Edit raw comma-separated list'}
                    </button>
                    {showRawCompanyText && (
                      <div className="mt-2">
                        <textarea
                    rows={2}
                    value={targetCompaniesInput}
                    onChange={(e) => setTargetCompaniesInput(e.target.value)}
                    placeholder="IQVIA, Parexel, Syneos Health, Fortrea, Novotech"
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-base"
                  />
                      </div>
                    )}
                  </div>
                </div>
                <div>
                  <label htmlFor="zs-field-6" className="block text-xs font-bold uppercase text-slate-500 mb-1">
                    Minimum Match Score for Alerts: {minNotifyScore}%
                  </label>
                  <input id="zs-field-6"
                    type="range"
                    min={50}
                    max={95}
                    value={minNotifyScore}
                    onChange={(e) => setMinNotifyScore(Number(e.target.value))}
                    className="w-full"
                  />
                </div>
                <button
                  type="submit"
                  disabled={savingProfile}
                  className="w-full min-h-[44px] py-2.5 rounded-xl zs-pastel-btn text-white shadow-sm font-semibold hover:bg-indigo-700 min-h-[46px]"
                >
                  {savingProfile ? 'Saving...' : 'Save Profile & Auto-Apply Settings'}
                </button>
              </form>
            </section>
          )}
        </div>
      </main>

      {/* QUICK-APPLY HELPER DRAWER (For Manual Apply Tracking & Copyable Fields) */}
      {quickApplyApp && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Quick-Apply Helper"
          className="fixed inset-0 z-50 bg-slate-900/50 flex justify-end"
        >
          <div className="w-full max-w-md bg-white h-full overflow-y-auto p-6 space-y-5 shadow-xl">
            <div className="flex items-start justify-between">
              <div>
                <h3 className="text-lg font-bold text-slate-900">Quick-Apply Helper</h3>
                <p className="text-sm text-slate-600">
                  {quickApplyApp.jobs?.title} at {quickApplyApp.jobs?.company}
                </p>
              </div>
              <button type="button"
                onClick={() => setQuickApplyApp(null)}
                className="px-3 py-1.5 rounded-lg bg-slate-100 text-sm font-semibold"
              >
                Close
              </button>
            </div>

            <div className="space-y-2">
              {quickApplyApp.jobs?.job_url && (
                <a
                  href={quickApplyApp.jobs.job_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="block w-full text-center py-3 rounded-xl zs-pastel-btn text-white shadow-sm font-semibold text-sm"
                >
                  1. Open Application Portal ↗
                </a>
              )}
              <button type="button"
                onClick={() => handleOpenTailoredPdf(quickApplyApp)}
                className="w-full py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-sm"
              >
                2. Download Tailored PDF Resume
              </button>
              <button type="button"
                onClick={() => handleDownloadCanvaDocx(quickApplyApp.id)}
                className="w-full py-2.5 rounded-xl border border-slate-300 text-slate-800 font-semibold text-sm"
              >
                Optional: Export .DOCX for Canva Editing
              </button>
            </div>

            <div className="space-y-3 pt-2 border-t border-slate-200">
              <p className="text-xs font-bold uppercase text-slate-500">One-Click Copy Fields</p>
              <div className="p-3 rounded-xl bg-slate-50 space-y-1">
                <div className="flex justify-between items-center">
                  <span className="text-xs font-bold text-slate-600">Tailored Summary</span>
                  <button type="button"
                    onClick={() =>
                      copyText(quickApplyApp.gap_analysis?.tailored_summary || '', 'Summary copied!')
                    }
                    className="text-xs font-bold text-indigo-600"
                  >
                    Copy
                  </button>
                </div>
                <p className="text-xs text-slate-700">
                  {quickApplyApp.gap_analysis?.tailored_summary || 'No summary generated.'}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-2 text-xs">
                <button type="button"
                  onClick={() => copyText(fullName || user?.email || '', 'Name copied!')}
                  className="p-2.5 rounded-xl bg-slate-100 font-semibold text-left"
                >
                  Copy Full Name
                </button>
                <button type="button"
                  onClick={() => copyText(phone || '', 'Phone copied!')}
                  className="p-2.5 rounded-xl bg-slate-100 font-semibold text-left"
                >
                  Copy Phone
                </button>
                <button type="button"
                  onClick={() => copyText(linkedinUrl || '', 'LinkedIn URL copied!')}
                  className="p-2.5 rounded-xl bg-slate-100 font-semibold text-left"
                >
                  Copy LinkedIn
                </button>
                <button type="button"
                  onClick={() => copyText(noticePeriod || '', 'Notice period copied!')}
                  className="p-2.5 rounded-xl bg-slate-100 font-semibold text-left"
                >
                  Copy Notice Period
                </button>
              </div>
            </div>

            <button type="button"
              onClick={async () => {
                await handleStatusChange(quickApplyApp.id, 'applied');
                setBanner({ type: 'success', text: 'Marked as Applied on your Kanban Board!' });
                setQuickApplyApp(null);
              }}
              className="w-full py-3 rounded-xl bg-emerald-600 text-white font-bold text-sm"
            >
              3. Confirm Submitted → Mark as Applied
            </button>
          </div>
        </div>
      )}

      {/* Mobile Bottom Navigation Bar */}
      <nav
        aria-label="Mobile Navigation"
        className="md:hidden fixed bottom-0 inset-x-0 z-30 bg-white border-t border-slate-200 grid grid-cols-5 h-16"
      >
        {(
          [
            { key: 'notifications', label: 'Alerts', badge: unreadCount },
            { key: 'kanban', label: 'Board' },
            { key: 'calendar', label: 'Calendar' },
            { key: 'prep', label: 'Prep' },
          ] as Array<{ key: TabKey; label: string; badge?: number }>
        ).map((item) => (
          <button type="button"
            key={item.key}
            onClick={() => {
              setActiveTab(item.key);
              setMobileMoreOpen(false);
            }}
            aria-current={activeTab === item.key && !mobileMoreOpen ? 'page' : undefined}
            className={`flex flex-col items-center justify-center text-xs font-semibold focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-indigo-500 ${
              activeTab === item.key && !mobileMoreOpen ? 'text-indigo-600' : 'text-slate-600'
            }`}
          >
            <span>
              {item.label}
              {item.badge ? ` (${item.badge})` : ''}
            </span>
          </button>
        ))}
        <button type="button"
          onClick={() => setMobileMoreOpen((v) => !v)}
          className={`flex flex-col items-center justify-center text-xs font-semibold ${
            mobileMoreOpen ? 'text-indigo-600' : 'text-slate-600'
          }`}
        >
          More
        </button>
      </nav>

      {/* Mobile "More" Menu Sheet */}
      {mobileMoreOpen && (
        <div className="md:hidden fixed inset-x-0 bottom-16 z-30 bg-white border-t border-slate-200 shadow-lg p-4 grid grid-cols-2 gap-2">
          {(
            [
              { key: 'analyze', label: 'Analyze & Tailor' },
              { key: 'companies', label: 'Company Board' },
              { key: 'insights', label: 'Reviews & Salary' },
              { key: 'integrations', label: 'Connected Apps' },
              { key: 'settings', label: 'Resume & Profile' },
            ] as Array<{ key: TabKey; label: string }>
          ).map((item) => (
            <button type="button"
              key={item.key}
              onClick={() => {
                setActiveTab(item.key);
                setMobileMoreOpen(false);
              }}
              className="p-3 rounded-xl bg-slate-100 text-sm font-semibold text-slate-800 text-left"
            >
              {item.label}
            </button>
          ))}
        </div>
      )}
    
          {/* TOP-RIGHT HOVER-PAUSE TIMER POP-UPS */}
      <style>{`
        @keyframes careerRightPopupIn {
          0% { opacity: 0; transform: translateX(24px) scale(0.97); }
          100% { opacity: 1; transform: translateX(0) scale(1); }
        }
      `}</style>
      {popups.length > 0 && (
        <div
          aria-live="polite"
          style={{
            position: 'fixed',
            top: '20px',
            right: '20px',
            zIndex: 99999,
            width: 'min(92vw, 390px)',
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
            pointerEvents: 'none',
          }}
        >
          {popups.map((p) => {
            const accent =
              p.type === 'success'
                ? '#059669'
                : p.type === 'warning'
                ? '#d97706'
                : p.type === 'error'
                ? '#e11d48'
                : '#4f46e5';
            const badgeBg =
              p.type === 'success'
                ? '#d1fae5'
                : p.type === 'warning'
                ? '#fef3c7'
                : p.type === 'error'
                ? '#ffe4e6'
                : '#e0e7ff';
            const icon =
              p.type === 'success'
                ? '✓'
                : p.type === 'warning'
                ? '•'
                : p.type === 'error'
                ? '!'
                : '⚡';
            const secondsDisplay = Math.max(1, Math.ceil(p.remainingMs / 1000));
            const pct = Math.max(0, Math.min(100, (p.remainingMs / p.totalMs) * 100));

            return (
              <div
                key={p.id}
                role={p.type === 'error' ? 'alert' : 'status'}
                aria-live={p.type === 'error' ? 'assertive' : 'polite'}
                onFocus={() =>
                  setPopups((prev) =>
                    prev.map((item) =>
                      item.id === p.id ? { ...item, paused: true, closing: false } : item
                    )
                  )
                }
                onKeyDown={(e) => {
                  if (e.key === 'Escape') setPopups((prev) => prev.filter((item) => item.id !== p.id));
                }}
                onMouseEnter={() =>
                  setPopups((prev) =>
                    prev.map((item) =>
                      item.id === p.id ? { ...item, paused: true, closing: false } : item
                    )
                  )
                }
                onMouseLeave={() =>
                  setPopups((prev) =>
                    prev.map((item) =>
                      item.id === p.id ? { ...item, paused: false } : item
                    )
                  )
                }
                style={{
                  pointerEvents: 'auto',
                  backgroundColor: '#ffffff',
                  color: '#0f172a',
                  border: `1.5px solid ${accent}`,
                  borderLeft: `6px solid ${accent}`,
                  borderRadius: '14px',
                  boxShadow: p.paused
                    ? '0 24px 40px -8px rgba(15, 23, 42, 0.35)'
                    : '0 20px 35px -10px rgba(15, 23, 42, 0.25)',
                  overflow: 'hidden',
                  opacity: p.closing && !p.paused ? 0 : 1,
                  transform: p.closing && !p.paused ? 'translateX(18px)' : 'translateX(0)',
                  transition: 'opacity 0.25s ease, transform 0.25s ease, box-shadow 0.2s ease',
                  animation: 'careerRightPopupIn 0.22s ease-out',
                  cursor: 'default',
                }}
              >
                <div style={{ padding: '13px 15px', display: 'flex', alignItems: 'flex-start', gap: '11px' }}>
                  <span
                    style={{
                      width: '26px',
                      height: '26px',
                      borderRadius: '999px',
                      backgroundColor: badgeBg,
                      color: accent,
                      fontWeight: 800,
                      fontSize: '14px',
                      display: 'inline-flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      flexShrink: 0,
                      marginTop: '1px',
                    }}
                  >
                    {icon}
                  </span>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
                      <p style={{ margin: 0, fontSize: '13px', fontWeight: 800, color: accent }}>
                        {p.title}
                      </p>
                      <span
                        style={{
                          fontSize: '11px',
                          fontWeight: 800,
                          color: accent,
                          backgroundColor: badgeBg,
                          padding: '1px 8px',
                          borderRadius: '999px',
                          fontVariantNumeric: 'tabular-nums',
                        }}
                      >
                        {p.paused ? `Paused · ${secondsDisplay}s` : `${secondsDisplay}s`}
                      </span>
                    </div>
                    <p style={{ margin: '4px 0 0', fontSize: '13px', fontWeight: 500, color: '#1e293b', lineHeight: 1.4 }}>
                      {p.text}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setPopups((prev) => prev.filter((item) => item.id !== p.id))}
                    aria-label="Close notification"
                    style={{
                      background: 'transparent',
                      border: 'none',
                      color: '#64748b',
                      fontSize: '18px',
                      fontWeight: 700,
                      lineHeight: 1,
                      cursor: 'pointer',
                      padding: '0 2px',
                    }}
                  >
                    ×
                  </button>
                </div>
                <div style={{ height: '3px', backgroundColor: '#f1f5f9', width: '100%' }}>
                  <div
                    style={{
                      height: '100%',
                      width: `${pct}%`,
                      backgroundColor: accent,
                      transition: p.paused ? 'none' : 'width 0.1s linear',
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}


      {/* VISIBLE CHRISTMAS SNOWFALL + SANTA & REINDEER / SWINGING SPIDER-MAN (EXPLICIT SIZED, NON-BLOCKING) */}
      {false && resolvedStudioTheme === 'winter' && (
        <div
          aria-hidden="true"
          style={{ position: 'fixed', inset: 0, pointerEvents: 'none', overflow: 'hidden', zIndex: 45 }}
        >
          {/* Gliding Santa & Leaping Reindeer Sleigh across the upper sky */}
          <div className="zs-sleigh-runner">
            <img
              src="/images/theme-santa.svg"
              alt=""
              width={340}
              height={114}
              style={{ width: 340, height: 114, display: 'block' }}
            />
          </div>

          {/* Realistic multi-depth snowfall rendered globally below */}
        </div>
      )}

      {resolvedStudioTheme === 'spiderman' && (
        <div
          aria-hidden="true"
          style={{
            position: 'fixed',
            top: 0,
            right: 0,
            width: 165,
            height: 195,
            pointerEvents: 'none',
            overflow: 'hidden',
            zIndex: 45,
          }}
        >
          {/* Strictly Bounded 140x140 Top-Right Corner Web Filigree (Never Crosses Screen) */}
          <svg
            width="140"
            height="140"
            viewBox="0 0 140 140"
            style={{ position: 'absolute', top: 0, right: 0, width: 140, height: 140, opacity: 0.3 }}
            fill="none"
          >
            <path d="M140 0L25 25M140 0L55 75M140 0L105 115M140 0L0 10M140 0L130 140" stroke="#94a3b8" strokeWidth="1" />
            <path d="M105 8C110 26 122 38 136 42" stroke="#94a3b8" strokeWidth="1" />
            <path d="M74 14C84 46 102 64 132 74" stroke="#94a3b8" strokeWidth="1" />
            <path d="M44 22C60 68 84 90 124 104" stroke="#94a3b8" strokeWidth="1" />
          </svg>

          {/* Animated Swinging Spider-Man Suspended from Top Edge */}
          <div
            className="zs-spider-swing"
            style={{ position: 'absolute', top: -4, right: 16, width: 112, height: 136 }}
          >
            <img
              src="/images/theme-spiderman.svg"
              alt=""
              width={112}
              height={136}
              style={{ width: 112, height: 136, display: 'block' }}
            />
          </div>
        </div>
      )}

      
      {/* EDITORIAL FROSTED CHRISTMAS TREE + STAGNANT BOTTOM SNOW MOUNTAIN + REALISTIC SLEIGH */}
      {false && (resolvedStudioTheme === 'winter' || resolvedStudioTheme === 'christmas_classic') && (
        <>
          {resolvedStudioTheme !== 'winter' && (
            <div
              aria-hidden="true"
              style={{ position: 'fixed', inset: 0, pointerEvents: 'none', overflow: 'hidden', zIndex: 45 }}
            >
              <div className="zs-sleigh-runner">
                <img
                  src="/images/theme-santa.svg"
                  alt=""
                  width={340}
                  height={114}
                  style={{ width: 340, height: 114, display: 'block' }}
                />
              </div>
            </div>
          )}

          {/* Realistic Multi-Depth Falling Snow (Near Bokeh, Mid Crisp Flakes & Far Powder Dust) */}
          <div
            aria-hidden="true"
            style={{ position: 'fixed', inset: 0, pointerEvents: 'none', overflow: 'hidden', zIndex: 42 }}
          >
            {ZEHRA_SNOWFLAKES.map((sf, idx) => (
              <span
                key={`real-snow-${idx}`}
                style={
                  {
                    left: sf.left,
                    width: `${sf.size}px`,
                    height: `${sf.size}px`,
                    animationName:
                      sf.sway === 'left' ? 'zsRealSnowSwayLeft' : 'zsRealSnowSwayRight',
                    animationDuration: sf.dur,
                    animationDelay: sf.delay,
                    '--flake-opacity': sf.opacity,
                  } as React.CSSProperties
                }
                className={`zs-real-flake zs-real-flake--${sf.layer}`}
              />
            ))}
          </div>

          {/* Stagnant Alpine Snow Mountain Range Anchored at the Bottom of the Website */}
          <div aria-hidden="true" className="zs-snow-mountain-footer">
            <img
              src="/images/snow-mountain-range.svg"
              alt=""
              width={1600}
              height={220}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: 'bottom center',
                display: 'block',
              }}
            />
          </div>

          {/* Frosted Christmas Tree Resting on the Right Snow Mountain Ridge */}
          <div aria-hidden="true" className="zs-xmas-tree-backdrop">
            <img
              src="/images/editorial-christmas-tree-bg.svg"
              alt=""
              width={420}
              height={500}
              style={{ width: '100%', height: 'auto', display: 'block' }}
            />
          </div>
        </>
      )}

      {/* ZEHRA'S SEASONAL & SPIDER-VERSE THEME STORE MODAL */}
      {themeStoreOpen && (
        <div
          onClick={() => setThemeStoreOpen(false)}
          className="fixed inset-0 z-50 bg-slate-950/50 backdrop-blur-xs flex items-center justify-center p-4"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-4xl max-h-[88vh] overflow-y-auto rounded-3xl bg-white border border-slate-200 p-6 md:p-7 shadow-2xl space-y-5"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <span className="text-[11px] font-extrabold uppercase tracking-[0.2em] text-indigo-600">
                  Zehra Studio • Personalization
                </span>
                <h2 className="font-zehra-display text-2xl md:text-3xl font-extrabold tracking-tight">
                  🎨 Seasonal &amp; Spider-Verse Theme Store
                </h2>
                <p className="text-xs md:text-sm text-slate-500 mt-1">
                  Soft pastel palettes that adapt automatically with the seasons—plus a custom Spider-Man edition made for Zehra.
                </p>
              </div>

              <button
                type="button"
                onClick={() => setThemeStoreOpen(false)}
                className="px-3.5 py-2 rounded-xl border border-slate-200 bg-slate-50 text-xs font-bold hover:bg-slate-100"
              >
                Close ✕
              </button>
            </div>

            {/* Auto-Season Banner Control + Light/Dark Switch */}
            <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div className="space-y-0.5">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-extrabold">🗓️ Auto-Season Theme Sync</span>
                  <span className="px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-700 text-[10px] font-extrabold">
                    {studioThemeMode === 'auto' ? 'ACTIVE (DEC WINTER)' : 'MANUAL'}
                  </span>
                </div>
                <p className="text-xs text-slate-500">
                  Automatically adapts across December Frost, French Lavender, Warm Cashmere, and Velvet Rose—or lock in your Spider-Verse Noir edition anytime.
                </p>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <button
                  type="button"
                  onClick={toggleChristmasBg}
                  className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold"
                >
                  {christmasBgEnabled ? '🎄 Tree Bg: On' : '🎄 Tree Bg: Off'}
                </button>
                <button
                  type="button"
                  onClick={() => toggleSurfaceFinish()}
                  className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold"
                >
                  {surfaceFinish === 'solid' ? '◼ Solid Matte (No Gradient)' : '◐ Soft Silk Finish'}
                </button>
                <button
                  type="button"
                  onClick={toggleZehraTheme}
                  className="px-3.5 py-2 rounded-xl border border-slate-200 bg-white text-xs font-bold"
                >
                  {zehraTheme === 'light' ? '🌙 Dark Mode' : '☀️ Light Mode'}
                </button>
                <button
                  type="button"
                  onClick={() => applyStudioTheme('auto')}
                  className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                    studioThemeMode === 'auto'
                      ? 'zs-pastel-btn text-white shadow-sm'
                      : 'border border-slate-200 bg-white text-slate-700 hover:bg-slate-100'
                  }`}
                >
                  {studioThemeMode === 'auto' ? '✓ Auto-Season On' : 'Enable Auto-Season'}
                </button>
              </div>
            </div>

            {/* Theme Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {ZEHRA_THEME_STORE_ITEMS.map((item) => {
                const isSelected = resolvedStudioTheme === item.id;
                return (
                  <div
                    key={item.id}
                    className={`rounded-2xl border p-4 flex flex-col justify-between gap-3 transition-all ${
                      isSelected
                        ? 'ring-2 ring-indigo-500 border-indigo-400 bg-indigo-50/30'
                        : 'border-slate-200 bg-white hover:border-indigo-300'
                    }`}
                  >
                    <div className="space-y-2.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 text-[10px] font-extrabold">
                          {item.badge}
                        </span>
                        <div className="flex items-center gap-1">
                          {item.swatches.map((hex) => (
                            <span
                              key={hex}
                              style={{ backgroundColor: hex }}
                              className="w-3.5 h-3.5 rounded-full border border-slate-300/80"
                            />
                          ))}
                        </div>
                      </div>

                      <div className="h-24 rounded-xl bg-slate-50/90 border border-slate-200/70 flex items-center justify-center p-2">
                        <img
                          src={item.vectorSrc}
                          alt={item.name}
                          className="h-20 w-auto object-contain"
                        />
                      </div>

                      <div>
                        <h3 className="font-zehra-display text-base font-bold">
                          {item.name}
                        </h3>
                        <p className="text-xs text-slate-500 leading-relaxed mt-1">
                          {item.subtitle}
                        </p>
                      </div>
                    </div>

                    <button
                      type="button"
                      onClick={() => applyStudioTheme(item.id)}
                      className={`w-full py-2.5 rounded-xl text-xs font-bold transition-all ${
                        isSelected
                          ? 'zs-pastel-btn text-white shadow-xs'
                          : 'border border-slate-200 bg-slate-50 text-slate-800 hover:bg-indigo-50'
                      }`}
                    >
                      {isSelected ? '✓ Active Theme' : `Apply ${item.name.split('•')[0].trim()}`}
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
