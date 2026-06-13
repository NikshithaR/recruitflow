import apiClient from './client';
import type { Candidate, UploadResult, Stats, AIAnalysis } from '../types';

export const uploadResumes = async (files: File[]): Promise<UploadResult> => {
  const formData = new FormData();
  files.forEach(file => {
    formData.append('files', file);
  });
  const response = await apiClient.post<UploadResult>('/upload', formData, {
    headers: {
      // Don't set Content-Type manually - axios will handle it with boundary
    },
  });
  return response.data;
};

export const getCandidates = async (params?: { skip?: number; limit?: number; skill?: string }): Promise<Candidate[]> => {
  const response = await apiClient.get<Candidate[]>('/candidates', { params });
  return response.data;
};

export const getCandidateById = async (id: number): Promise<Candidate> => {
  const response = await apiClient.get<Candidate>(`/candidates/${id}`);
  return response.data;
};

export const deleteCandidate = async (id: number): Promise<{ deleted: boolean }> => {
  const response = await apiClient.delete<{ deleted: boolean }>(`/candidates/${id}`);
  return response.data;
};

export const getCandidateAnalysis = async (id: number): Promise<AIAnalysis | null> => {
  const response = await apiClient.get<AIAnalysis | null>(`/candidates/${id}/analysis`);
  return response.data;
};

export const reanalyzeCandidate = async (id: number): Promise<Candidate> => {
  const response = await apiClient.post<Candidate>(`/candidates/${id}/reanalyze`);
  return response.data;
};

export const getStats = async (): Promise<Stats> => {
  const response = await apiClient.get<Stats>('/stats');
  return response.data;
};

export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await apiClient.get<{ status: string }>('/health');
  return response.data;
};

export interface TopCandidate {
  candidate_id: number;
  full_name: string;
  email: string;
  phone?: string;
  top_recommended_role?: string;
  suitability_score: number;
  total_skills_count: number;
  domain?: string;
}

export const getTop5Candidates = async (): Promise<TopCandidate[]> => {
  const response = await apiClient.get<TopCandidate[]>('/candidates/top-5');
  return response.data;
};
