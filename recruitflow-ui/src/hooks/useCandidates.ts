import { useQuery } from '@tanstack/react-query';
import { getCandidates } from '../api/endpoints';
import type { Candidate } from '../types';

export const useCandidates = (params?: { skip?: number; limit?: number; skill?: string }) => {
  return useQuery<Candidate[], Error>({
    queryKey: ['candidates', params],
    queryFn: () => getCandidates(params),
  });
};
