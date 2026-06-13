export interface Candidate {
  candidate_id: number;
  full_name: string | null;
  email: string | null;
  phone: string | null;
  linkedin: string | null;
  github: string | null;
  portfolio: string | null;
  address: string | null;
  education?: Education[];
  experience?: Experience[];
  skills?: Skills;
  ai_analysis?: AIAnalysis | null;
  total_skills_count?: number;
  top_recommended_role?: string | null;
  suitability_score?: number | null;
  domain?: string | null;
  seniority_level?: string | null;
}

export interface Education {
  degree: string;
  institution: string;
  year: string;
  cgpa: string;
}

export interface Experience {
  company_name: string;
  role: string;
  duration: string;
  description: string;
}

export interface Skills {
  technical: string[];
  soft: string[];
  languages: string[];
}

export interface AIAnalysis {
  candidate_summary: string;
  domain: string;
  seniority_level: string;
  strongest_skills: string[];
  recommended_roles: RecommendedRole[];
  strengths: string[];
  improvement_areas: string[];
}

export interface RecommendedRole {
  role: string;
  suitability_score: number;
  domain_alignment?: string;
  tech_stack_alignment?: string;
  career_suitability?: string;
}

export interface AcceptedFile {
  saved_as: string;
  candidate_id: number;
  status: string;
  processing_time_ms: number;
  ai_analysis: AIAnalysis | null;
}

export interface RejectedFile {
  filename: string;
  reason: string;
}

export interface BatchSummary {
  total_files: number;
  accepted_count: number;
  rejected_count: number;
  duplicates_count: number;
  ai_analysis_success: number;
  ai_analysis_skipped: number;
  total_batch_time_ms: number;
}

export interface UploadResult {
  accepted: AcceptedFile[];
  rejected: RejectedFile[];
  batch_summary: BatchSummary;
}

export interface Stats {
  total_candidates: number;
  total_with_ai_analysis: number;
  top_domains: string[];
  top_skills: string[];
  seniority_breakdown: Record<string, number>;
}
